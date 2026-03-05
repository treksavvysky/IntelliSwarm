'''
A shared function that executes a given Python code snippet and captures its printed output and a variable called 'result'.
'''
from app.function_annotations import tags
import io
import sys
import os

@tags("internal")
def run_code_snippet_and_capture_results(code):
    """
    Executes a given Python code snippet and captures its printed output.

    Parameters:
    - code (str): A string containing the Python code to be executed. The code should
                  assign its result to a variable named `result` for it to be captured.

    Returns:
    - output (str): The printed output of the code snippet.
    - result (any): The value assigned to the variable `result` in the code snippet. If the
                    code snippet does not assign a value to `result`, this will return None.
    """
    # Redirect standard output
    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout

    # Initialize `result` in case the code snippet does not set it
    result = None
    locals_dict = {'result': result}
    try:
        exec(code,globals(),locals_dict)
        output = new_stdout.getvalue()
        result = locals_dict['result']
    except Exception as e:
        output = f"An error occurred: {e}"
    finally:
        sys.stdout = old_stdout
    print(output)
    return output, result
