from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()
        return content
    except FileNotFoundError:
        raise FileNotFoundError(f"File at {path} not found")
    except PermissionError:
        raise PermissionError(f"File at {path} doesn't have read permission")
    except Exception as e:
        raise Exception(f"An error occured while reading {path}: {str(e)}")

def chat():
    """The main chat function"""
    messages_history = []
    while True:
        user_input = input("Enter something (type 'exit' to quit): ")
        if user_input.lower() == "exit":
            break
        messages_history.append({
            "role": "user",
            "content": user_input
        })
        print(f"You: {user_input}")
        completion = client.chat.completions.create(
            model = "gpt-5-mini",
            messages=messages_history,
        )
        print(f"LLM: {completion.choices[0].message.content}")
        messages_history.append({
            "role": "assisstant",
            "content": completion.choices[0].message.content
        })
    print()
    print("chat disconnects... see you later!")
chat()
