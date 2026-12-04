from openai.types.chat import ChatCompletionToolUnionParam
from pathlib import Path


def edit_file(path, old_str, new_str):
    """
        Edit a file by replacing all occurrences of old_str with new_str.
        If old_str is empty and the file doesn't exist, create a new file with new_str.
        Args:
            path (str): The relative path of the file to edit
            old_str (str): The string to replace
            new_str (str): The string to replace with
        Returns:
            str: "OK" if successful
    """
    try:
        with open(path) as f:
            # file is there
            if old_str == "":
                raise ValueError("old_str can't be empty")
            content = f.read()
            count = content.count(old_str)
            if count == 0:
                raise ValueError(f"0 occurences of old_str found at {path}")
            if count == 1:
                new_content = content.replace(old_str, new_str)
                with open(path, "w") as file:
                    file.write(new_content)
                return f"Replaced 1 occurence of old_str in {path}"
            raise ValueError(f"old_str appears {count} times in {path}. Include more surrounding text so that it can match exactly once.") # noqa
    except FileNotFoundError:
        # file is not there
        if old_str == "":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w") as f:
                f.write(new_str)
            return f"File created successfully with given new_str at {path}"
        raise FileNotFoundError(f"File at {path} not found.")

edit_file_schema : ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "edit_file",
        "description": "Replaces old_str with new_str in the file at the given path, provided the file exists, old_str is non-empty, and occurs exactly once. If old_str is empty and the file does not exist, creates the file with new_str as its content. Raises ValueError in all other cases and FileNotFoundError only when old_str is empty and the file does not exist.", #noqa
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The relative path of the file to edit",
                },
                "old_str": {
                    "type": "string",
                    "description": "The string that needs to be replaced"
                },
                "new_str": {
                    "type": "string",
                    "description": "The string that will replace the old_str"
                }
            },
            "required": ["path", "old_str", "new_str"]
        }
    }
}
