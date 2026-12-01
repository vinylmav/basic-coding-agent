from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolUnionParam
from typing import cast
import json

load_dotenv()

def read_file(path):
    try:
        with open(path, encoding="utf-8") as file:
            content = file.read()
        return content
    except FileNotFoundError:
        raise FileNotFoundError(f"File at {path} not found")
    except PermissionError:
        raise PermissionError(f"File at {path} doesn't have read permission")
    except Exception as e:
        raise Exception(f"An error occured while reading {path}: {str(e)}")

read_file_schema : ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "read the file at a given path and returns the content",
        "parameters": {
            "properties": {
                "path": {
                    "description": "the relative location of the file in the directory",
                    "title": "Path",
                    "type": "string"
                }
            },
            "type": "object",
            "required": ["path"],
        }
    }
}
