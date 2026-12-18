import os
import sys
from lib.validation import project_name_validator, port_validator, not_empty_validator, bool_validator, url_validator, http_method_validator, parameter_shim_validator, identifier_validator, output_test_shim_validator
from lib.utils import snake_to_camel
from jinja2 import Environment, PackageLoader, select_autoescape
import yaml
env = Environment(
    loader = PackageLoader("init"),
    autoescape = select_autoescape()
)

from prompt_toolkit import prompt
from prompt_toolkit.validation import Validator

class Configure:
    def __init__(self):
        self.args = {}
        if len(sys.argv) > 1:
            self.args['project_name'] = sys.argv[1]
            print('Project name: ' + self.args['project_name'])
        else:
            self.prompt('project_name', 'Please enter the name of your project: ', '', project_name_validator)
        self.yaml_folder = 'projects/' + self.args['project_name']
        self.yaml_path = self.yaml_folder + '/config.yml'
        if os.path.exists(self.yaml_path):
            with open(self.yaml_path, 'r') as file:
                self.args = yaml.safe_load(file)

    def saveYml(self):
        os.makedirs(os.path.dirname(self.yaml_path), exist_ok=True)
        with open(self.yaml_path, 'w') as file:
            yaml.safe_dump(self.args, file)

    def prompt(self, map, key, description, default, validator=None):
        map[key] = prompt(description, default=map.get(key, default), validate_while_typing=True, validator=validator)
        self.saveYml()

    def prompt_yn(self, name):
        value = prompt('Do you want to describe another %s? y/n ' % name, default = '', validate_while_typing = True, validator = bool_validator)
        return value in ['t', 'true', 'y', 'yes']
    
    def configure(self):
        self.prompt(self.args, 'project_description', 'Please enter a description for this project: ', '', not_empty_validator)
        self.prompt(self.args, 'project_port', 'Please enter a port number: ', '4000', port_validator)
        self.args['project_name_camelcase'] = snake_to_camel(self.args['project_name'])
        self.prompt(self.args, 'model_name', 'Please enter the name of the model: ', '', not_empty_validator)
        self.prompt(self.args, 'short_model_name', 'Please enter a short name for the model: ', '', not_empty_validator)
        self.prompt(self.args, 'model_module', 'Model module to import: ', '', not_empty_validator)
        self.prompt(self.args, 'model_object', 'Model object to import: ', '', not_empty_validator)
        self.prompt(self.args, 'model_object_args', 'Model object arguments: ', '()', not_empty_validator)
        self.prompt(self.args, 'doc_url', 'Please enter a URL for the model documentation: ', 'https://', url_validator)
        # Asked rather than assumed. The AIM's manifest states a licence to
        # whoever calls it, and that is the author's to choose - this used to
        # be hardcoded to "Open", which is not a licence. `unspecified` is the
        # default so that declining to answer says nothing rather than
        # something untrue.
        self.prompt(self.args, 'license',
                    'Licence for this AIM (eg MIT, Apache-2.0): ',
                    'unspecified', not_empty_validator)
        if not 'endpoints' in self.args:
            self.args['endpoints'] = []
        for endpoint in self.args['endpoints']:
            self.prompt_endpoint(endpoint)
        while self.prompt_yn('endpoint'):
            endpoint = {}
            self.args['endpoints'].append(endpoint)
            self.prompt_endpoint(endpoint)

    def prompt_endpoint(self, endpoint):
        self.prompt(endpoint, 'name', 'Endpoint name: ', '', identifier_validator) 
        self.prompt(endpoint, 'uri', 'URI: ', '/', not_empty_validator)
        self.prompt(endpoint, 'input_method', 'Input HTTP method: ', 'POST', http_method_validator)
        if not 'request_parameters' in endpoint:
            endpoint['request_parameters'] = []
        for param in endpoint['request_parameters']:
            self.prompt_endpoint_param('Input', param)
        while self.prompt_yn('input parameter'):
            param = {}
            endpoint['request_parameters'].append(param)
            self.prompt_endpoint_param('Input', param)
        if not 'output' in endpoint:
            endpoint['output'] = {}
        self.prompt_endpoint_param('Output', endpoint['output'])
        self.prompt(endpoint, 'method', 'Model method: ', '', not_empty_validator) 
        self.prompt(endpoint, 'is_public', 'Is it public? y/n ', '', bool_validator)
        self.prompt(endpoint, 'documentation', 'documentation: ', '')

    def prompt_endpoint_param(self, inout, param):
        self.prompt(param, 'name', '%s parameter name: ' % inout, '', not_empty_validator) 
        self.prompt(param, 'shim', '%s parameter shim: ' % inout, '', parameter_shim_validator)
        self.prompt(param, 'label', '%s parameter label: ' % inout, '')
        self.prompt(param, 'test', '%s parameter test: ' % inout, '')
        # An output test shim is called with two arguments, so it has its own list.
        test_validator = output_test_shim_validator if inout == 'Output' else parameter_shim_validator
        self.prompt(param, 'test_shim', '%s parameter test shim: ' % inout, '', test_validator)

try:
    configure = Configure()
    configure.configure()
except KeyboardInterrupt:
    print("Interrupted with control-C!")
exit()
