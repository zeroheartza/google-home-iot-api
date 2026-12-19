"""Air conditioner commands. `name` is the device name in the Google Home app."""
from app.schemas.common import CommandResult
from app.services.assistant import GoogleAssistant


def turn_on(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"turn on {name}")


def turn_off(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"turn off {name}")


def set_temperature(a: GoogleAssistant, name: str, degrees: int) -> CommandResult:
    return a.run(f"set {name} to {degrees} degrees")


def set_mode(a: GoogleAssistant, name: str, mode: str) -> CommandResult:
    return a.run(f"set {name} to {mode} mode")


def temp_up(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"increase {name} temperature by 1 degree")


def temp_down(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"decrease {name} temperature by 1 degree")


def status(a: GoogleAssistant, name: str) -> CommandResult:
    return a.run(f"what is {name} set to")
