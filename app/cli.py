"""
Command line tool.

    python -m app.cli login                               # sign in with Google (first time)
    python -m app.cli send turn on bedroom light          # any English command
    python -m app.cli lights on "bedroom light"
    python -m app.cli lights brightness "bedroom light" 50
    python -m app.cli lights all-off
    python -m app.cli ac temp "bedroom ac" 25
    python -m app.cli ac mode "bedroom ac" cool

lights actions: on, off, brightness <1-100>, color <color>, status, all-off
ac actions:     on, off, temp <16-30>, mode <cool|heat|dry|fan|auto>, up, down, status
"""
import sys

from app.core.config import settings
from app.services import ac, assistant, lights

LIGHT_ACTIONS = {
    "on": lambda a, n, *x: lights.turn_on(a, n),
    "off": lambda a, n, *x: lights.turn_off(a, n),
    "brightness": lambda a, n, p: lights.set_brightness(a, n, int(p)),
    "color": lambda a, n, c: lights.set_color(a, n, c),
    "status": lambda a, n, *x: lights.status(a, n),
}

AC_ACTIONS = {
    "on": lambda a, n, *x: ac.turn_on(a, n),
    "off": lambda a, n, *x: ac.turn_off(a, n),
    "temp": lambda a, n, d: ac.set_temperature(a, n, int(d)),
    "mode": lambda a, n, m: ac.set_mode(a, n, m),
    "up": lambda a, n, *x: ac.temp_up(a, n),
    "down": lambda a, n, *x: ac.temp_down(a, n),
    "status": lambda a, n, *x: ac.status(a, n),
}


def main(argv: list[str]) -> int:
    # Windows consoles default to cp1252, which cannot print Thai
    sys.stdout.reconfigure(encoding="utf-8")

    if not argv:
        print(__doc__)
        return 1
    group, rest = argv[0], argv[1:]

    if group == "login":
        assistant.login(settings.client_secret_file, settings.token_file)
        print(f"Logged in. Token saved to {settings.token_file}")
        return 0

    a = assistant.get_assistant()
    try:
        if group == "send" and rest:
            result = a.run(" ".join(rest))
        elif group == "lights" and rest == ["all-off"]:
            result = lights.all_off(a)
        elif group == "lights" and len(rest) >= 2 and rest[0] in LIGHT_ACTIONS:
            result = LIGHT_ACTIONS[rest[0]](a, *rest[1:])
        elif group == "ac" and len(rest) >= 2 and rest[0] in AC_ACTIONS:
            result = AC_ACTIONS[rest[0]](a, *rest[1:])
        else:
            print(__doc__)
            return 1
    except TypeError:
        print(__doc__)
        return 1
    except (assistant.AssistantNotAuthorized, assistant.AssistantError) as e:
        print("Error:", e)
        return 1

    print(">>", result.action)
    print("<<", result.reply or "(no text reply)")
    print(f"Spoken reply: {settings.reply_audio_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
