'''
This FastAPI router module provides endpoints for executing code snippets 
or functions in various programming languages. It allows clients to send 
code execution requests to the API and receives the output and status of 
the executed code.

The router supports the following endpoints:
- POST /execute: Execute a code snippet or function.
- GET /languages: Get the list of supported programming languages.
- GET /health: Check the health status of the code execution service.

The code execution is performed in a secure and isolated environment using the
`code_interpreter` package.

Dependencies:
- fastapi
- pydantic
- code_interpreter


'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/code_interpreter",
    tags=["code_interpreter"]
)

@tags("public", "endpoint", "teting")
@router.get("/")
def testing():
    return  'Test OK'

from app.functions.run_code_snippet_and_capture_results import *

@router.post('/execute/')
@tags("public", "endpoint")
def code_exec(request: Request, item: dict = Body(...)):
    code = item['code']
    print(code)
    output, result = run_code_snippet_and_capture_results(code)
    return {'output': output, 'result': result}