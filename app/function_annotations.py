'''
function annotations allow for tagging
'''
from typing import List

def tags(*tag_list: List[str]):
    def decorator(func):
        if not hasattr(func, "tags"):
            func.tags = []
        func.tags.extend(tag_list)
        return func
    return decorator