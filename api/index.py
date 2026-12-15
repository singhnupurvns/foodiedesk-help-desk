import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent   # projects/help_desk
sys.path.append(str(HERE))

try:  # local only: Vercel uses its own environment variables
    from dotenv import load_dotenv
    load_dotenv(HERE.parent.parent / ".env")    # langraph_code/.env
except ImportError:
    pass

from fastapi import FastAPI
from pydantic import BaseModel

from help_desk import graph

app = FastAPI()


class Ask(BaseModel):
    message: str


@app.post("/api/ask")
def ask(body: Ask):
    result = graph.invoke({"messages": [("user", body.message)]})
    return {"reply": result["messages"][-1].content}