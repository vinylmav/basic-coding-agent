from openai.types.chat import ChatCompletionToolUnionParam
from pathlib import Path
import os
import json

def list_files(path="."):
    """
        Lists all files and directories in the specified path, if provided.
        Args:
            path (str): The relative path of a directory from the working directory.
                        Default value = Current directory
        Returns:
            str: A JSON string containing a list of files and directories.
    """
    result = []
    base_path = Path(path)
    if not base_path.exists():
        return json.dumps({"error": f"Path '{path}' does not exist"})
    for root, dirs, files in os.walk(path):
        # root_path = Path(root)
        # relative_path = root_path.relative_to(base_path)
        dirs[:] = [d for d in dirs if d not in {".venv", ".git", "__pycache__", "node_modules"}] #noqa
        root_path = Path(root)
        relative_root_path = root_path.relative_to(base_path)
        for dir in dirs:
            result.append(f"{relative_root_path / dir}/")
        for file in files:
            result.append(f"{relative_root_path / file}")
    return json.dumps(result)


list_files_schema: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "list_files",
        "description": "List all the files and folders in the given path",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The relative path of a directory in the working directory. Defaults to current directory." #noqa
                }
            }
        }
    }
}

