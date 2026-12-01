import json
from typing import cast

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolUnionParam

from edit_file import edit_file, edit_file_schema
from list_file_tool import list_files, list_files_schema
from read_file_tool import read_file, read_file_schema

load_dotenv()
client = OpenAI()

tools: list[ChatCompletionToolUnionParam] = [read_file_schema, list_files_schema, edit_file_schema]
available_functions = {
    "read_file": read_file,
    "list_files": list_files,
    "edit_file": edit_file,
}


def run_tool(tool_call) -> str:
    """Run one tool call and always return a string, even on failure."""
    name = tool_call.function.name
    fn = available_functions.get(name)
    if fn is None:
        return f"Error: unknown tool '{name}'"
    try:
        args = json.loads(tool_call.function.arguments)
        return fn(**args)
    except Exception as e:
        return f"Error running {name}: {e}"


def chat():
    """The main chat function"""
    messages: list[ChatCompletionMessageParam] = []

    while True:
        user_input = input("You: ")
        if user_input.lower() in {"exit", "quit", "q"}:
            break

        messages.append({"role": "user", "content": user_input})

        # Keep calling the model until it stops asking for tools
        while True:
            completion = client.chat.completions.create(
                model="gpt-5-mini",
                messages=messages,
                tools=tools,
            )
            message = completion.choices[0].message

            if not message.tool_calls:
                messages.append({"role": "assistant", "content": message.content})
                print(f"LLM: {message.content}")
                break

            messages.append(cast(ChatCompletionMessageParam, message.model_dump(exclude_none=True)))

            for tool_call in message.tool_calls:
                if tool_call.type != "function":
                    continue
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": run_tool(tool_call),
                })

    print("\nchat disconnects... see you later!")


chat()
