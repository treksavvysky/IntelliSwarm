'''
Module: dev_tools
The `dev_tools` module is part of the app.internal package

It provides functionally to review, inspect and modify Python code as part of the deployment process and as an aide in the documentation process. .

'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/dev_tools",
    tags=["dev_tools"]
)

@tags("public", "endpoint")
@router.get("/")
def testing():
    return  'Test OK'

#
