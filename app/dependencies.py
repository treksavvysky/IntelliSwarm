'''
The module handles app-wide dependencies and configuration information.
It is where global variables are also stored.
'''

def get_current_user():
    # Function place order for when dependencies are imported
    pass

import os
from app.function_annotations import tags

ROUTER_HEADER = '''from fastapi import APIRouter
from app.dependencies import *

'''
ENDPOINT_TEMPLATE_PATH = os.path.join('app','internal','endpoint_template.txt')
ROUTE_TEMPLATE_PATH = os.path.join('app','internal','route_template.txt')


FUNCTION_START_IDENTIFIER = "# /---start function: {function_name}"
FUNCTION_STOP_IDENTIFIER = "# /---stop function"
ENDPOINT_FUNCTION_HEADER = [
    FUNCTION_START_IDENTIFIER,
    '@router.get("/{function_name/")',
    'def {function_name}():',
    FUNCTION_STOP_IDENTIFIER
]

