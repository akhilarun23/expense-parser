import json
from openai import OpenAI

VALID_CATEGORIES = ["Travel", "Food", "Office", "Misc"]

SYSTEM_PROMPT = """You are an expense validation expert. Validate and correct parsed expense data.

Rules:
- is_valid must be false if: amount is missing or <= 0, OR the expense text is completely unintelligible
- corrected_category: if the category seems wrong for the original text, correct it to the best fit from Travel/Food/Office/Misc. Otherwise omit.
- corrected_amount: if the amount is clearly wrong but can be inferred from the text, correct it. Otherwise omit.
- reason: brief explanation of your decision.

Always call the validate_expense function. Never respond with plain text."""


def run(client: OpenAI, original_text: str, parsed: dict) -> dict:
    user_message = f"""Original text: "{original_text}"

Parsed data:
- amount: {parsed.get('amount')}
- category: {parsed.get('category')}
- vendor: {parsed.get('vendor')}

Validate and correct this expense data."""

    response = client.chat.completions.create(
        model="meta/llama-3.3-70b-instruct",
        max_tokens=512,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "validate_expense",
                    "description": "Validate and optionally correct parsed expense data.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "is_valid": {
                                "type": "boolean",
                                "description": "Whether the expense data is valid and usable.",
                            },
                            "corrected_category": {
                                "type": "string",
                                "enum": VALID_CATEGORIES,
                                "description": "Corrected category if the original was wrong.",
                            },
                            "corrected_amount": {
                                "type": "number",
                                "description": "Corrected amount if the original was wrong.",
                            },
                            "reason": {
                                "type": "string",
                                "description": "Brief explanation of the validation result.",
                            },
                        },
                        "required": ["is_valid", "reason"],
                    },
                },
            }
        ],
        tool_choice={"type": "function", "function": {"name": "validate_expense"}},
    )

    message = response.choices[0].message
    if message.tool_calls:
        return json.loads(message.tool_calls[0].function.arguments)

    raise ValueError("Validator agent did not return structured data")
