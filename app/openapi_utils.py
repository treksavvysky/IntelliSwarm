from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.params import Body
import yaml
import json
import inspect
from pydantic import BaseModel, Field
from typing import get_type_hints
from app.function_annotations import tags

####

@tags('public', 'agent tool')
def generate_openapi_yaml_for_functions(app: FastAPI, function_names: list) -> str:
    """
    Generates an OpenAPI specification in YAML format for specified functions.

    Args:
        app (FastAPI): The FastAPI application instance.
        function_names (list): A list of function names for which to generate the OpenAPI spec.

    Returns:
        str: The OpenAPI specification in YAML format.
    """
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        openapi_version=app.openapi_version,
        description=app.description,
        routes=app.routes,
        servers=app.servers,
    )

    # Filter paths to include only those that match the specified function names
    filtered_paths = {}
    for path, path_item in openapi_schema["paths"].items():
        for method in path_item:
            operation = path_item[method]
            if operation.get("operationId", "") in function_names:
                if path not in filtered_paths:
                    filtered_paths[path] = {}
                filtered_paths[path][method] = operation

    # Create a partial OpenAPI schema with filtered paths
    partial_openapi_schema = {
        "openapi": openapi_schema["openapi"],
        "info": openapi_schema["info"],
        "servers": openapi_schema['servers'],
        "paths": filtered_paths,
    }
    #
    # Convert to YAML
    openapi_yaml = yaml.dump(partial_openapi_schema, sort_keys=False)

    return openapi_yaml


@tags("public", "agent tool")
def generate_openapi_spec(app: FastAPI, functions: list):

    temp = get_openapi(
        title=app.title,
        version=app.version,
        openapi_version=app.openapi_version,
        description=app.description,
        routes=app.routes,
        servers=app.servers,
    )

    openapi_spec = {
        "openapi": temp['openapi'],
        "info": temp['info'],
        "paths": {}
    }

    function_names = [func.__name__ for func in functions]
    for route in app.routes:
        if hasattr(route, "endpoint") and route.endpoint.__name__ in function_names:
            func = route.endpoint
            path = route.path
            operation_id = route.operation_id
            description = route.description
            # Get the HTTP method from the route
            http_method = route.methods
            method = next(iter(http_method)).lower()
            # Get the request body schema from the function parameters
            func_params = inspect.signature(func).parameters
            openapi_spec["paths"][path] = {
                method: {
                    "operationId": operation_id,
                    "description": description,
                    "deprecated": False
                }
            }
            request_body_schema = {
                "type": "object",
                "properties": {},
                "required": []
            }
            for param_name, param in func_params.items():
                if param.annotation == Body:
                    request_body_schema["properties"][param_name] = {"type": "string"}
                    if param.default == inspect.Parameter.empty:
                        request_body_schema["required"].append(param_name)
                elif inspect.isclass(param.annotation) and issubclass(param.annotation, BaseModel):
                    model_class = param.annotation
                    request_body_schema["properties"] = {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }

                    model_properties = model_class.schema_json(indent=2)
                    model_dict = json.loads(model_properties)
                    required_fields = [field_name for field_name, field in model_class.__fields__.items() if field.is_required]
                openapi_spec["paths"][path][method] = {
                    "operationId": operation_id,
                    "description": description,
                    "deprecated": False,
                    "requestBody": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": model_dict['properties'],
                                        "required": required_fields
                                    }
                                },
                            "required": bool(request_body_schema["required"])
                            }
                        },
                }
            openapi_spec["paths"][path][method]["responses"] = {
                "200": {
                    "description": f"The results of the function: {func.__name__}",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type:": "object",
                                "properties": {
                                    "result": {
                                        "type": "string",
                                        "example": "success"
                                    }
                                }
                            }  
                        }
                    }
                }
            }
    return yaml.dump(openapi_spec)

temp_openapi_spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "FastAPI Application",
            "version": "1.0.0"
        },
        "paths": {}
    }