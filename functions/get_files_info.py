import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        abs_working_directory = os.path.abspath(working_directory)
        abs_directory_path = os.path.join(abs_working_directory,  directory)
        target_dir = os.path.normpath(abs_directory_path)
        valid_target_dir = os.path.commonpath([abs_working_directory, target_dir]) == abs_working_directory
    
        if not valid_target_dir:
            return f'Result for {directory} directory:\n' + f'  Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Result for {directory} directory:\n' + f'  Error: "{directory}" is not a directory'
    
        items = os.listdir(target_dir)
        records = []
    
        for item in items:
            item_path = os.path.join(target_dir, item)
            records.append(
                f"  - {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}"
            )
    
        return f'Result for {directory} directory:\n' + "\n".join(records)

    except Exception as err:
        return f'Error: {err}'
