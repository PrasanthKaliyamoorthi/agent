import os
import json
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions, call_function


load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")

if (api_key == None):
    raise RuntimeError("OPENROUTER_API_KEY is None")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)



def call_llm(messages):
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
    )
    return response

def output(res):
    print("Response:")
    print(res.choices[0].message.content)

def verbose_output(res, user_prompt):
    print(f"User prompt: {user_prompt}")
    print(f"Prompt tokens: {res.usage.prompt_tokens}")
    print(f"Response tokens: {res.usage.completion_tokens}")
    print("Response:")
    print(res.choices[0].message.content)


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages=[
            {
                "role": "system", 
                "content": system_prompt
            },
            {
                "role": "user",
                "content": args.user_prompt,
            },
        ]


    for _ in range(20):
        res = call_llm(messages)
        if (res.usage == None):
            raise RuntimeError("openrouter api call failed.")

        if (args.verbose):
            verbose_output(res, args.user_prompt)
        else:
            output(res)

        message = res.choices[0].message
        messages.append(message)

        if message.tool_calls == None:
            print(message.content)
            return

        for tool_call in message.tool_calls:
            result_message = call_function(tool_call, args.verbose)
            if result_message == None:
                raise Exception

            if args.verbose:
                print(f"-> {result_message['content']}")
    
            messages.append(result_message)

    if args.verbose:
        print(
            "Error: Maximum iterations (20) reached without producing a final response.\n"
            "Possible causes:\n"
            "- Excessive tool calls\n"
            "- Infinite tool-calling loop\n"
            "- Model repeatedly failing to complete the request"
        )
    else:
        print("Error: Maximum iterations reached without a final response.")

    exit(1)


if __name__ == "__main__":
    main()
