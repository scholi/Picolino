from command import Command, command
import time

@command("ping")
class PingCommand(Command):
    def run(self, message):
        return {"time": time.ticks_us()}