import re
from prompt_toolkit.validation import Validator

def is_valid_project_name(text):
    return text.endswith('-aim')

project_name_validator = Validator.from_callable(
    is_valid_project_name,
    error_message = "Has to end with *-aim",
    move_cursor_to_end = True,
)

def is_valid_port(text):
    try:
        int_number = int(text)
        return int_number > 0 and int_number < 64000
    except ValueError:
        return False
    except Exception as e:
        return False

port_validator = Validator.from_callable(
    is_valid_port,
    error_message = "Has to be a number over 0 and under 64k",
    move_cursor_to_end = True,
)

def is_not_empty(text):
    return len(text) > 0

not_empty_validator = Validator.from_callable(
    is_not_empty,
    error_message = "Cannot be empty",
    move_cursor_to_end = True,
)

def is_valid_url(text):
    url_pattern = re.compile(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+')
    match = url_pattern.search(text)
    return match is not None    

url_validator = Validator.from_callable(
    is_valid_url,
    error_message = "Invalid URL",
    move_cursor_to_end = True,
)

def is_bool(text):
    return text.lower() in ['true', 'false', 'yes', 'no', 'y', 'n', 't', 'f']

bool_validator = Validator.from_callable(
    is_bool,
    error_message = "'true', 'false', 'yes', 'no'",
    move_cursor_to_end = True,
)

def is_http_method(text):
    return text.upper() in ['POST', 'GET']

http_method_validator = Validator.from_callable(
    is_http_method,
    error_message = "'POST', 'GET'",
    move_cursor_to_end = True,
)

def is_parameter_type(text):
    return text.lower() in ['text', 'audio.torch_to_wav']

parameter_type_validator = Validator.from_callable(
    is_parameter_type,
    error_message = "'text', 'audio.torch_to_wav'",
    move_cursor_to_end = True,
)
