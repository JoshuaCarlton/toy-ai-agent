import argparse
import os
import sys

from dotenv import load_dotenv  # pyright: ignore[reportMissingImports]
from openai import OpenAI  # pyright: ignore[reportMissingImports]

from call_function import available_functions, call_function
from config import system_prompt


def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key == None:
        raise RuntimeError("no api key found")
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    for _ in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )
        if response.usage == None:
            raise RuntimeError("no usage found")
        if args.verbose == True:
            print("User prompt: " + messages[1]["content"])
            print("Prompt tokens: " + str(response.usage.prompt_tokens))
            print("Response tokens: " + str(response.usage.completion_tokens))
        message = response.choices[0].message
        messages.append(message)
        if message.tool_calls:
            for tool_call in message.tool_calls:
                result = call_function(tool_call, args.verbose)
                if not "content" in result:  # pyright: ignore[reportUndefinedVariable]
                    raise Exception("no content")  # noqa: TRY002
                if args.verbose == True:
                    messages.append(result)
        else:
            print("Final respons:")
            print(response.choices[0].message.content)
            return
    print("max iterations reached without agent sending message without tool call")
    sys.exit(1)


if __name__ == "__main__":
    main()
