import os
import subprocess


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Execute a Python (.py) file relative to the working directory. Optionally pass command-line arguments. Execution has a 30-second timeout. Returns stdout and stderr.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path of the Python file to execute, relative to the working directory."
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Optional list of command-line arguments to pass to the Python script."
                }
            },
            "required": ["file_path", "args"],
            "additionalProperties": False
        },
        "strict": True
    }
}

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        abs_working_directory = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_directory, file_path))
        valid_target_dir = os.path.commonpath([abs_working_directory, abs_file_path]) == abs_working_directory
    
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
    
        if not abs_file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
    
        command = ["python", abs_file_path]
        if args != None:
            command.extend(args)
    
        res = subprocess.run(command, cwd=abs_working_directory, capture_output=True, text=True, timeout=30)
    
        if res.returncode != 0:
            return f"Process exited with code {res.returncode}"
    
        if res.stdout == "" and res.stderr == "":
            return "No output produced"
        retstr = ""
        if res.stdout != "":
            retstr += f"STDOUT:\n {res.stdout}"
        if res.stderr != "":
            retstr += f"STDERR:\n {res.stderr}"
    
        return retstr

    except Exception as err:
        return f"Error: executing Python file: {err}"
