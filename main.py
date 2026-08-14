"""
Mini Support Assistant — backend (GIVEN, no TODOs in this file).

Talks to the `store` service over the Compose network by SERVICE NAME
(not localhost, not an IP) — that's the mechanic Challenge 1 walks
through live. Auth logic lives in auth.py (2 TODOs), guardrail logic
lives in guardrail.py (1 TODO) — both imported here, unchanged.
"""
import os
import httpx
from fastapi import FastAPI, Depends, Header, HTTPException, status
from pydantic import BaseModel

from auth import create_access_token, get_current_user, DEMO_USER
from guardrail import is_prompt_injection

STORE_URL = os.environ.get("STORE_URL", "http://store:9000")
API_KEY = os.environ.get("API_KEY", "classroom-demo-key")

app = FastAPI(title="backend")


class LoginRequest(BaseModel):
    username: str
    password: str


class ChatRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "backend"}


@app.post("/login")
def login(req: LoginRequest):
    if req.username != DEMO_USER["username"] or req.password != DEMO_USER["password"]:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Bad credentials")
    token = create_access_token(req.username)
    return {"access_token": token, "token_type": "bearer"}


def check_api_key(x_api_key: str = Header(default="")):
    # M5's existing layer — stays active alongside JWT, not replaced by it.
    if x_api_key != API_KEY:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Missing/invalid API key")
    return True


@app.post("/chat")
def chat(
    req: ChatRequest,
    _api_key_ok: bool = Depends(check_api_key),
    username: str = Depends(get_current_user),
):
    if is_prompt_injection(req.message):
        return {"served_by": "guardrail", "blocked": True, "reply": "This request was blocked by a safety filter."}

    try:
        resp = httpx.post(f"{STORE_URL}/search", json={"query": req.message}, timeout=5.0)
        resp.raise_for_status()
        results = resp.json()["results"]
    except Exception as exc:
        return {"served_by": "error", "blocked": False, "reply": f"store lookup failed: {exc}"}

    reply = " ".join(r["text"] for r in results)
    return {"served_by": "backend", "blocked": False, "user": username, "reply": reply}
