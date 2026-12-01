from openai.types.chat import ChatCompletionToolUnionParam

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
    if not path or old_str == new_str:
        raise ValueError("Invalid input parameter(s)")
    try:
        with open(path) as file:
            old_content = file.read()
    except FileNotFoundError:
        if old_str == "":
            # create a new file
            with open(path, "w") as file:
                file.write(new_str)
            return "OK"
        else:
            raise FileNotFoundError(f"File not found {path}")
    new_content = old_content.replace(old_str, new_str)
    if old_content == new_content and old_str != "":
        raise ValueError("old_str not found in file")
    with open(path, "w") as file:
        file.write(new_content)
    return "OK"

edit_file_schema : ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "edit_file",
        "description": "Edit the file by replacing given old_str with given new_str",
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
