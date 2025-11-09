# commands.py - example command implementations
from command import Command, command
from machine import Pin, I2C  # type: ignore
from bme280 import BME280

# Initialize I2C
i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)

@command("bme")
class BmeScanCommand(Command):
    def run(self, message):
        bme = BME280(i2c=i2c)
        result = bme.read_compensated_data()
        return result
        
