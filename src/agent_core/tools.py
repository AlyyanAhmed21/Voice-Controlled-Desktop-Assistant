# src/agent_core/tools.py

from langchain.tools import tool
import os
import datetime

@tool
def get_current_time() -> str:
    """
    Returns the current date and time as a formatted string.
    Use this tool when you need to know the current time.
    """
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def list_files_in_directory(directory: str = ".") -> str:
    """
    Lists all files and directories in a specified path.
    The default path is the current working directory.
    Use this to understand the contents of a folder.
    Example: 'List the files in the src directory'
    """
    try:
        # Sanitize input to prevent directory traversal attacks
        safe_directory = os.path.abspath(directory)
        if not safe_directory.startswith(os.path.abspath(".")):
            return "Error: Access denied. You can only list files within the project directory."

        files = os.listdir(safe_directory)
        if not files:
            return f"The directory '{safe_directory}' is empty."
        return f"Files in '{safe_directory}':\n" + "\n".join(files)
    except FileNotFoundError:
        return f"Error: The directory '{safe_directory}' was not found."
    except Exception as e:
        return f"An error occurred: {e}"

# We will add more tools here later, like file organization, email summarization, etc.
ALL_TOOLS = [get_current_time, list_files_in_directory]