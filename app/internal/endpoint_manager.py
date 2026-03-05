'''
"""
Module: endpoint_manager

The `endpoint_manager` module provides functionality for managing and organizing API endpoints within a Python application. It offers a set of functions and utilities to create, modify, and retrieve information about API routes and their associated package modules.

Key Features:
- Create new package modules to group related API routes
- Add new API routes within existing package modules
- List installed packages and their associated routes
- Retrieve information about specific API routes and their handlers
- Modify existing API routes and update their configurations
- Validate and sanitize route configurations to ensure consistency and security
- Integrate with popular web frameworks and libraries (e.g., Flask, FastAPI)

Core Functions:

1. `add_route(package_name: str, route_name: str, route_config: dict) -> None`:
   - Creates a new API route within a specified package module.
   - `package_name`: The name of the package module to add the route to.
   - `route_name`: The name or path of the new API route.
   - `route_config`: A dictionary containing the route configuration, including HTTP methods, handler functions, and any additional metadata.

2. `add_package(package_name: str) -> None`:
   - Creates a new package module to group related API routes.
   - `package_name`: The name of the new package module.

3. `list_installed_packages() -> List[str]`:
   - Retrieves a list of all installed packages in the current Python environment.
   - Returns a list of package names.


The `endpoint_manager` module provides a centralized and organized approach to managing API endpoints within a Python application. It allows developers to easily create and maintain a structured hierarchy of API routes, grouped by package modules.

By leveraging the functions provided by `endpoint_manager`, developers can quickly add new API routes, create package modules to organize related routes, and retrieve information about existing routes. The module also offers utility functions for validating route configurations and sanitizing route names to maintain consistency and security.

The `endpoint_manager` module integrates seamlessly with popular web frameworks and libraries, such as Flask and FastAPI, making it easy to incorporate into existing projects. It promotes code reusability, maintainability, and scalability by providing a clear and intuitive interface for managing API endpoints.

Note: The `list_installed_packages` function relies on the `pip` package manager to retrieve the list of installed packages. Make sure `pip` is available in the Python environment where the `endpoint_manager` module is used.
'''

from pydantic import BaseModel
import os
from datetime import datetime
from app.function_annotations import tags

class Item(BaseModel):
    package_name: str
    module_name: str
    description: str | None = None
    file_data: str

from fastapi import APIRouter, Request, Body
from app.dependencies import *  # testing for importing dependency
from app.utils import file_operations, string_operations

router = APIRouter(
    prefix="/manage_endpoints",
    tags=["manage_endpoints"]
)

@tags("public", "endpoint", "testing")
@router.get("/")
def testing():
    try:
        result = remove_endpoint('routers','task_manager','hello_world')
    except:
        return "fail"
    return  {"result": result}
    function_data='''
def hello_world():
    print('hello world')
'''
    # add routes to router module
    # new_route_function = 

@router.post("/add_router/")
@tags("public", "endpoint")
def create_endpoint(item: Item):
    # we need to make sure the module doesn't already exit
    app_directory = 'app'
    package_name = item.package_name
    if item.package_name.startswith("app."):
        package_name = package_name[4:]
    module_path = os.path.join(app_directory, package_name.replace(".","/").lower() , item.module_name + '.py')
    if os.path.exists(module_path):
        return{"FileExistsError": f"The module '{item.module_name}' already exists."}
    try:
        create_packagemodule(item.package_name, item.module_name, item.description, item.file_data)
        add_router_to_main(item.module_name)
    except:
        return {"result": f"unable to create package module: {item.module_name}"}
    return {"result": "New module created"}

@tags("internal")
def create_packagemodule(package_name, module_name, description, file_data):
    file_path = os.path.join('app', package_name.replace(".","/").lower(), module_name +'.py')
    replacements = {"((endpoint))": module_name, "((description))": description, "((data))": file_data}
    file_operations.replace_text_in_template(ENDPOINT_TEMPLATE_PATH, replacements, file_path)

@tags("internal")
def add_router_to_main(endpoint_name):
    newline = f'app.include_router({endpoint_name.lower()}.router)'
    result = file_operations.append_file(newline, 'main.py','app')

@tags("internal")
def remove_endpoint(package_name, module_name, endpoint):
    file_path = os.path.join('app',package_name.lower(),module_name.lower() + '.py')
    file_operations.remove_code_block(file_path, f'# /---start function: {endpoint}', '# /---end function')
    return f"function {endpoint} removed"

@tags("internal")
def add_string_to_list(existing_list, additional_text):
    new_lines = additional_text.split('\n')
    existing_list.extend(new_lines)

class DynamicRouteParams(BaseModel):
    package_name: str
    module_name: str
    endpoint: str
    method: str
    function_name: str
    function_description: str
    kwargs: str
    function_code: str
    JSON_return:  str
    import_dependencies: str


@router.post("/add_route/")
@tags("public", "endpoint")
def add_route_endpoint(params: DynamicRouteParams = Body(...)):
    if params.package_name.startswith('app.'):
        package_name = params.package_name[4:]
    else:
        package_name = params.package_name
    file_path = os.path.join('app',package_name.lower(), params.module_name +'.py')
    # code added Sat Mar 16
    valid_methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
    if params.method.upper() in valid_methods:
        # Valid HTTP request method
        # Proceed with the request
        pass
    else:
        # Invalid HTTP request method
        # Handle the error or raise an exception
        return {"error": f"Invalid or missing HTTP request method: {params.method}"}
    try:
        arguments = ""
        for argument in params.kwargs.split():
            argument = argument.replace(",", "").replace(" ", "")
            arguments = arguments + (f"    {argument} = item['{argument}']\n")
        print('\n{params.function_code}\n')
        split_string = params.function_code.split('def',1)[1]
        print('\n{split_string}\n')
        function_code = 'def' + split_string
        function_code = string_operations.strip_first_line_if_def(function_code)
        print('\n{function_code}\n')
        current_datetime = datetime.now()
        replacements = {
            "((date_added))": current_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            "((import))": params.import_dependencies,
            "((method))": params.method.lower(),
            "((endpoint))": ("/" + params.function_name) if params.endpoint == "" else ("/" + params.endpoint if not params.endpoint.startswith("/") else params.endpoint),
            "((description))": params.function_description,
            "((function_name))": params.function_name,
            "((arguments))": arguments,
            "((function_code))": function_code
            }
        file_operations.replace_text_in_template(ROUTE_TEMPLATE_PATH, replacements, file_path, new_file = False)
        return {"message": "Dynamic route added successfully"}
    except Exception as e:
        return {"error": str(e)}
#
# added on 2024-03-13 23:28:39
from pkg_resources import working_set
@router.get('/list_installed_packages')
@tags("public", "endpoint")
def list_installed_packages(request: Request, item: dict = Body(...)):
    '''
Extracts and returns a list of installed packages and modules in the application. This function leverages the `pkg_resources` library to iterate through installed distributions, extracting their names and versions, providing a comprehensive overview of the application's dependencies.
    '''
    packages_list = [{'name': dist.project_name, 'version': dist.version} for dist in working_set]
    return {'packages': packages_list}


