'''
Functions designed to save message to a chat message with its corresponding details such as timestamp, sender, subject, etc...
'''
import datetime
from app.function_annotations import tags
# Define the list to store chat messages with categories and timestamps
Chat_Message = []

@tags("Agent Tools")
def save_message_with_details(message, category="General"):
    """
    Saves a message with timestamp and category to the Chat_Message list.
    
    Parameters:
    - message (str): The message to be saved.
    - category (str): The category of the message (e.g., 'System Reboot', 'Warning', 'Error'). Default is 'General'.
    
    Returns:
    - None
    """
    # Get the current timestamp
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create a message record
    message_record = {
        "timestamp": timestamp,
        "category": category,
        "message": message
    }
    
    # Add the message record to the Chat_Message list
    Chat_Message.append(message_record)
    print(f"Message saved in category '{category}': {message}")
