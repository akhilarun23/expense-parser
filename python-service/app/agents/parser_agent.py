import json
from openai import OpenAI

VALID_CATEGORIES = ["Travel", "Food", "Office", "Misc"]

SYSTEM_PROMPT = """You are an expense extraction expert. Extract structured expense data from free-text descriptions.

Extract:
- amount: The monetary value as a number (no currency symbols). Null if not found.
- category: Must be exactly one of: Travel, Food, Office, Misc.
  - Travel: transportation, flights, hotels, Uber, Lyft, taxis, parking
  - Food: restaurants, meals, coffee, groceries, lunch, dinner, breakfast
  - Office: supplies, software, equipment, subscriptions
  - Misc: anything else
- vendor: The business or person where money was spent. Null if not mentioned.

Always call the extract_expense function. Never respond with plain text."""


def run(client: OpenAI, input_text: str) -> dict:
    response = client.chat.completions.create(
        model="meta/llama-3.3-70b-instruct",
        max_tokens=512,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": input_text},
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "extract_expense",
                    "description": "Extract structured expense fields from the input text.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "amount": {
                                "type": "number",
                                "description": "The expense amount as a number (e.g. 45.50). Omit if not found.",
                            },
                            "category": {
                                "type": "string",
                                "enum": VALID_CATEGORIES,
                                "description": "The expense category.",
                            },
                            "vendor": {
                                "type": "string",
                                "description": "The vendor or merchant name. Omit if not mentioned.",
                            },
                        },
                        "required": ["category"],
                    },
                },
            }
        ],
        tool_choice={"type": "function", "function": {"name": "extract_expense"}},
    )

    message = response.choices[0].message
    if message.tool_calls:
        return json.loads(message.tool_calls[0].function.arguments)

    raise ValueError("Parser agent did not return structured data")
