"""
Persistent HTTP API for the Email Triage OpenEnv environment.
"""

from __future__ import annotations

import asyncio
from typing import Any, Optional

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

from env.environment import EmailEnv
from env.models import Action, Observation, StateSnapshot
from env.task_config import TASK_SPECS


class ResetRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    seed: Optional[int] = Field(default=None, ge=0)
    episode_id: Optional[str] = None
    difficulty: str = Field(default="easy")


class ResetResponse(BaseModel):
    observation: Observation
    reward: float | None = None
    done: bool = False


class StepRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    action: Action
    timeout_s: Optional[float] = Field(default=None, gt=0)
    request_id: Optional[str] = None


class StepResponse(BaseModel):
    observation: Observation
    reward: float | None = None
    done: bool = False


class MetadataResponse(BaseModel):
    name: str
    description: str
    version: str
    tasks: list[dict[str, Any]]


class SchemaResponse(BaseModel):
    action: dict[str, Any]
    observation: dict[str, Any]
    state: dict[str, Any]


class HealthResponse(BaseModel):
    status: str


app = FastAPI(
    title="Email Triage OpenEnv",
    version="1.0.0",
    description="Persistent OpenEnv-compatible HTTP server for email triage.",
)

_ENV_LOCK = asyncio.Lock()
_CURRENT_ENV: Optional[EmailEnv] = None
_CURRENT_EPISODE_ID: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
      <head><title>Email Triage OpenEnv</title></head>
      <body>
        <h1>Email Triage OpenEnv</h1>
        <p>OpenEnv HTTP server is running.</p>
        <ul>
          <li><a href="/health">/health</a></li>
          <li><a href="/metadata">/metadata</a></li>
          <li><a href="/schema">/schema</a></li>
          <li><a href="/docs">/docs</a></li>
        </ul>
      </body>
    </html>
    """


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy")


@app.get("/metadata", response_model=MetadataResponse)
async def metadata():
    return MetadataResponse(
        name="email-triage-env",
        description="Real-world email classification and prioritization environment for AI agents",
        version="1.0.0",
        tasks=[
            {
                "id": task_name,
                "objective": spec["objective"],
                "success_threshold": spec["success_threshold"],
            }
            for task_name, spec in TASK_SPECS.items()
        ],
    )


@app.get("/schema", response_model=SchemaResponse)
async def schema():
    return SchemaResponse(
        action=Action.model_json_schema(),
        observation=Observation.model_json_schema(),
        state=StateSnapshot.model_json_schema(),
    )


@app.post("/reset", response_model=ResetResponse)
async def reset(request: ResetRequest = Body(default_factory=ResetRequest)):
    global _CURRENT_ENV, _CURRENT_EPISODE_ID

    difficulty = request.difficulty or "easy"
    if difficulty not in TASK_SPECS:
        raise HTTPException(status_code=422, detail=f"Unsupported difficulty: {difficulty}")

    async with _ENV_LOCK:
        _CURRENT_ENV = EmailEnv(difficulty)
        _CURRENT_EPISODE_ID = request.episode_id
        observation = _CURRENT_ENV.reset()
        if request.seed is not None:
            observation.metadata["seed"] = request.seed
        if request.episode_id:
            observation.metadata["episode_id"] = request.episode_id

    return ResetResponse(observation=observation, reward=None, done=False)


@app.post("/step", response_model=StepResponse)
async def step(request: StepRequest):
    global _CURRENT_ENV

    async with _ENV_LOCK:
        if _CURRENT_ENV is None:
            raise HTTPException(status_code=400, detail="Environment not initialized. Call /reset first.")

        try:
            observation, reward, done, info = _CURRENT_ENV.step(request.action)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        observation.metadata["info"] = info
        if _CURRENT_EPISODE_ID:
            observation.metadata["episode_id"] = _CURRENT_EPISODE_ID

    return StepResponse(observation=observation, reward=reward.score, done=done)


@app.get("/state", response_model=StateSnapshot)
async def state():
    async with _ENV_LOCK:
        if _CURRENT_ENV is None:
            raise HTTPException(status_code=400, detail="Environment not initialized. Call /reset first.")
        return StateSnapshot.model_validate(_CURRENT_ENV.state())


@app.post("/mcp")
async def mcp():
    return {"jsonrpc": "2.0", "error": {"code": -32601, "message": "MCP not implemented"}, "id": None}


def main(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn

    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.port == 8000:
        main()
    else:
        main(port=args.port)
