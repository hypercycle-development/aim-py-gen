import os
import shutil
import json
import sys
from lib.validation import project_name_validator, port_validator, not_empty_validator, bool_validator, url_validator, http_method_validator
from lib.utils import snake_to_camel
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

shutil.copytree("shims", "projects/" + args['project_name'] + "/shims", dirs_exist_ok=True)  
generate(args['project_name'], 'main.py.tmpl', 'app/main.py', {**args, **manifest})
generate(args['project_name'], 'Dockerfile.tmpl', 'Dockerfile', {**args, **manifest})
generate(args['project_name'], 'requirements.txt.tmpl', 'requirements.txt', {**args, **manifest})
generate(args['project_name'], 'test.py.tmpl', 'test.py', {**args, **manifest})
exit()
