import os
import json
import sys
import yaml

import subprocess

from prompt_toolkit import prompt
from prompt_toolkit.validation import Validator

from lib.validation import project_name_validator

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

manifest_folder = 'projects/' + args['project_name']
manifest_path = manifest_folder + '/manifest.json'
with open(manifest_path, 'r') as file:
    manifest = json.load(file)

args = {**args, **manifest}

try:
    os.chdir('projects/' + args['project_name'])
    result = subprocess.run(["docker", "build", "-t", args['project_name'], "."])
    if result.returncode == 0:
        print("Docker build completed successfully.")
    else:
        print(f"Docker build FAILED (exit {result.returncode}).")
        sys.exit(result.returncode)
except Exception as e:
    print("An error occurred:", e)
    sys.exit(1)
