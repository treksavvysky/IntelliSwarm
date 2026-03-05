'''
the package module is for testing purposes and prints this famous greeting to coders.
'''
from app.function_annotations import tags

@tags("testing")
def hello_world():
    """
    Prints 'Hello, World!' to the console.
    """
    print("Hello, World!")
