import filecmp
import os
import shutil
import json
import sys
from collections.abc import Mapping, Sequence
from lib.validation import project_name_validator, port_validator, not_empty_validator, bool_validator, url_validator, http_method_validator
from lib.utils import snake_to_camel
from lib.requirements import requirements_for
from jinja2 import Environment, PackageLoader, select_autoescape

env = Environment(
    loader = PackageLoader("generate"),
    autoescape = select_autoescape()
)

from prompt_toolkit import prompt
from prompt_toolkit.validation import Validator

import yaml

def generate(project_name, template, output, args):
    template = env.get_template(template)
    str = template.render(args)
    output_path = 'projects/' + project_name + '/' + output
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as file:
        file.write(str)

args = {}
if len(sys.argv) > 1:
    args['project_name'] = sys.argv[1]
    print('Project name: ' + args['project_name'])
else:
    args['project_name'] = prompt('Please enter the name of your project: ', validate_while_typing = True, validator = project_name_validator)

yaml_folder = 'projects/' + args['project_name']
yaml_path = yaml_folder + '/config.yml'
if os.path.exists(yaml_path):
    with open(yaml_path, 'r') as file:
        args = yaml.safe_load(file)
else:
    print("Projects directory does not exist")
    exit()

def check_config(args):
    """Say what is wrong with a config, rather than failing inside a template.

    Some older configs predate the current endpoint shape - `output: body`
    instead of a mapping with a shim, for instance - and rendering one used to
    die with jinja2's "'str object' has no attribute 'shim'", which says
    nothing about which project or which key.

    🔑 THE RULE, agreed with Robert on 2026-12-18, for deciding which of the two
    this function should do:

        REFUSE when the generated code would be BROKEN.
        WARN AND DEFAULT when it would merely be POOR.

    A missing `model_object` means the application cannot import - refuse. A
    missing `documentation` means the manifest says nothing useful - warn,
    default, carry on.

    ⚠️ It was got wrong in both directions in one evening, which is why the rule
    is written down rather than applied case by case. First, requiring
    `documentation` refused five valid committed configs - a false rejection,
    which is worse than a missed check because it stops work that would have
    been fine. Then, relaxing it to test `'documentation' not in endpoint`
    let a bare `documentation:` through, which YAML reads as None and the
    template renders as `null` - valid Python syntax, so the parse-check passed
    it, and a NameError the moment the class body runs.
    """
    problems = []

    # Every key the templates dereference. A missing one used to surface as a
    # KeyError from this file or an UndefinedError from inside jinja, in both
    # cases naming the template rather than the config.
    for key in ('project_name', 'project_name_camelcase', 'project_port',
                'model_module', 'model_object', 'model_object_args',
                'short_model_name', 'doc_url', 'project_description'):
        if not args.get(key):
            problems.append(f"missing `{key}`")

    endpoints = args.get('endpoints')
    if not endpoints:
        print("Warning: this config has no `endpoints`, so the generated AIM "
              "will serve nothing but its manifest.")
        endpoints = []
    elif not isinstance(endpoints, list):
        problems.append("`endpoints` must be a list")
        endpoints = []

    for position, endpoint in enumerate(endpoints):
        where = f"endpoint {position + 1}"
        if not isinstance(endpoint, Mapping):
            problems.append(f"{where} is not a mapping")
            continue
        where = f"endpoint `{endpoint.get('name', position + 1)}`"

        for key in ('name', 'uri', 'input_method', 'method'):
            if not endpoint.get(key):
                problems.append(f"{where}: missing `{key}`")

        # Absent breaks the template - jinja hands Undefined to tojson. And a
        # bare `documentation:` in YAML is PRESENT with the value None, which
        # tojson renders as `null`: valid Python syntax, so it parses, and a
        # NameError the moment the class body runs. Testing `not in` missed
        # that and reintroduced the fault this check exists to prevent.
        # Empty string renders as "" and is merely unhelpful, so it is a
        # warning - five committed configs have `documentation: ''` and
        # refusing them would be a false rejection.
        if endpoint.get('documentation') is None:
            print(f"Warning: {where} has no `documentation`. Its manifest will "
                  f"say nothing about what the endpoint does.")
            endpoint['documentation'] = ''

        name = str(endpoint.get('name', ''))
        if name and not name.isidentifier():
            problems.append(f"{where}: `name` must be a valid Python name — "
                            f"it becomes a method, and `{name}` would not parse")

        output = endpoint.get('output')
        if not isinstance(output, Mapping):
            problems.append(f"{where}: `output` must be a mapping with `name` "
                            f"and `shim`, not {type(output).__name__}")
        else:
            for key in ('name', 'shim'):
                if not output.get(key):
                    problems.append(f"{where}: `output` has no `{key}`")
            # Absent gives an UndefinedError from test.py.tmpl, after main.py
            # has already been written. `text` is "no conversion".
            if not output.get('test_shim'):
                output['test_shim'] = 'text'

        request_parameters = endpoint.get('request_parameters', [])
        if not isinstance(request_parameters, list):
            problems.append(f"{where}: `request_parameters` must be a list")
            continue

        labelled = False
        for parameter in request_parameters:
            if not isinstance(parameter, Mapping):
                problems.append(f"{where}: a request parameter is not a mapping")
                continue
            for key in ('name', 'shim'):
                if not parameter.get(key):
                    problems.append(f"{where}: a request parameter is missing `{key}`")
            if not parameter.get('test_shim'):
                parameter['test_shim'] = 'text'

            parameter_name = str(parameter.get('name', ''))
            # A parameter name is used both as a JSON key and as a local
            # variable, so it has to be a valid Python name for the same reason
            # the endpoint name does.
            if parameter_name and not parameter_name.isidentifier():
                problems.append(f"{where}: parameter `{parameter_name}` must be a "
                                f"valid Python name — it becomes a variable")
            if parameter_name in ('self', 'request', 'body', 'result',
                                  'response', 'cost', 'costs'):
                problems.append(f"{where}: parameter `{parameter_name}` shadows a "
                                f"name the generated handler uses")

            # Labelled parameters are passed by keyword, so Python requires them
            # after every positional one: `f(a, x=b)` is fine, `f(x=a, b)` is a
            # SyntaxError.
            if parameter.get('label'):
                labelled = True
            elif labelled:
                problems.append(f"{where}: parameter `{parameter_name}` has no "
                                f"`label` but follows one that does — a positional "
                                f"argument cannot come after a keyword argument")

    if problems:
        print(f"Cannot generate {args.get('project_name', 'this project')} from "
              f"its config.yml:")
        for problem in problems:
            print(f"  - {problem}")
        print("Run `python3 init.py <project>` to rebuild the config, or see "
              "docs/configuration.md.")
        sys.exit(1)


check_config(args)

# An AIM's manifest states the AIM's own licence and terms, which belong to
# whoever wrapped the model - not to this generator. These were hardcoded to
# "Open", which is not a licence identifier, and to an example.com URL, and
# every generated AIM advertised both. Set `license`, `terms_of_service` and
# `version` in config.yml; the defaults claim nothing.
manifest = {
    "name": args['model_object'],
    "short_name": args['short_model_name'],
    "version": str(args.get('version', '0.1')),
    "documentation_url": args['doc_url'],
    "license": args.get('license', 'unspecified'),
    "terms_of_service": args.get('terms_of_service', ''),
}

manifest_folder = 'projects/' + args['project_name']
manifest_path = manifest_folder + '/manifest.json'
with open(manifest_path, 'w') as file:
    json.dump(manifest, file, indent = 4)
args['manifest_string'] = json.dumps(manifest)

shims = []

def findshims(obj):
    if isinstance(obj, Mapping):
        for key in obj:
            value = obj[key]
            if isinstance(value, str):
                if value.startswith("shims"):
                    shims.append(value)
            elif isinstance(value, (Mapping, Sequence)):
                findshims(value)
    elif isinstance(obj, Sequence):
        for value in obj:
            if isinstance(value, str):
                if value.startswith("shims"):
                    shims.append(value)
            elif isinstance(value, (Mapping, Sequence)):
                findshims(value)

findshims(args)
packages = {}
if len(shims) > 0:
    shimdir = 'projects/' + args['project_name'] + '/app/shims'
    os.makedirs(shimdir, exist_ok=True)
    for shim in shims:
        parts = shim.split('.')
        packages[parts[1]] = ""
        source = 'shims/' + parts[1] + '.py'
        destination = os.path.join(shimdir, parts[1] + '.py')
        if not os.path.exists(source):
            print(f"Error: config.yml names {shim}, but {source} does not exist. "
                  f"Either the module name is wrong or the shim has not been "
                  f"added to this repository's shims/ directory.")
            sys.exit(1)
        # Several projects keep a model class of their own that exists nowhere
        # else. Copying the library version over it used to delete the class the
        # project imports, so regenerating an example broke it. Older projects
        # keep that copy one level up, beside config.yml, rather than in app/ -
        # and only app/ reaches the image, so that one has to be copied in
        # rather than left where it is. Skipping it entirely, as the first
        # version of this guard did, left app/shims/ holding an __init__.py that
        # imports a module which is not there.
        legacy = os.path.join('projects', args['project_name'],
                              'shims', parts[1] + '.py')
        if os.path.exists(destination) and not filecmp.cmp(source, destination, shallow=False):
            # Not "delete it to take the library version": where a legacy copy
            # also exists, deleting this one takes the legacy copy instead.
            fallback = legacy if os.path.exists(legacy) else source
            print(f"Keeping {destination}, which differs from {source}. "
                  f"Delete it to take {fallback}.")
        elif os.path.exists(legacy) and not filecmp.cmp(source, legacy, shallow=False):
            print(f"Using {legacy}, which differs from {source}, and copying it "
                  f"into app/shims/ so it reaches the image. Delete it to take "
                  f"the library version.")
            shutil.copy(legacy, destination)
        else:
            shutil.copy(source, shimdir)
    file = open(shimdir + '/__init__.py', 'w')
    for package in packages:
        file.write('import shims.' + package + "\n")
    file.close()

# Only what this project needs, rather than the same ML stack for everything.
args['requirements'], unknown_shims = requirements_for(
    args.get('model_name'), packages.keys(), args.get('extra_requirements'))
for module in unknown_shims:
    print(f"Warning: no requirements known for shims/{module}.py. "
          f"Add it to lib/requirements.py, or list what it needs under "
          f"extra_requirements in config.yml.")

# Only declare a GPU requirement if the project installs torch. A node reads a
# missing GPUS label as "0", so a CPU-only AIM saying nothing is correct - and
# claiming GPUS=1 GPU_MEMORY=8GB, as every project used to, asks a node for
# hardware the model will never touch. `gpus` and `gpu_memory` in config.yml
# override, for a model that needs one without going through a torch shim.
# The generated test imported the whole shim package unconditionally, and
# shims/__init__.py imports shims.audio, which imports torch and torchaudio.
# So running the test for a model that touches no shim still needed the ML
# stack on the machine running it.
args['uses_shims'] = bool(shims)

args['needs_gpu'] = 'gpus' in args or 'torch' in args['requirements']
args.setdefault('gpus', 1)
args.setdefault('gpu_memory', '8GB')

generate(args['project_name'], 'main.py.tmpl', 'app/main.py', {**args, **manifest})
generate(args['project_name'], 'Dockerfile.tmpl', 'Dockerfile', {**args, **manifest})
generate(args['project_name'], 'requirements.txt.tmpl', 'requirements.txt', {**args, **manifest})
generate(args['project_name'], 'test.py.tmpl', 'test.py', {**args, **manifest})
exit()
