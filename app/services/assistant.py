"""
Google Assistant client: sends text commands as if typed to Google Assistant,
so every device linked to Google Home can be controlled.
"""
import threading
from functools import lru_cache
from pathlib import Path

from gassist_text import TextAssistant
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from app.core.config import settings
from app.schemas.common import CommandResult

SCOPES = ["https://www.googleapis.com/auth/assistant-sdk-prototype"]


class AssistantNotAuthorized(Exception):
    """No usable Google login; run `python -m app.cli login`."""


class AssistantError(Exception):
    """Google Assistant could not be reached or rejected the request."""


def login(client_secret_file: Path, token_file: Path) -> None:
    """Open a browser to sign in with Google and save the token."""
    if not client_secret_file.exists():
        raise AssistantNotAuthorized(f"client_secret.json not found at {client_secret_file}")
    flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_file), SCOPES)
    creds = flow.run_local_server(port=0)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(creds.to_json(), encoding="utf-8")


class GoogleAssistant:
    def __init__(self, token_file: Path, reply_audio_file: Path, language: str):
        self.token_file = token_file
        self.reply_audio_file = reply_audio_file
        self.language = language
        # The SDK call and the token file are not safe to use from several threads at once.
        self._lock = threading.Lock()

    def _credentials(self) -> Credentials:
        if not self.token_file.exists():
            raise AssistantNotAuthorized("Not logged in. Run: python -m app.cli login")
        creds = Credentials.from_authorized_user_file(str(self.token_file), SCOPES)
        if not creds.valid:
            if not creds.refresh_token:
                raise AssistantNotAuthorized("Login expired. Run: python -m app.cli login")
            creds.refresh(Request())
            self.token_file.write_text(creds.to_json(), encoding="utf-8")
        return creds

    def run(self, command: str) -> CommandResult:
        """Send an English command and return Google's reply.

        Google rarely replies with text, so its spoken reply is saved to reply_audio_file.
        """
        with self._lock:
            creds = self._credentials()
            try:
                with TextAssistant(creds, language_code=self.language, audio_out=True) as a:
                    text, _html, audio = a.assist(command)
            except Exception as e:
                raise AssistantError(str(e)) from e
            if audio:
                self.reply_audio_file.parent.mkdir(parents=True, exist_ok=True)
                self.reply_audio_file.write_bytes(audio)
        return CommandResult(action=command, reply=text or None)


@lru_cache
def get_assistant() -> GoogleAssistant:
    """FastAPI dependency; override in tests with app.dependency_overrides."""
    return GoogleAssistant(settings.token_file, settings.reply_audio_file, settings.language)
