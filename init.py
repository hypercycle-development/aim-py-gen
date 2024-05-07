import os
import json
import sys
from lib.validation import project_name_validator, port_validator, not_empty_validator, bool_validator, url_validator, http_method_validator, parameter_type_validator
from lib.utils import snake_to_camel
from jinja2 import Environment, PackageLoader, select_autoescape
env = Environment(
    loader = PackageLoader("init"),
    autoescape = select_autoescape()
)

from prompt_toolkit import prompt
from prompt_toolkit.validation import Validator

import yaml

def saveYml(args):
    yaml_folder = 'projects/' + args['project_name']
    yaml_path = yaml_folder + '/config.yml'
    os.makedirs(os.path.dirname(yaml_path), exist_ok=True)
    with open(yaml_path, 'w') as file:
        yaml.safe_dump(args, file)

def loadYml(args):
    yaml_folder = 'projects/' + args['project_name']
    yaml_path = yaml_folder + '/config.yml'
    if os.path.exists(yaml_path):
        with open(yaml_path, 'r') as file:
            return yaml.safe_load(file)
    return args

args = {}
if len(sys.argv) > 1:
    args['project_name'] = sys.argv[1]
    print('Project name: ' + args['project_name'])
else:
    args['project_name'] = prompt('Please enter the name of your project: ', validate_while_typing = True, validator = project_name_validator)

args = loadYml(args)

args['project_description'] = prompt('Please enter a description for this project: ', default = args.get('project_description', ''))
saveYml(args)
args['project_port'] = prompt('Please enter a port number: ', default = args.get('project_port', '4000'), validate_while_typing = True, validator = port_validator)
saveYml(args)
args['project_name_camelcase'] = snake_to_camel(args['project_name'])
saveYml(args)
args['model_name'] = prompt('Please enter the name of the model: ', default = args.get('model_name', ''), validate_while_typing = True, validator = not_empty_validator)
saveYml(args)
args['short_model_name'] = prompt('Please enter a short name for the model: ', default = args.get('short_model_name', ''), validate_while_typing = True, validator = not_empty_validator)
saveYml(args)
args['model_module'] = prompt('Model module to import: ', default = args.get('model_module', args.get('model_name', '')), validate_while_typing = True, validator = not_empty_validator)
saveYml(args)
args['model_object'] = prompt('Model object to import: ', default = args.get('model_object', args.get('model_object', '')), validate_while_typing = True, validator = not_empty_validator)
saveYml(args)
args['model_object_args'] = prompt('Model object arguments: ', default = args.get('model_object_args', args.get('model_object_args', '()')), validate_while_typing = True, validator = not_empty_validator)
saveYml(args)
args['doc_url'] = prompt('Please enter a URL for the model documentation: ', default = args.get('doc_url', 'https://'), validate_while_typing = True, validator = url_validator)
saveYml(args)

if not 'endpoints' in args:
    args['endpoints'] = []

def prompt_endpoint(endpoint):
    endpoint['name'] = prompt('Endpoint name: ', default = endpoint.get('name', ''), validate_while_typing = True, validator = not_empty_validator) 
    saveYml(args)
    endpoint['uri'] = prompt('URI: ', default = endpoint.get('uri', '/'), validate_while_typing = True, validator = not_empty_validator)
    saveYml(args)
    endpoint['input_method'] = prompt('Input HTTP method: ', default = endpoint.get('input_method', 'POST'), validate_while_typing = True, validator = http_method_validator)
    saveYml(args)
    if not 'request_parameters' in endpoint:
        endpoint['request_parameters'] = []
    for param in endpoint['request_parameters']:
        prompt_endpoint_param('Input', param)
    while prompt_yn('input parameter'):
        param = {}
        endpoint['request_parameters'].append(param)
        prompt_endpoint_param('Input', param)
    saveYml(args)
    if not 'output' in endpoint:
        endpoint['output'] = {}
    prompt_endpoint_param('Output', endpoint['output'])
    saveYml(args)
    endpoint['method'] = prompt('Model method: ', default = endpoint.get('method', ''), validate_while_typing = True, validator = not_empty_validator) 
    saveYml(args)
    endpoint['is_public'] = prompt('Is it public? y/n ', default = endpoint.get('is_public', ''), validate_while_typing = True, validator = bool_validator)
    saveYml(args)
    endpoint['documentation'] = prompt('documentation: ', default = endpoint.get('documentation', ''))
    saveYml(args)

def prompt_endpoint_param(inout, param):
    param['name'] = prompt('%s parameter name: ' % inout, default = param.get('name', ''), validate_while_typing = True, validator = not_empty_validator) 
    saveYml(args)
    param['type'] = prompt('%s parameter type: ' % inout, default = param.get('type', ''), validate_while_typing = True, validator = parameter_type_validator)
    saveYml(args)
    param['label'] = prompt('%s parameter label: ' % inout, default = param.get('label', ''))
    saveYml(args)
    param['test'] = prompt('%s parameter test: ' % inout, default = param.get('test', ''))
    saveYml(args)

def prompt_yn(name):
    value = prompt('Do you want to describe another %s? y/n ' % name, default = '', validate_while_typing = True, validator = bool_validator)
    return value in ['t', 'true', 'y', 'yes']

for endpoint in args['endpoints']:
    prompt_endpoint(endpoint)

while prompt_yn('endpoint'):
    endpoint = {}
    args['endpoints'].append(endpoint)
    prompt_endpoint(endpoint)

saveYml(args)
exit()
