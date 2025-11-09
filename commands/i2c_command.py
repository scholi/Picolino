# commands.py - example command implementations
from command import Command, command
from machine import Pin, I2C  # type: ignore
from binascii import unhexlify, hexlify
# Initialize I2C
i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)

def crc(data):
    """Calculate CRC8 checksum for the given data."""
    CRC8_INIT: int = 0xFF
    CRC8_POLYNOMIAL: int = 0x31
    crc: int = CRC8_INIT
    
    for x in data:
        crc ^= x
        for _ in range(8):
            if crc & 0x80:
                crc = (crc << 1) ^ CRC8_POLYNOMIAL
            else:
                crc <<= 1
            crc &= 0xFF  # Ensure crc stays within 8 bits
    return crc

def unhex(array):
    if isinstance(array, str):
        return unhexlify(array)
    if isinstance(array, list):
        return bytes(array)
    raise Exception("Invalid unhex parameter. Expect array or string")

def unhex_addr(value):
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return unhexlify(value)[0]
    
@command("i2c")
class I2cScanCommand(Command):
    def add_crc(self, data):
        """Add CRC bytes after every 2 bytes of data."""
        result = bytes()
        if len(data) % 2 != 0:
            raise ValueError("Data length must be even to add CRC bytes")
        for i in range(0, len(data), 2):
            checksum = crc(data[i:i+2])
            result += data[i:i+2] + bytes([checksum])
        return result
    
    def check_crc(self, data):
        """Verify CRC bytes and return data without CRC bytes."""
        result = bytes()
        crc_valid = True
        if len(data) % 3 != 0:
            raise ValueError("Data length must be multiple of 3 to check CRC bytes")
        for i in range(0, len(data), 3):
            chunk = data[i:i+3]
            expected_crc = chunk[2]
            calculated_crc = crc(chunk[:2])
            if expected_crc != calculated_crc:
                crc_valid = False
            result += chunk[:2]
        return result, crc_valid
        
    def run(self, params):
        """Execute I2C commands based on the provided parameters."""
        use_crc: bool = bool(params.get("crc", False))

        if "command" not in params:
            return {"error": "missing_param"}
            
        cmd = str(params["command"])

        if cmd == "scan":
            devices: List[int] = i2c.scan()
            return {"devices": devices}
            
        if cmd == "write" and "address" in params and "data" in params:
            write_data = unhex(params["data"])
            
            if use_crc:
                write_data = self.add_crc(write_data)
            i2c.writeto(unhex_addr(params["address"]), write_data)
            return {"status": "ok"}
            
        if cmd == "read" and "address" in params and "num_bytes" in params:
            data = i2c.readfrom(unhex_addr(params["address"]), params["num_bytes"])

            if use_crc:
                data, valid_crc = self.check_crc(data)
                return {"data": list(data),"crc_valid": valid_crc, "hex_data": hexlify(data)}
            return {"data": list(data), "hex_data": hexlify(data)}
            
        if cmd == "write_read" and "address" in params and "write_data" in params and "read_num_bytes" in params:
            write_data = unhex(params["write_data"])
            addr = unhex_addr(params["address"])
            if use_crc:
                write_data = self.add_crc(write_data)
            print("write", write_data, "at",addr)
            i2c.writeto(addr, write_data)
            
            data = i2c.readfrom(addr, params["read_num_bytes"])
            print(data)
            if use_crc:
                data, valid_crc = self.check_crc(data)
                return {"data": list(data),"crc_valid": valid_crc, "hex_data": hexlify(data)}
            return {"data": list(data), "hex_data": hexlify(data)}
            
        return {"error": "missing_param"}