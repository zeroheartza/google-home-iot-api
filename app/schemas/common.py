from pydantic import BaseModel, Field


class CommandResult(BaseModel):
    ok: bool = True
    action: str = Field(..., description="The English command sent to Google Assistant")
    reply: str | None = Field(
        None, description="Google's text reply; usually empty, hear GET /last-reply instead"
    )


class CommandRequest(BaseModel):
    text: str = Field(..., min_length=1, examples=["turn on bedroom light"])
