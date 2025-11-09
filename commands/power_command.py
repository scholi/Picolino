from command import Command, command
from machine import Pin

power = Pin(16, Pin.OUT)

@command("power")
class PowerCommand(Command):
 def run(self, message):
        cmd = message["command"]
        # expected params: {"on": true} or {"toggle": true}
        if cmd == "toggle":
            power.value(not power.value())
            return {"power": bool(power.value())}
        if cmd is None:
            if "state" in message :
                state = bool(message["state"])
                power.value(1 if state else 0)
                return {"power": state}
            return {"error": "missing state or sub-command"}
        if cmd=="on":
            power.value(1)
            return {"power": True}
        if cmd=="off":
            power.value(0)
            return {"power": False}

        return {"error": "missing_param"}
