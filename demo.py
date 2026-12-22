"""Offline lighting conversation. Uses only synthetic input and a fake device."""
from dataclasses import dataclass
import re
import sys


@dataclass
class Lamp:
    level: int = 0
    online: bool = True

    def write(self, level: int) -> int:
        if not self.online:
            raise TimeoutError
        self.level = level
        return self.level


class Assistant:
    def __init__(self, lamp: Lamp):
        self.lamp = lamp
        self.pending = False
        self.confirmed = None

    def reply(self, text: str) -> str:
        phrase = text.strip().lower().rstrip(".!?")
        pending, self.pending = self.pending, False
        if phrase == "it's a little dark in here":
            self.pending = True
            return "Turn on the lights?"
        if phrase == "yeah, but keep them dim":
            if not pending:
                return "Which lights do you mean?"
            level = 20
        elif phrase == "make it a little brighter":
            if self.confirmed is None:
                return "Set a brightness first."
            level = min(100, self.confirmed + 10)
        elif match := re.fullmatch(r"set the lights to ([0-9]{1,3})%", phrase):
            level = int(match[1])
            if level > 100:
                return "Choose a value from 0% to 100%."
        else:
            return "No matching command."
        try:
            self.confirmed = self.lamp.write(level)
        except TimeoutError:
            self.confirmed = None
            return "No response. Brightness unknown."
        return f"Brightness confirmed at {self.confirmed}%."


SCENARIO = [
    ("It's a little dark in here.", True),
    ("Yeah, but keep them dim.", True),
    ("Make it a little brighter.", True),
    ("Set the lights to 65%", False),
    ("Set the lights to 35%", True),
]


def main():
    lamp = Lamp()
    assistant = Assistant(lamp)
    if "--interactive" in sys.argv:
        print("Type a command, /offline, /online or /quit.")
        for line in sys.stdin:
            command = line.strip()
            if command == "/quit":
                break
            if command in ("/offline", "/online"):
                lamp.online = command == "/online"
                print("Simulated lamp", command[1:])
            else:
                print(assistant.reply(command))
        return
    for text, lamp.online in SCENARIO:
        print(f"You   {text}")
        print(f"VINA  {assistant.reply(text)}\n")


if __name__ == "__main__":
    main()
