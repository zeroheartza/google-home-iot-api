"""Light commands. `name` is the device name in the Google Home app."""
from app.schemas.common import CommandResult
from app.services.assistant import GoogleAssistant


def turn_on(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"turn on {name}")


def turn_off(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"turn off {name}")


def set_brightness(a: GoogleAssistant, name: str, percent: int) -> CommandResult:
    return a.run(f"set {name} brightness to {percent} percent")


def set_color(a: GoogleAssistant, name: str, color: str) -> CommandResult:
    return a.run(f"change {name} to {color}")


def status(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"is {name} on")


def all_off(a: GoogleAssistant) -> CommandResult:
    return a.run("turn off all lights")
