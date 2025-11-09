from command import Command, command
import time

@command("wait")
class WaitCommand(Command):
    def run(self, message):
        # expected params: {"duration": micoseconds}
        if "duration" in message:
            duration = int(message["duration"])
            time.sleep_us(duration)
            return {"status": "done"}
        return {"error": "missing_param"}

@command("sleep")
class SleepCommand(Command):
    def run(self, message):
        # expected params: {"duration": milliseconds}
        if "duration" in message:
            duration = int(message["duration"])
            time.sleep_ms(duration)
            return {"status": "done"}
        return {"error": "missing_param"}
