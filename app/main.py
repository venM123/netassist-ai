import traceback

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from openai import RateLimitError, AuthenticationError, BadRequestError, APIConnectionError

from app.db import init_db, insert_query
from app.ai_engine import analyze_issue

app = FastAPI(title="NetAssist AI (MVP)")

# Allow browser calls (fine for local MVP)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def _startup():
    init_db()

class AnalyzeRequest(BaseModel):
    vendor: str = Field(default="Generic")
    issue: str = Field(min_length=10, max_length=20000)

class AnalyzeResponse(BaseModel):
    result: str

@app.post("/api/analyze", response_model=AnalyzeResponse)
def api_analyze(req: AnalyzeRequest):
    try:
        result = analyze_issue(req.issue, req.vendor)
        insert_query(req.issue, req.vendor, result)
        return {"result": result}

    except RateLimitError:
        # This includes insufficient_quota (billing/credits not enabled)
        raise HTTPException(
            status_code=429,
            detail="OpenAI API quota/billing is not available for this API key. "
                   "Check OpenAI Platform billing/credits or use a key with available quota."
        )

    except AuthenticationError:
        raise HTTPException(
            status_code=401,
            detail="OpenAI authentication failed. Check OPENAI_API_KEY is correct and loaded."
        )

    except BadRequestError as e:
        raise HTTPException(
            status_code=400,
            detail=f"OpenAI request was rejected: {str(e)}"
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to OpenAI (network/SSL/proxy issue). Try again or check your connection."
        )

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

# Mount static site AFTER API routes to avoid POST being caught by StaticFiles
app.mount("/", StaticFiles(directory="web", html=True), name="web")
