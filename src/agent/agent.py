import requests
import ollama

API_URL = "http://127.0.0.1:8000"
MODEL = "llama3.2"


def call_api(path: str, params: dict | None = None) -> dict:
    """Call my API and always return a dict, even if the API reports an error."""
    try:
        response = requests.get(f"{API_URL}{path}", params=params, timeout=30)
        return response.json()
    except requests.exceptions.JSONDecodeError:
        return {"error": f"The API returned an error (status {response.status_code})."}
    except requests.exceptions.RequestException:
        return {"error": "Could not reach the API. Is it running?"}


def get_forecast(household: str, date: str) -> dict:
    """Get the predicted and actual electricity use (kWh) for a household on a date.

    Args:
        household: Household ID, for example MAC000221
        date: Date in YYYY-MM-DD format, for example 2013-10-15
    """
    return call_api("/forecast", {"household": household, "date": date})


def get_anomalies(household: str) -> dict:
    """Get the days when a household used much more electricity than expected.

    Args:
        household: Household ID, for example MAC000221
    """
    return call_api("/anomalies", {"household": household})
    
def get_greenest_times() -> dict:
    """Get the three half-hour slots in the next 24 hours when Great Britain's electricity
    grid is forecast to be cleanest (lowest gCO2/kWh). Use this for questions about the
    best time to run appliances such as a washing machine or dishwasher.
    """
    return call_api("/carbon")

TOOLS = {"get_forecast": get_forecast, "get_anomalies": get_anomalies,
         "get_greenest_times": get_greenest_times}


SYSTEM_PROMPT = (
    "You are an energy-saving advisor for UK households. "
    "Always use the tools to get real numbers before answering, and never invent figures. "
    "This data covers electricity only, not gas, so do not give heating advice unless the home may use electric heating. "
    "Base your tip on the household's own data: mention the date, the kWh and how many times above expected it was, "
    "and whether it was a weekend, holiday or winter day. " 
    "If a tool returns an error or no data, say so clearly and stop. Never assume, guess or make up data. "
    "Explain simply, in kWh, and end with one practical, electricity-specific tip."
)


def ask(question: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    response = ollama.chat(model=MODEL, messages=messages, tools=list(TOOLS.values()))
    messages.append(response.message)

    for call in response.message.tool_calls or []:
        print(f"  [agent used tool: {call.function.name} {call.function.arguments}]")
        try:
            result = TOOLS[call.function.name](**call.function.arguments)
        except (KeyError, TypeError):
            result = {"error": "That tool or its inputs were not valid, so no data was retrieved."}
        messages.append({"role": "tool", "content": str(result), "tool_name": call.function.name})

    final = ollama.chat(model=MODEL, messages=messages)
    return final.message.content


if __name__ == "__main__":
    print("Energy advisor (type 'quit' to stop)")
    while True:
        question = input("\nYou: ")
        if question.lower() in ("quit", "exit"):
            break
        print("\nAdvisor:", ask(question))
