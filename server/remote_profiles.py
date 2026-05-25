"""
Remote profile registry.

Each profile describes one physical remote/code set plus the phone UI layout
used to trigger its buttons.  The Pico client does not need to know about
profiles; it only receives the resolved protocol/address/command payload.
"""

from copy import deepcopy

from hisense_codes import HISENSE_COMMANDS, all_buttons as hisense_buttons, get_command as hisense_command


DEFAULT_REMOTE_ID = "hisense-a6n"


def _button(name: str, label: str, class_name: str) -> dict:
    return {"name": name, "label": label, "class": class_name}


HISENSE_LAYOUT: list[dict] = [
    {
        "type": "row",
        "class": "spread",
        "buttons": [
            _button("power", "Power", "btn red"),
            _button("source", "Source", "btn dark wide"),
            _button("mute", "Mute", "btn dark"),
        ],
    },
    {"type": "divider"},
    {
        "type": "stream-row",
        "buttons": [
            _button("netflix", "NETFLIX", "stream-btn netflix"),
            _button("prime", "prime", "stream-btn amazon"),
            _button("youtube", "YouTube", "stream-btn youtube"),
        ],
    },
    {
        "type": "stream-row",
        "buttons": [
            _button("disney", "Disney+", "stream-btn disney"),
            _button("nowtv", "NOW", "stream-btn nowtv"),
            _button("freely", "Freely", "stream-btn freely"),
        ],
    },
    {
        "type": "stream-row",
        "buttons": [
            _button("vidaa", "VIDAA", "stream-btn vidaa"),
            _button("apps", "Apps", "stream-btn apps"),
            _button("heart", "Fav", "stream-btn heart"),
        ],
    },
    {
        "type": "stream-row",
        "class": "two",
        "buttons": [
            _button("kid", "KID", "stream-btn kid"),
            _button("rakuten", "Rakuten", "stream-btn rakuten"),
        ],
    },
    {"type": "divider"},
    {
        "type": "control-grid",
        "columns": [
            [
                _button("vol_up", "VOL+", "btn blue"),
                _button("vol_down", "VOL-", "btn blue"),
            ],
            [
                _button("ch_up", "CH+", "btn dark"),
                _button("ch_down", "CH-", "btn dark"),
            ],
        ],
    },
    {"type": "divider"},
    {
        "type": "dpad",
        "buttons": {
            "up": _button("up", "Up", "btn"),
            "left": _button("left", "Left", "btn"),
            "ok": _button("ok", "OK", "btn green"),
            "right": _button("right", "Right", "btn"),
            "down": _button("down", "Down", "btn"),
        },
    },
    {
        "type": "row",
        "buttons": [
            _button("back", "Back", "btn small dark"),
            _button("home", "Home", "btn small dark"),
            _button("menu", "Menu", "btn small dark"),
            _button("exit", "Exit", "btn small dark"),
        ],
    },
    {
        "type": "row",
        "buttons": [
            _button("info", "Info", "btn small dark"),
            _button("guide", "Guide", "btn small dark"),
            _button("chlist", "List", "btn small dark"),
        ],
    },
    {
        "type": "row",
        "buttons": [
            _button("play", "Play", "btn small dark"),
            _button("pause", "Pause", "btn small dark"),
            _button("subtitle", "Sub", "btn small dark"),
            _button("voice", "Voice", "btn small dark"),
        ],
    },
    {
        "type": "row",
        "buttons": [
            _button("red", "R", "btn small colour-btn red"),
            _button("green", "G", "btn small colour-btn green"),
            _button("yellow", "Y", "btn small colour-btn yellow"),
            _button("blue", "B", "btn small colour-btn blue"),
        ],
    },
    {"type": "divider"},
    {
        "type": "number-grid",
        "buttons": [
            _button("1", "1", "btn small"),
            _button("2", "2", "btn small"),
            _button("3", "3", "btn small"),
            _button("4", "4", "btn small"),
            _button("5", "5", "btn small"),
            _button("6", "6", "btn small"),
            _button("7", "7", "btn small"),
            _button("8", "8", "btn small"),
            _button("9", "9", "btn small"),
            None,
            _button("0", "0", "btn small"),
            None,
        ],
    },
]


REMOTE_PROFILES: dict[str, dict] = {
    DEFAULT_REMOTE_ID: {
        "id": DEFAULT_REMOTE_ID,
        "name": "Hisense TV",
        "description": "Hisense 85A6NTUK / UK A6N NECx code set captured from the original remote.",
        "protocols": ["nec"],
        "commands": {
            name: hisense_command(name)
            for name in HISENSE_COMMANDS
        },
        "layout": HISENSE_LAYOUT,
    },
}


def default_remote_id() -> str:
    return DEFAULT_REMOTE_ID


def get_remote_profile(remote_id: str) -> dict | None:
    profile = REMOTE_PROFILES.get(remote_id)
    if profile is None:
        return None
    out = deepcopy(profile)
    out["buttons"] = list(profile["commands"].keys())
    out.pop("commands", None)
    return out


def all_remotes() -> list[dict]:
    out = []
    for profile in REMOTE_PROFILES.values():
        out.append({
            "id": profile["id"],
            "name": profile["name"],
            "description": profile["description"],
            "protocols": list(profile["protocols"]),
            "button_count": len(profile["commands"]),
        })
    return out


def get_command(remote_id: str, name: str) -> dict | None:
    profile = REMOTE_PROFILES.get(remote_id)
    if profile is None:
        return None
    cmd = profile["commands"].get(name)
    if cmd is None:
        return None
    return deepcopy(cmd)


def all_buttons(remote_id: str) -> list[dict] | None:
    if remote_id == DEFAULT_REMOTE_ID:
        return hisense_buttons()
    profile = REMOTE_PROFILES.get(remote_id)
    if profile is None:
        return None
    return [
        {
            "name": name,
            **deepcopy(command),
            "repeatable": command.get("repeatable", False),
        }
        for name, command in profile["commands"].items()
    ]
