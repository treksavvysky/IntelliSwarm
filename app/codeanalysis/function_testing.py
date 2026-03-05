'''
Module for testing functions dynamically within the application.
'''
from fastapi import APIRouter, Request, Body, HTTPException
from app.dependencies import *
from app.utils import file_operations

from fastapi import APIRouter
import importlib
from typing import Any, Dict

router = APIRouter(
    prefix="/codeanalysis",
    tags=["codeanalysis"]
)

from pydantic import BaseModel, Field
from app.function_annotations import tags

class TestFunctionRequest(BaseModel):
    package_name: str
    module_name: str
    function_name: str
    input_parameters: Dict[str, Any] = Field(..., example={"input_string": "hello"})

@router.post("/test_function/")
@tags("endpoint", "public")
def test_function(request_body: TestFunctionRequest) -> Any:
    """
    Dynamically tests a specified function with given input parameters through a FastAPI endpoint.

    Args:
        package_name (str): The name of the package where the function is located.
        module_name (str): The name of the module where the function is located.
        function_name (str): The name of the function to be tested.
        input_parameters (Dict[str, Any]): A dictionary of input parameters to be passed to the function.

    Returns:
        Any: The output of the function being tested.
    """
    module_path = f"app.{request_body.package_name}.{request_body.module_name}"
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError:
        return {'error': "status_code=404", "message": f"detail='Module {module_path} not found."}

    try:
        func = getattr(module, request_body.function_name)
    except AttributeError:
        return {"error": "status_code=404", "messsage": f"detail='Function {request_body.function_name} not found in {module_path}."}

    # Execute the function with the provided parameters
    result = func(**request_body.input_parameters)
    
    return {"result": result}

@router.get("/")
@tags("endpoint", "public")
def testing():
    return  'Test OK'