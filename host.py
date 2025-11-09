import serial
import json
import time

def send(port, message, timeout=2):
    # Convert to JSON and add newline
    print("send", message)
    json_message = json.dumps(message) + "\n"
    try:
        # Open serial port
        with serial.Serial(port, 115200, timeout=1) as ser:
            # Clear any pending data
            ser.reset_input_buffer()
            
            # Send the message
            ser.write(json_message.encode('utf-8'))
            
            # Wait for and read the response
            # Give device time to process
            time.sleep(0.1)
            
            response = ""
            start_time = time.time()
            while time.time() - start_time < timeout:  # wait up to 2 seconds for response
                if ser.in_waiting:
                    new_data = ser.readline().decode('utf-8').strip()
                    if new_data:
                        response = new_data
                        break
                time.sleep(0.1)
            print(response)
            try:
                # Parse the JSON response
                if response:
                    return json.loads(response)
                else:
                    return {"status": "error", "error": "no_response"}
            except json.JSONDecodeError as e:
                return {"status": "error", "error": "invalid_json_response", "raw": response, "parse_error": str(e)}
    except serial.SerialException as e:
        
        return {"status": "error", "error": "serial_error", "message": str(e)}

def parse_command(cmd):
    if isinstance(cmd, str):
        return {"command": cmd}
    elif isinstance(cmd, tuple):
        command = cmd[1]
        command["command"] = cmd[0]
        return command
        
def send_command(port, command, timeout=2):
    return send(port, parse_command(command), timeout=timeout)

def send_commands(port, commands, timeout=2):
    cmds = [parse_command(cmd) for cmd in commands]
    return send(port, cmds, timeout=timeout)

def main():
    # Example usage
    port = "COM13"  # Change this to your serial port
    
    result = send_command(port, "led.on", timeout=5)
    print("command response:", result)
    
    commands = ["ping","power.on", ("sleep",{"duration": 1500}),"i2c.scan", "power.off","ping"]
    result = send_commands(port, commands, 10)
    
    result = send_command(port, "led.off", timeout=5)
    print("command response:", result)


if __name__ == "__main__":
    main()