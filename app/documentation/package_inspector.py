'''
"""
Module: package_inspector

The `package_inspector` module provides functionality for inspecting and analyzing Python packages and modules. It offers a set of functions and classes that allow developers to introspect and retrieve information about packages, modules, classes, functions, and their associated attributes.

Key Features:
- Retrieve package and module information, including names, docstrings, and file paths
- Inspect classes and functions within modules, including their names, docstrings, and signatures
- Analyze module dependencies and import statements
- Traverse package and module hierarchies to discover subpackages and submodules
- Generate documentation and API references based on the inspected information
- Provide utilities for searching and filtering packages and modules based on specific criteria

The `package_inspector` module leverages Python's built-in `inspect` module and other standard library modules to provide powerful introspection capabilities. It aims to simplify the process of analyzing and working with Python packages and modules, offering a convenient API for accessing and manipulating package and module information.

Developers can use the functions provided by `package_inspector` to build tools for documentation generation, code analysis, package management, and more. The module abstracts away the complexities of navigating through package and module structures, allowing developers to focus on higher-level tasks.

The `package_inspector` module is designed to be extensible and can be easily integrated into existing Python projects. It follows best practices for code organization, documentation, and testing to ensure reliability and maintainability.
'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/package_inspector",
    tags=["package_inspector"]
)

@router.get("/")
@tags("public", "endpoint")
def testing():
    return  'Test OK'

# added on 2024-03-14 00:22:09.   --   request: Request, item: dict = Body(...)
import pkgutil
import importlib
import json

@router.get('/get_package_info', operation_id="getPackageInfo", description="Retreives detailed information about the specified Python package")
@tags("public", "endpoint")
def get_package_info() -> dict:
    '''
Retrieves detailed information about the specified Python package, including descriptions of its sub-packages and modules. The function dynamically inspects the package named 'app', summarizing the structure and documentation present in docstrings for each component.
    '''
    root_package_name = "app"

    import pkgutil
    import importlib
    import json

    try:
        root_package = importlib.import_module(root_package_name)
    except ModuleNotFoundError:
        return {'error': 'Package not found'}, 404

    package_info = {}
    
    for _, package_name, is_pkg in pkgutil.walk_packages(root_package.__path__, root_package.__name__ + '.'):
        if is_pkg:
            package = importlib.import_module(package_name)
            package_description = package.__doc__ if package.__doc__ else ""
            
            module_info = {}
            for _, module_name, _ in pkgutil.iter_modules(package.__path__):
                full_module_name = f"{package_name}.{module_name}"
                module = importlib.import_module(full_module_name)
                module_description = module.__doc__ if module.__doc__ else ""
                module_info[module_name] = module_description.strip() if module_description else ""
            
            package_info[package_name] = {
                "description": package_description.strip() if package_description else "",
                "modules": module_info
            }
    
    return {'result':'success', 'package_info': package_info}
