import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .agent import run_agent
from .api_schemas import AgentRequest, AgentResponse

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Workflow Automation API",
    description="An API for an LLM-powered tool-calling agent.",
    version="0.1.0",
)

frontend_url = os.getenv("FRONTEND_URL")

allowed_origins = ["http://localhost:5173"]

if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "service": "AI Workflow Automation API",
    }


@app.post("/agent", response_model=AgentResponse)
def execute_agent(request: AgentRequest) -> AgentResponse:
    try:
        result = run_agent(request.message)
        return AgentResponse(response=result)
    except Exception as error:
        logger.exception("Agent request failed")
        raise HTTPException(
            status_code=500,
            detail="The agent encountered an internal error.",
        ) from error
