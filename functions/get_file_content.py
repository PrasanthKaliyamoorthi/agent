import os
from functions.config import MAX_CHARS


schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Read the contents of a file relative to the working directory. The maximum content returned is 10,000 characters.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path of the file to read, relative to the working directory."
                }
            },
            "required": ["file_path"],
            "additionalProperties": False
        },
        "strict": True
    }
}


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        abs_working_directory = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_directory, file_path))
        valid_target_dir = os.path.commonpath([abs_working_directory, abs_file_path]) == abs_working_directory
    
        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(abs_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
    
        content = ""
        with open(abs_file_path) as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    
        return content
    
    except Exception as err:
        return f'Error: {err}'
