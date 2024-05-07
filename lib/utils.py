import json

def snake_to_camel(snake_case):
    components = snake_case.split('-')
    return ''.join(x.title() for x in components)
