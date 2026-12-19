from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.core.config import settings
from app.schemas.common import CommandRequest, CommandResult
from app.services.assistant import GoogleAssistant, get_assistant

router = APIRouter(tags=["general"])
Assistant = Annotated[GoogleAssistant, Depends(get_assistant)]


@router.get("/health")
def health():
    return {"ok": True}


@router.post("/command", response_model=CommandResult)
def command(body: CommandRequest, a: Assistant):
    """Send any English command to Google Assistant."""
    return a.run(body.text)


@router.get("/last-reply", response_class=FileResponse)
def last_reply():
    """Google's spoken reply to the most recent command (MP3)."""
    if not settings.reply_audio_file.exists():
        raise HTTPException(status_code=404, detail="No reply yet")
    return FileResponse(settings.reply_audio_file, media_type="audio/mpeg")
