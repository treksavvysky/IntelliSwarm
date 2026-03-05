"""
Module: endpoints

This module defines API endpoints using FastAPI to interact with deployed code
within a specific domain or functionality area.

Responsibilities:

* **API Router Creation:** Sets up a FastAPI router for the module.
* **Endpoint Definition:** Defines API routes for:
    * Executing deployed functions.
    * Potentially managing deployments (if applicable).
    * Testing functions with provided code snippets.
* **Parameter Handling:**  Extracts function parameters from HTTP requests, 
   including support for Path and Query parameters.
* **Response Formatting:**  Structures API responses appropriately, including
   success results and error messages.

Dependencies:

* Relevant modules containing the deployed code.

Usage Notes:

* Import and mount this module's router in your main FastAPI application.
* Handles API interactions for the deployment process, including code submission, validation, and management of deployed functions. Provides core endpoints with the potential for extension to include advanced deployment workflows, version control, dependency management, and secure authentication/authorization mechanisms. 
"""

# created on 2024-03-18
from fastapi import APIRouter, Request, Body, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, Any
import os
import sys

# add for each module with functions
import app.internal.deployment.deployment_functions as deployment_functions
from app.function_annotations import tags

router = APIRouter(
    prefix="/deployment",
    tags=["deployment_manager_v2"]
)
#
# FunctionDeploymnetModel created on 2024-03-17 15:49:54
# from typing import Dict, Any
class FunctionDeploymentModel(BaseModel):
    package_name: str = Field(..., description="The name of the package where the module resides, optionally prefixed with 'app.'")
    module_name: str = Field(..., description="The name of the module to which the function code will be added.")
    function_name: str = Field(..., description="The name of the function being saved.")
    args: str = Field(..., description="input arguments for the function. Only provide a list of the variable names")
    code: str = Field(..., description="The actual Python code for the function.")
    author: str = Field(..., description="The author of the function code, for tracking and documentation purposes.")
    import_dependencies: str = Field(..., description="a snippet of python code to import required dependencies. each import line must be separated")
    description: str = Field(..., description="A brief description of the function and its purpose.")
    requirements: str = Field(..., description="A list of thrid party packages to be added to the requirements.txt file that are installed with pip install.")
    JSON_return: str = Field(..., description="The output variables to be to returned after calling the API endpoint. It must be in JSON format.")
   
class SaveCodeResponse(BaseModel):
    status: str
    message: str

@router.post("/savefunction/", response_model=Dict[str, Any])
@tags("public", "endpoint")
async def savefunction_endpoint(params: FunctionDeploymentModel) -> SaveCodeResponse:
    '''
    # save the function
    '''
    try:
        result = deployment_functions.save_code_to_module(
            package_name = params.package_name, 
            module_name = params.module_name,
            function_name = params.function_name,
            function_code = params.code,
            author = params.author,
            description = params.description,
        )
        return result
    except Exception as e:
        return {"status": "500" , "message": "There was a problem:" + str(e)}

@router.get("/")
@tags("public", "endpoint")
def testing():
    result = "ok"
    return  {"result": result}
