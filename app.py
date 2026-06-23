print("STARTING APP")
from dotenv import load_dotenv
from openai import OpenAI
import json
import requests
import os

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def get_weather(city: str):
    url = f"https://wttr.in/{city}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}."

    return "Something went wrong"

def convert_currency(input_str: str):
    try:
        amount, from_currency, to_currency = [x.strip() for x in input_str.split(",")]
        amount = float(amount)
    except Exception:
        return "Invalid input format. Use: amount,from_currency,to_currency"

    url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
    response = requests.get(url)

    if response.status_code != 200:
        return f"Could not fetch exchange rate for {from_currency}"

    data = response.json()
    rates = data.get("rates", {})

    if to_currency.upper() not in rates:
        return f"Currency {to_currency} not found"

    rate = rates[to_currency.upper()]
    converted = amount * rate

    return {
        "amount": amount,
        "from": from_currency.upper(),
        "to": to_currency.upper(),
        "rate": rate,
        "converted_amount": round(converted, 2)
    }

def run_command(cmd: str):
    result = os.system(cmd)
    return result

available_tools = {
    "get_weather": get_weather,
    "convert_currency": convert_currency,
    "run_command": run_command
}

SYSTEM_PROMPT = f"""
    You are an helpfull AI Assistant who is specialized in resolving user query.
    You work on start, plan, action, observe mode.

    For the given user query and available tools, plan the step by step execution, based on the planning,
    select the relevant tool from the available tool. and based on the tool selection you perform an action to call the tool.

    Wait for the observation and based on the observation from the tool call resolve the user query.

    Rules:
    - Follow the Output JSON Format.
    - Always perform one step at a time and wait for next input
    - Carefully analyse the user query
    - Don't do all steps one at a time, go one by one, step by step response
    - Never use run_command as a fallback for get_weather or convert_currency.
    - Use run_command only when the user explicitly asks to execute a system command.

    Output JSON Format:
    {{
        "step": "string",
        "content": "string",
        "function": "The name of function if the step is action",
        "input": "The input parameter for the function",
    }}

    Available Tools:
    - "get_weather": Takes a city name as input and returns the current weather for the city.
    - "convert_currency": Takes input as "amount,from_currency,to_currency" (e.g. "100,USD,INR") and returns the converted amount.
    - "run_command": Takes linux command as a string and executes the command and returns the output after executing it.

    Example:
    User Query: What is the weather of new york?
    Output: {{ "step": "plan", "content": "The user is interested in weather data of new york" }}
    Output: {{ "step": "plan", "content": "From the available tools I should call get_weather" }}
    Output: {{ "step": "action", "function": "get_weather", "input": "new york" }}
    Output: {{ "step": "observe", "output": "12 Degree Cel" }}
    Output: {{ "step": "output", "content": "The weather for new york seems to be 12 degrees." }}

    Example:
    User Query: Convert 100 USD to INR
    Output: {{ "step": "plan", "content": "The user wants to convert 100 USD to INR." }}
    Output: {{ "step": "plan", "content": "I should use convert_currency." }}
    Output: {{ "step": "action", "function": "convert_currency", "input": "100,USD,INR" }}
    Output: {{ "step": "observe", "output": {{ "amount": 100, "from": "USD", "to": "INR", "rate": 83.12, "converted_amount": 8312.0 }} }}
    Output: {{ "step": "output", "content": "100 USD is equal to 8312.0 INR." }}
"""

def run_agent(query, messages):
    messages.append({ "role": "user", "content": query })

    final_output = None
    steps_log = []

    while True:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            messages=messages
        )

        messages.append({ "role": "assistant", "content": response.choices[0].message.content })
        parsed_response = json.loads(response.choices[0].message.content)

        steps_log.append(parsed_response)

        if parsed_response.get("step") == "plan":
            continue

        if parsed_response.get("step") == "action":
            tool_name = parsed_response.get("function")
            tool_input = parsed_response.get("input")

            if tool_name in available_tools:
                output = available_tools[tool_name](tool_input)
                messages.append({
                    "role": "user",
                    "content": json.dumps({ "step": "observe", "output": output })
                })
                continue

        if parsed_response.get("step") == "output":
            final_output = parsed_response.get("content")
            break

    return final_output, steps_log, messages
print("ENDING APP")