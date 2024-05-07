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

try:
    os.chdir('projects/' + args['project_name'])
    subprocess.run(["docker", "build", "-t", args['project_name'], "."])
    print("Docker build completed successfully.")
except Exception as e:
    print("An error occurred:", e)
