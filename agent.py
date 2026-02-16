
import json
import math
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize client
client = OpenAI()

# ========= TOOLS IMPLEMENTATION =========

def calculator(expression: str):
    """Safely evaluate basic math expressions."""
    try:
        allowed_names = {
            k: getattr(math, k) for k in dir(math) if not k.startswith("__")
        }
        allowed_names["abs"] = abs
        return eval(expression, {"__builtins__": {}}, allowed_names)
    except Exception as e:
        return f"Error: {str(e)}"


def get_weather(location: str):
    """Mock weather API."""
    fake_weather_db = {
        "new york": "15°C, cloudy",
        "london": "10°C, rainy",
        "paris": "18°C, sunny",
    }
    return fake_weather_db.get(location.lower(), "Weather data not found.")


def web_search(query: str):
    """Mock web search."""
    fake_results = {
        "who is the president of usa":
            "The current president of the USA is Joe Biden.",
        "capital of france":
            "The capital of France is Paris.",
    }
    return fake_results.get(query.lower(), "No search results found.")
    

# ========= TOOL DEFINITIONS (JSON Schema) =========

tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]

# ========= AGENT LOOP =========

def run_agent(user_input):
    messages = [
        {"role": "system", "content": "You are a helpful AI assistant. Use tools when needed."},
        {"role": "user", "content": user_input}
    ]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        print(f"💭 Message: {message}")

        # If model wants to call a tool
        if message.tool_calls:
            tool_call = message.tool_calls[0]
            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            print(f"\n🔧 Calling Tool: {tool_name}")
            print(f"Arguments: {arguments}")

            # Execute correct tool
            if tool_name == "calculator":
                result = calculator(arguments["expression"])
            elif tool_name == "get_weather":
                result = get_weather(arguments["location"])
            elif tool_name == "web_search":
                result = web_search(arguments["query"])
            else:
                result = "Tool not found."

            print(f"📦 Tool Result: {result}")

            # Append tool response
            messages.append(message)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

        else:
            # Final Answer
            print("\n✅ Final Answer:")
            print(message.content)
            break


# ========= RUN =========

if __name__ == "__main__":
    while True:
        print("\n1. Prompt")
        print("2. Exit")
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            user_input = input("Ask something: ")
            run_agent(user_input)
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")