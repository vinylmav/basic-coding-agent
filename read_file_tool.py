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
tools : list[ChatCompletionToolUnionParam]= [read_file_schema]
messages : list[ChatCompletionMessageParam] = [
    {
        "role": "system",
        "content": "You are my assisstant who is helpful and straightforward. You can access external functions. The output from these function calls will be appended to your context. Provide responses using these results." #noqa
    },
    {
        "role": "user",
        "content": "extract me the quotes from the file whose path is './top_quotes.txt'" #noqa
    }
]

client = OpenAI()
response = client.chat.completions.create(
    model = "gpt-5-mini",
    messages=messages,
    tool_choice="auto",
    tools=tools
)
tool_calls = response.choices[0].message.tool_calls
if tool_calls:
    messages.append(cast(ChatCompletionMessageParam, {
        "role": "assistant",
        "tool_calls": [tc.model_dump(exclude_none=True) for tc in tool_calls]
    }))
    for tool_call in tool_calls:
        if tool_call.type == "function":
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            if function_name == "read_file":
                function_response = read_file(path=function_args.get("path"))
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "content": function_response
                })

function_enriched_response = client.chat.completions.create(
    model="gpt-5-mini",
    messages=messages,
)

print(
    json.dumps(
        function_enriched_response.choices[0].message.model_dump(),
        indent = 4
    )
)
