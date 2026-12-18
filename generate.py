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

manifest = {
    "name": args['model_object'],
    "short_name": args['short_model_name'],
    "version": "0.1",
    "documentation_url": args['doc_url'],
    "license": "Open",
    "terms_of_service": "https://example.com/tos",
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
        # keep that copy one level up, beside config.yml, rather than in app/.
        existing = [p for p in (destination,
                                os.path.join('projects', args['project_name'],
                                             'shims', parts[1] + '.py'))
                    if os.path.exists(p) and not filecmp.cmp(source, p, shallow=False)]
        if existing:
            print(f"Keeping {existing[0]}, which differs from {source}. "
                  f"Delete it to take the library version.")
            continue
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
args['needs_gpu'] = 'gpus' in args or 'torch' in args['requirements']
args.setdefault('gpus', 1)
args.setdefault('gpu_memory', '8GB')

generate(args['project_name'], 'main.py.tmpl', 'app/main.py', {**args, **manifest})
generate(args['project_name'], 'Dockerfile.tmpl', 'Dockerfile', {**args, **manifest})
generate(args['project_name'], 'requirements.txt.tmpl', 'requirements.txt', {**args, **manifest})
generate(args['project_name'], 'test.py.tmpl', 'test.py', {**args, **manifest})
exit()
