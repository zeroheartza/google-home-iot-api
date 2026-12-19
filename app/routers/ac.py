from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.ac import ModeRequest, TemperatureRequest
from app.schemas.common import CommandResult
from app.services import ac
from app.services.assistant import GoogleAssistant, get_assistant

router = APIRouter(prefix="/ac", tags=["air conditioner"])
Assistant = Annotated[GoogleAssistant, Depends(get_assistant)]


@router.post("/{name}/on", response_model=CommandResult)
def turn_on(name: str, a: Assistant):
    return ac.turn_on(a, name)


@router.post("/{name}/off", response_model=CommandResult)
def turn_off(name: str, a: Assistant):
    return ac.turn_off(a, name)


@router.post("/{name}/temperature", response_model=CommandResult)
def set_temperature(name: str, body: TemperatureRequest, a: Assistant):
    return ac.set_temperature(a, name, body.degrees)


@router.post("/{name}/mode", response_model=CommandResult)
def set_mode(name: str, body: ModeRequest, a: Assistant):
    return ac.set_mode(a, name, body.mode.value)


@router.post("/{name}/up", response_model=CommandResult)
def temp_up(name: str, a: Assistant):
    return ac.temp_up(a, name)


@router.post("/{name}/down", response_model=CommandResult)
def temp_down(name: str, a: Assistant):
    return ac.temp_down(a, name)


@router.get("/{name}/status", response_model=CommandResult)
def status(name: str, a: Assistant):
    return ac.status(a, name)
