import re
from prompt_toolkit.validation import Validator

def is_valid_project_name(text):
    return text.endswith('-aim')

project_name_validator = Validator.from_callable(
    is_valid_project_name,
    error_message = "Has to end with *-aim",
    move_cursor_to_end = True,
)

def is_valid_identifier(text):
    # An endpoint name becomes a Python method name, so "/removal" generates
    # `async def /removal(self, request)` and the AIM will not even import.
    return text.isidentifier()

identifier_validator = Validator.from_callable(
    is_valid_identifier,
    error_message = "Has to be a valid Python name: letters, digits and underscores, not starting with a digit",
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

# Shims are called with one argument everywhere except an endpoint's OUTPUT
# test shim, which the test template calls with two - the expected value and
# the response - so a comparison can write the response somewhere.
#
# shims.file.base64_to_file(filename, data) only fits that two-argument call.
# It used to be offered everywhere, and as a request or output shim it raised
# TypeError on the first request. Use shims.image.base64_to_jpg or
# shims.audio.base64_to_wav there, which make their own temporary file.
parameters = ['text', 'shims.file.file_to_base64', 'shims.audio.torch_to_wav', 'shims.audio.wav_to_base64',
              'shims.image.base64_to_jpg',
              'shims.audio.base64_to_wav', 'shims.text.ocr_to_text',
              'shims.text.text_and_cost', 'shims.file.file_to_text', 'map.text']

# An OUTPUT test shim beginning with `shims.` is called with two arguments, so
# the one-argument shims above are not valid there. The non-shim entries are,
# because the template prints the response instead of converting it.
output_test_parameters = [p for p in parameters if not p.startswith('shims.')] \
    + ['shims.file.base64_to_file']

def is_parameter_shim(text):
    return text.lower() in parameters

parameter_shim_validator = Validator.from_callable(
    is_parameter_shim,
    error_message = ', '.join(parameters),
    move_cursor_to_end = True,
)

def is_output_test_shim(text):
    return text.lower() in output_test_parameters

output_test_shim_validator = Validator.from_callable(
    is_output_test_shim,
    error_message = ', '.join(output_test_parameters),
    move_cursor_to_end = True,
)
