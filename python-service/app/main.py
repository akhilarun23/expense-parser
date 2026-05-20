import os
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agents import parser_agent, validator_agent, enricher_agent

load_dotenv()

app = FastAPI(title="Expense Parser Service")

_client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.environ["NVIDIA_API_KEY"],
)


class InputText(BaseModel):
    input_text: str


@app.post("/parse")
def parse(data: InputText):
    text = data.input_text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="input_text cannot be empty")

    try:
        parsed = parser_agent.run(_client, text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parser agent failed: {e}")

    try:
        validation = validator_agent.run(_client, text, parsed)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validator agent failed: {e}")

    if not validation.get("is_valid"):
        raise HTTPException(
            status_code=422,
            detail=f"Expense could not be validated: {validation.get('reason', 'unknown reason')}",
        )

    # Apply validator corrections
    final = {
        "amount": validation.get("corrected_amount") or parsed.get("amount"),
        "category": validation.get("corrected_category") or parsed.get("category"),
        "vendor": parsed.get("vendor"),
    }

    try:
        enrichment = enricher_agent.run(_client, text, final)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Enricher agent failed: {e}")

    return {
        "amount": final["amount"],
        "category": final["category"],
        "vendor": final["vendor"],
        "date": enrichment.get("date"),
        "description": enrichment.get("description"),
        "confidence": enrichment.get("confidence"),
    }
