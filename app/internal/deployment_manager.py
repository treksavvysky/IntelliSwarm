'''
The deployment manager is under construction.
'''
from fastapi import APIRouter, Request, Body, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime

from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

import os
import sys

router = APIRouter(
    prefix="/deployment_manager",
    tags=["deployment_manager"]
)

@router.get("/")
@tags("public", "endpoint")
def testing():
    result = "ok"
    return  {"result": result}

# FunctionDeploymnetModel created on 2024-03-17 15:49:54
# from typing import Dict, Any
class FunctionDeploymentModel(BaseModel):
    package_name: str = Field(..., description="The name of the package where the module resides, optionally prefixed with 'app.'")
    module_name: str = Field(..., description="The name of the module to which the function code will be added.")
    function_name: str = Field(..., description="The name of the function being saved.")
    code: str = Field(..., description="The actual Python code for the function.")
    author: str = Field(..., description="The author of the function code, for tracking and documentation purposes.")
    description: str = Field(..., description="A brief description of the function and its purpose.")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="The timestamp when the function deployment was submitted.")

@router.post('/save_code_to_module')
@tags("public", "endpoint")
def save_code_to_module(request: Request, savecode: FunctionDeploymentModel = Body(...)):
    """
    Saves provided function code to the specified package module, stripping 'app.' prefix from the package name if present.

    Args:
    - package_name (str): The name of the package where the module resides, with optional 'app.' prefix.
    - module_name (str): The name of the module to which the function code will be added.
    - code (str): The actual Python code for the function.
    - function_name (str): The name of the function being saved.
    - author (str): The name of the author

    Returns:
    - Dict[str, Any]: A dictionary with the status of the operation and a message.
    """
    package_name = savecode.package_name
    module_name = savecode.module_name
    function_code = savecode.code
    function_name = savecode.function_name
    author = savecode.author
    current_datetime = savecode.timestamp

    # Strip 'app.' prefix from the package name if present
    normalized_package_name = package_name.removeprefix('app.')
    
    # Validate inputs
    if not all([normalized_package_name.isidentifier(), module_name.isidentifier(), function_name.isidentifier()]):
        return {"status": "error", "message": "Invalid package, module, or function name."}
    
    # Check if the package exists
    package_path = os.path.join("app", normalized_package_name)
    if not os.path.isdir(package_path):
        return {"status": "error", "message": f"Package '{normalized_package_name}' does not exist."}
    
    # Check if the module exists
    module_path = os.path.join(package_path, f"{module_name}.py")
    if not os.path.isfile(module_path):
        return {"status": "error", "message": f"Module '{module_name}' does not exist in package '{normalized_package_name}'."}
    
    # Check if the function already exists in the module
    with open(module_path, "r") as module_file:
        module_content = module_file.read()
        if f"def {function_name}(" in module_content:
            return {"status": "error", "message": f"Function '{function_name}' already exists in module '{module_name}'."}
    
    # Append the function code to the module
    with open(module_path, "a") as module_file:
        module_file.write(f"\n\n#added by {author} on {current_datetime}\n{function_code}")
    
    return {"status": "success", "message": f"Function '{function_name}' saved to {module_path}."}
# added on 2024-03-17 19:26:10

from typing import Dict, Any
import inspect

@tags("intenal")
def get_imported_modules():
    module_names = sorted(sys.modules.keys())
    return module_names

@tags("internal")
def get_app_modules():
    app_modules = [(module, sys.modules[module]) for module in sys.modules.keys() if module.startswith("app.")]
    return sorted(app_modules, key=lambda x: x[0])

@tags("internal")
def get_function_details(function_obj):
    details = {}
    details["name"] = function_obj.__name__
    details["docstring"] = inspect.getdoc(function_obj)
    details["source_code"] = inspect.getsource(function_obj)
    sig = inspect.signature(function_obj)
    signature_dict = {
        "parameters": [
            {
                "name": param.name,
                "kind": str(param.kind),
                "default": str(param.default if param.default != inspect.Parameter.empty else None),
                "annotation": str(param.annotation if param.annotation != inspect.Parameter.empty else None),
            }
            for param in sig.parameters.values()
        ],
        "return_annotation": str(sig.return_annotation if sig.return_annotation != inspect.Signature.empty else None),
    }
    #                
    details["arguments"] = signature_dict
    details["file"] = inspect.getfile(function_obj)
    details["line_number"] = inspect.getsourcelines(function_obj)[1]
    return details

@router.get('/access_prescribed_function')
@tags("public", "endpoint")
def access_prescribed_function(request: Request, item: dict = Body(...)):
    '''
Provides access to a prescribed function by name, creating a new FastAPI endpoint. It searches for the function within the specified module and package, returning details about the function if found.
    '''
    function_name = item['function_name']

    """
    Accesses a prescribed function by name and provides details about it.

    Args:
    - function_name (str): The name of the function to access.

    Returns:
    - Dict[str, Any]: Details about the function if found; otherwise, raises HTTPException.
    """
    # Attempt to find the function in the global scope
    app_modules = get_app_modules()
    for module_name, module_obj in app_modules:
        if inspect.ismodule(module_obj):
            function_obj = getattr(module_obj, function_name, None)
            if function_obj and inspect.isfunction(function_obj):
                function_details = get_function_details(function_obj)
                return {
                    "function_name": function_name,
                    "module_name": module_name,
                    "details": function_details
                    }
    return {"error":"I don't know what is going on?????"}

# "details": function_details
# added on 2024-03-18 02:06:32
import os
from fastapi import APIRouter
import inspect
from pydantic import BaseModel
from typing import get_type_hints

@router.post('/add_endpoint_with_existing_function')
@tags("public", "endpoint")
def add_endpoint_with_existing_function(request: Request, item: dict = Body(...)):
    '''
Adds a new FastAPI endpoint to an existing router in a specified package module, designed to call an already existing function. It uses get_function_details to obtain information about the function, including its parameters, to dynamically create a BodyModel class for the endpoint.
    '''
    package_name = item['package_name']
    module_name = item['module_name']
    endpoint_path = item['endpoint_path']
    http_method = item['http_method']
    function_name = item['function_name']

    # This is a placeholder for the actual implementation
    # that retrieves a function's details such as parameters and returns
    pass

@tags('internal')
def create_body_model(function):
    parameters = inspect.signature(function).parameters
    fields = {param_name: (param.annotation, ...) for param_name, param in parameters.items()}
    return type(f'{function.__name__}BodyModel', (BaseModel,), fields)

@tags("public", "agent tool" )
def add_endpoint_with_existing_function(package_name: str, module_name: str, endpoint_path: str, http_method: str, function_name: str):
    function_details = get_function_details(function_name)
    if not function_details:
        return {'status': 'error', 'message': f'Function {function_name} not found.'}

    BodyModel = create_body_model(function_details['function'])

    module_path = os.path.join('app', package_name, f'{module_name}.py')
    if not os.path.exists(module_path):
        return {'status': 'error', 'message': f'Module {module_name} does not exist in package {package_name}.'}

    endpoint_code = f"""@router.{http_method.lower()}('{endpoint_path}', response_model={function_details['return_type']})
async def endpoint(body: BodyModel):
    return {function_name}(**body.dict())
"""

    with open(module_path, 'a') as file:
        file.write(f'\n{endpoint_code}')

    return {'status': 'success', 'message': f'Endpoint {endpoint_path} added to {module_name}.'}
#"import os\nfrom fastapi import APIRouter\nimport inspect\nfrom pydantic import BaseModel\nfrom typing import get_type_hints\n\n\ndef get_function_details(function_name: str):\n # This is a placeholder for the actual implementation\n # that retrieves a function's details such as parameters and returns\n pass\n\n\ndef create_body_model(function):\n parameters = inspect.signature(function).parameters\n fields = {param_name: (param.annotation, ...) for param_name, param in parameters.items()}\n return type(f'{function.__name__}BodyModel', (BaseModel,), fields)\n\n\ndef add_endpoint_with_existing_function(package_name: str, module_name: str, endpoint_path: str, http_method: str, function_name: str):\n function_details = get_function_details(function_name)\n if not function_details:\n return {'status': 'error', 'message': f'Function {function_name} not found.'}\n\n BodyModel = create_body_model(function_details['function'])\n\n module_path = os.path.join('app', package_name, f'{module_name}.py')\n if not os.path.exists(module_path):\n return {'status': 'error', 'message': f'Module {module_name} does not exist in package {package_name}.'}\n\n endpoint_code = f\"\"\"@router.{http_method.lower()}('{endpoint_path}', response_model={function_details['return_type']})\nasync def endpoint(body: BodyModel):\n return {function_name}(**body.dict())\n\"\"\"\n\n with open(module_path, 'a') as file:\n file.write(f'\\n{endpoint_code}')\n\n return {'status': 'success', 'message': f'Endpoint {endpoint_path} added to {module_name}.'}"