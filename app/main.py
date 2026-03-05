'''
app.main.py - launches the FastAPI and all of its highest functions.

It is responsible for importing packages and adding routers contained 
in various packages.

There are depreceted functions that will be removed later.
'''
from fastapi import FastAPI, Request, Body, status
from fastapi.params import Body
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
#from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from app.function_annotations import tags

import dotenv
import importlib
import pkgutil
import inspect
import os
import json



dotenv.load_dotenv()
username=os.getenv('username')
print(f'\nhello, {username}\n')

api_key = os.getenv('OPENAI_API_KEY')
if api_key is None:
    raise ValueError('The OPENAI_API_KEY environment variable is not set.')
print(f'api key is loaded: {api_key}')
function_map = {}
module_map = {}

@tags("internal")
def register_function(function_obj, module_name):
    function_name = function_obj.__name__
    function_map[function_name] = module_name
    module_map[module_name] = function_obj.__module__

@tags("internal")
def import_all_packages(package_name, package_names=None, allowed_tags=None, disallowed_tags=None):
    
    if package_names is None:
        package_names = []

    package = importlib.import_module(package_name)
    globals_to_update = globals()

    for loader, module_name, is_pkg in pkgutil.walk_packages(package.__path__):
        full_module_name = f"{package_name}.{module_name}"
        if is_pkg:
            import_all_packages(full_module_name, package_names, allowed_tags, disallowed_tags)
            package_names.append(full_module_name)
        else:
            module = importlib.import_module(full_module_name)
            globals_to_update[module_name] = module
            print(f"Imported {module_name} directly into the current namespace")
        # Register functions from the module based on allowed tags
            for name, obj in inspect.getmembers(module):
                if inspect.isfunction(obj) and hasattr(obj, "tags"):
                    if disallowed_tags is None or not any(tag in obj.tags for tag in disallowed_tags):
                        if allowed_tags is None or any(tag in obj.tags for tag in allowed_tags):
                            register_function(obj, module_name)
    return package_names
#

top_level_package = "app"
allowed_function_tags = None
disallowed_function_tags = None
package_names = import_all_packages(package_name=top_level_package, allowed_tags=allowed_function_tags, disallowed_tags=disallowed_function_tags)

@tags("internal")
def save_mappings_to_json(app_info_dir):
    mappings = {
        "function_map": function_map,
        "module_map": module_map
    }
    json_file_path = os.path.join("/code", app_info_dir, "function_mappings.json")
    with open(json_file_path, "w") as file:
        json.dump(mappings, file, indent=4)
    print(f"Function mappings saved to {json_file_path}")

save_mappings_to_json('appinfo')

@tags("internal")
def import_all_modules_directly(package_name):
    pass
    package = importlib.import_module(package_name)
    globals_to_update = globals()  # The magic wand that lets you bring the modules to your namespace
    for loader, module_name, is_pkg in pkgutil.walk_packages(package.__path__):
        full_module_name = f"{package_name}.{module_name}"
        if is_pkg:
            import_all_modules_directly(full_module_name)
        else:
            module = importlib.import_module(full_module_name)
            globals_to_update[module_name] = module  # Voila, imported directly by their name
            print(f"Imported {module_name} directly into the current namespace")

from pydantic import BaseModel
import json
from datetime import datetime


import importlib
import importlib.util
import pkgutil

chat_messages = {
    "msg1": {"message": "System Reboot", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sender": "System"},
    "msg2": {"message": "No new messages", "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sender": "Mail"},
    "max_key": 1
}

FUNCTIONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'functions')
loaded_modules={}
load_functions = {}

app = FastAPI(
    title = "Comprehensive API for AI code development",
    description = "API for code development and creating tools and action AI agent assistants",
    version = "v1.0.0",
    servers = [
        {"url": "https://plannedintent.com"}
    ]
)

#templates = Jinja2Templates(directory="templates")  # Assuming a "templates" directory

@app.middleware("http")
async def parse_request_body(request: Request, call_next):
    try:
        request._body = await request.body()
    except Exception:
        # Handle the exception if needed
        # You can log the error or perform any necessary actions
        pass
    # Call the next middleware or route handler
    return await call_next(request)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "exception_type": exc.__class__.__name__,
            "path": request.url.path,
            "method": request.method
        }
    )

@app.get("/")
@tags("public", "endpoint")
def read_root():
  return {"details":f"Hello {username} from the IntelliSwarm - Hosted by PlannedIntent.com"}

@app.get('/status')
@tags("public", "endpoint")
def check_status():
    return "<h1>Hello, FastAPI!</h1>"
  
@app.post('/api/post_message')
@tags("public", "endpoint", "agent tool")
def post_message(message):
    
    data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not 'sender' in data.keys():
        data["sender"] = "Assistant"
    max_key = chat_messages['max_key'] + 1
    next_key = "msg" + str(max_key)
    chat_messages[next_key] = data
    chat_messages['max_key'] = max_key
    return {"status": "Message posted successfully"}

# Endpoint for AI assistants to retrieve and remove a message
@app.get('/api/retrieve_message')
@tags("public", "endpoint", "agent tool")
def retrieve_message():
    # if not chat_messages:
      #  return jsonify([{"date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "message": "No messages"}]), 200

    #json_string = json.dumps(chat_messages)
    keys = ['max_key']
    return {k: v for k, v in chat_messages.items() if k not in keys}

# allows an AI coding assistant to deploy code to the code base
@app.post('/deploy')
@tags("public", "endpoint", "agent tool")
async def deploy_python_code_to_server(request: Request, item: dict = Body(...)):
    data = item
    #print(data)
    #data = add_log_decorator_to_json(data)
    try:
        function_name = data['function_name']
    except:
        function_name = 'example'
    try:
        function_description = data['description']
    except:
        function_descripton = 'we do not know what this function does'
    try:
        function_code = data['function_code']
    except:
        return {'result' : "Falied to find the code. Please use the parameter or identifier 'function_code' in your post rquest."}

    # Save the function as a .py file
    try:
        filepath = os.path.join(FUNCTIONS_DIR, f"{function_name}.py")
    except:
        return {'error':'could not create filepath'}
    
    try:
        with open(filepath, 'w') as file:
            file.write(function_code)
    except:
        return {'error':'writing function file to' + filepath}

    return {"status": "success", "message": f"{function_name} deployed successfully."}

# 
# adding routers for new end_points here at end of file   
app.include_router(endpoint_manager.router)
app.include_router(deployment_manager.router)
app.include_router(task_endpoints.router)
app.include_router(code_interpreter.router)
app.include_router(weather_utilities.router)
app.include_router(package_inspector.router)
app.include_router(package_manager.router)
app.include_router(system_utils.router)
app.include_router(string_operations.router)
app.include_router(dev_tools.router)
app.include_router(endpoints.router)
app.include_router(syntax_checker.router)
app.include_router(function_testing.router)
app.include_router(agent_memory_endpoints.router)
app.include_router(pm_endpoints.router)
app.include_router(message_system.mailbox_router)
# app.include_router(mailbox.router)
# Continuing from the FastAPI app instance definition...
#from app.openapi_utils import generate_openapi_yaml_for_functions, generate_openapi_spec

# Define your list of function names (operation IDs)
#function_names = ["getReverseString", "getPackageInfo"]

# Generate the OpenAPI spec in YAML format
#openapi_yaml = generate_openapi_yaml_for_functions(app, function_names)
#print(openapi_yaml)

@tags("internal")
def iter_functions(package):
    functions = {}
    for _, module_name, _ in pkgutil.iter_modules(package.__path__):
        module = __import__(package.__name__ + '.' + module_name, fromlist=['*'])
        for _, obj in inspect.getmembers(module, inspect.isfunction):
            if inspect.getmodule(obj) == module:
                functions[obj.__name__] = obj
        if hasattr(module, '__path__'):
            functions.update(iter_functions(module))
    return functions

#
#function_names = ['reverse_string_endpoint', 'get_package_info']
#functions = {}
#for package_name in package_names:
#    package = importlib.import_module(package_name)
#    functions.update(iter_functions(package))

#funcs=[]
#for func in function_names:
#    funcs.append(functions[func]) 
## 
#openapi_yaml = generate_openapi_spec(app, funcs)
#print(openapi_yaml)
#
from app.utils import logging
print(logging.current_datetime())

