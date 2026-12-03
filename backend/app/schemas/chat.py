from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

class ChatResponse(BaseModel):
    answer: str
    decision: str
    confidence: float
    citations: list[str] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    handoff_reason: str | None = None
