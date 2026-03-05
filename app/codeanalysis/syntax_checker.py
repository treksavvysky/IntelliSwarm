'''
Module for checking the syntactic validity of Python code.
'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

import ast

@tags("internal")
def is_valid_python_code(code_snippet):
    """
    Checks if the given Python code snippet or function is syntactically valid.

    Parameters:
    - code_snippet (str): A string containing Python code.

    Returns:
    - bool: True if the code is syntactically valid, False otherwise.
    """
    try:
        ast.parse(code_snippet)
        return True
    except SyntaxError:
        return False

router = APIRouter(
    prefix="/syntax_checker",
    tags=["syntax_checker"]
)

@router.get("/")
@tags("public", "endpoint")
def testing():
    return  'Test OK'