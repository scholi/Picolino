# commands.py - example command implementations
from command import Command, command
import machine
import time

led = machine.Pin("LED", machine.Pin.OUT)

@command("led")
class LedCommand(Command):
     def run(self, message):
            cmd = message["command"]
            # expected params: {"on": true} or {"toggle": true}
            if cmd == "toggle":
                led.value(not led.value())
                return {"led": bool(led.value())}
            if cmd is None:
                if "state" in message :
                    state = bool(message["state"])
                    led.value(1 if state else 0)
                    return {"led": state}
                return {"error": "missing state or sub-command"}
            if cmd=="on":
                led.value(1)
                return {"led": True}
            if cmd=="off":
                led.value(0)
                return {"led": False}

            return {"error": "missing_param"}
