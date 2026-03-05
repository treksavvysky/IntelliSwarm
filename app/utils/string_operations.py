'''
Module for string operations.
'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from pydantic import BaseModel, Field
from app.function_annotations import tags

router = APIRouter(
    prefix="/string_operations"
)

@router.get("/")
def testing():
    return  'Test OK'

#added by Python Code Crafter on 2024-03-18 21:05:18.614944
def reverse_string(input_string: str) -> str:
    """
    Reverses the given string.

    Args:
        input_string (str): The string to be reversed.

    Returns:
        str: The reversed string.
    """
    return input_string[::-1]

class reverse_stringModel(BaseModel):
    input_string: str = Field(..., description="The text to be reversed")

@router.get('/reverse_string/', operation_id='getReverseString', description="returns the string written in reverse")
@tags("public", "endpoint")
def reverse_string_endpoint(input_model: reverse_stringModel) -> str:
    return reverse_string(**input_model.dict())

@tags("internal")
def remove_special_chars(input_string):
    # Using list comprehension
    cleaned_string = ''.join(char for char in input_string if char.isalnum())
    return cleaned_string
