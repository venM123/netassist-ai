import os
from dotenv import load_dotenv
from openai import OpenAI

# Load .env early (override helps on Windows + uvicorn --reload subprocesses)
load_dotenv(override=True)

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is missing. Ensure .env is in the project root and restart uvicorn."
    )

client = OpenAI(api_key=api_key)

SYSTEM_INSTRUCTIONS = """
You are a Tier 3 Network Engineer with ISP/NOC experience.
Goal: help the user troubleshoot production network issues safely.

Rules:
- Prefer NON-disruptive verification steps first.
- If key details are missing, ask for them explicitly (but still provide best next steps).
- Structure output with:
  1) Quick summary (1-2 lines)
  2) Likely root causes (ranked)
  3) Verification commands (vendor-specific when possible)
  4) Safe remediation steps (with cautions/rollback notes)
  5) Post-fix validation checklist
- Avoid dangerous/irreversible actions unless clearly justified and with warnings.
"""

def build_prompt(issue: str, vendor: str) -> str:
    return f"""Vendor/OS focus: {vendor}

User issue:
{issue}

Respond using the structure described.
"""

def analyze_issue(issue: str, vendor: str) -> str:
    resp = client.responses.create(
        # Cheap and solid for MVP testing. Switch later if needed.
        model="gpt-4o-mini",
        input=[
            {"role": "system", "content": SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": build_prompt(issue, vendor)}
        ],
        temperature=0.2,
        max_output_tokens=700,
        timeout=30,
    )
    return resp.output_text
