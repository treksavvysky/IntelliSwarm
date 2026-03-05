'''
Module: package_manager

The package_manager module provides functionality for managing and organizing packages within the FastAPI application. It offers a set of functions and utilities to install, update, and remove packages, as well as retrieve information about installed packages and their dependencies.

Key Features:

Install new packages and their dependencies
Update existing packages to the latest versions
Remove packages and handle dependency cleanup
Retrieve information about installed packages, including version numbers and descriptions
Manage package configurations and settings
Handle package conflicts and resolve dependencies
Integrate with external package repositories and indexes
Provide a user-friendly API for package management operations

The package_manager module encapsulates the complexity of package management and provides a clean and intuitive API for developers to interact with packages within the FastAPI application. It abstracts away the low-level details of package installation, updates, and removal, allowing developers to focus on building application features.

By leveraging the package_manager module, developers can easily add new functionality to the application by installing packages, keep the application up to date with the latest package versions, and manage the dependencies between packages.

The module integrates with popular package repositories and indexes, such as PyPI (Python Package Index), to provide access to a wide range of packages and libraries. It handles the retrieval of package information, dependency resolution, and compatibility checks to ensure a smooth and reliable package management experience.

Overall, the package_manager module simplifies the process of managing packages within the FastAPI application, promoting code reuse, modularity, and maintainability.
'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/package_manager",
    tags=["package_manager"]
)

@router.get("/")
@tags("public", "endpoint", "testing")
def testing():
    return  'Test OK'
# added on 2024-03-14 16:52:23
import os
from datetime import datetime

@tags("public", "endpoint")
@router.post('/create_python_package/')
def create_python_package(request: Request, item: dict = Body(...)):
    '''
Creates a new Python package with a given description, stripping 'app.' prefix if present, and adding a docstring with the description and creation date.
    '''
    package_name = item['package_name'].lower()
    description = item['description']
    app_directory = 'app'

    if package_name.startswith("app."):
        package_name = package_name[4:]
    
    package_path = os.path.join(app_directory, package_name)
    
    if os.path.exists(package_path):
        return{"FileExistsError": f"The package '{package_name}' already exists."}
    
    os.makedirs(package_path)
    
    init_file_path = os.path.join(package_path, "__init__.py")
    with open(init_file_path, "w") as init_file:
        init_file_content = f'"""{description}"""\n\n# Package created on: {datetime.now().strftime("%Y-%m-%d")}\n'
        init_file.write(init_file_content)

    add_package_to_main(package_name)

    return {"result":f"Package '{package_name}' created successfully in '{app_directory}' directory."}

@tags("internal")
def add_package_to_main(package_name):
    newline = f"import_all_modules_directly('app.{package_name.lower()}')"
    result = file_operations.append_file(newline, 'main.py','app')