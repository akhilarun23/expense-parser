import json
from datetime import date
from openai import OpenAI

SYSTEM_PROMPT = f"""You are an expense enrichment expert. Add contextual metadata to validated expense data.

Today's date is {date.today().isoformat()}.

Given the original expense text and validated data, extract or infer:
- date: The date of the expense in ISO format (YYYY-MM-DD). Look for "yesterday", "last Friday", specific dates, etc. Default to today ({date.today().isoformat()}) if not mentioned.
- description: A concise one-line summary (max 80 chars), e.g. "Lunch at Chipotle" or "Uber ride to airport".
- confidence: Float 0.0–1.0 representing how confident you are in the extracted data.
  - 1.0: All fields clearly stated
  - 0.7–0.9: Most fields clear, some inferred
  - 0.4–0.6: Significant inference required
  - < 0.4: Very ambiguous

Always call the enrich_expense function. Never respond with plain text."""


def run(client: OpenAI, original_text: str, validated: dict) -> dict:
    user_message = f"""Original text: "{original_text}"

Validated expense:
- amount: {validated.get('amount')}
- category: {validated.get('category')}
- vendor: {validated.get('vendor')}

Enrich this expense with date, description, and confidence score."""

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
                    "name": "enrich_expense",
                    "description": "Add date, description, and confidence score to a validated expense.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "date": {
                                "type": "string",
                                "description": "Expense date in ISO format YYYY-MM-DD.",
                            },
                            "description": {
                                "type": "string",
                                "description": "Human-readable one-line description (max 80 chars).",
                            },
                            "confidence": {
                                "type": "number",
                                "description": "Confidence score between 0.0 and 1.0.",
                            },
                        },
                        "required": ["date", "description", "confidence"],
                    },
                },
            }
        ],
        tool_choice={"type": "function", "function": {"name": "enrich_expense"}},
    )

    message = response.choices[0].message
    if message.tool_calls:
        return json.loads(message.tool_calls[0].function.arguments)

    raise ValueError("Enricher agent did not return structured data")
