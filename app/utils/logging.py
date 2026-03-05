'''
Functions that assist with logging
'''
from datetime import datetime, timedelta
from app.function_annotations import tags

@tags("public", "agent tool")
def current_datetime():
    curr_time = datetime.now()
    EST = curr_time - timedelta(hours=4)
    curr_clock = EST.strftime("%Y-%m-%d %H:%M:%S") 
    return curr_clock


