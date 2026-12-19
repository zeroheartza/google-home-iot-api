from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.common import CommandResult
from app.schemas.lights import BrightnessRequest, ColorRequest
from app.services import lights
from app.services.assistant import GoogleAssistant, get_assistant

router = APIRouter(prefix="/lights", tags=["lights"])
Assistant = Annotated[GoogleAssistant, Depends(get_assistant)]


# Declared before /{name}/... so "all-off" is not taken as a device name.
@router.post("/all-off", response_model=CommandResult)
def all_off(a: Assistant):
    return lights.all_off(a)


@router.post("/{name}/on", response_model=CommandResult)
def turn_on(name: str, a: Assistant):
    return lights.turn_on(a, name)


@router.post("/{name}/off", response_model=CommandResult)
def turn_off(name: str, a: Assistant):
    return lights.turn_off(a, name)


@router.post("/{name}/brightness", response_model=CommandResult)
def set_brightness(name: str, body: BrightnessRequest, a: Assistant):
    """Only for dimmable bulbs."""
    return lights.set_brightness(a, name, body.percent)


@router.post("/{name}/color", response_model=CommandResult)
def set_color(name: str, body: ColorRequest, a: Assistant):
    """Only for color bulbs."""
    return lights.set_color(a, name, body.color)


@router.get("/{name}/status", response_model=CommandResult)
def status(name: str, a: Assistant):
    return lights.status(a, name)
