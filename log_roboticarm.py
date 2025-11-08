import serial
import serial.tools.list_ports 
import time
import os

def inverse_linear_map(value, input_min, input_max, output_min, output_max):
  """
  Maps a value from an input range to an output range with an inverse relationship.

  As the input value approaches the minimum of its range, the output value
  will approach the maximum of its range. Conversely, as the input value
  approaches the maximum of its range, the output will approach the minimum
  of its range.

  Args:
    value: The input value to be mapped.
    input_min: The minimum of the input range.
    input_max: The maximum of the input range.
    output_min: The minimum of the output range.
    output_max: The maximum of the output range.

  Returns:
    The mapped value in the output range.
  """

  # Ensure the value is within the input range
  if not input_min <= value <= input_max:
    raise ValueError("Input value is outside the specified input range.")

  # Calculate the percentage of the value within the input range
  input_range = input_max - input_min
  output_range = output_max - output_min
  
  # Map the value to the output range
  mapped_value = output_max - ((value - input_min) / input_range) * output_range
  
  return round(mapped_value, 3)

# === Automatically detect Arduino COM port ===
def find_arduino_port():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        if 'Arduino' in p.description or 'CH340' in p.description or 'USB-SERIAL' in p.description:
            return p.device
    raise IOError("Arduino not found. Make sure it's connected and drivers are installed.")

try:
    arduino_port = find_arduino_port()
except Exception as e:
    print("⚠️", e)
    exit()

baud = 9600

# === Save log file to Desktop ===
file_path = ("C:/ProgramData/CODESYS/CODESYSControlWinV3x64/1E940763/output.txt")

print(f"✅ Found Arduino on {arduino_port}")
print(f"📄 Logging data to: {file_path}")

try:
    ser = serial.Serial(arduino_port, baud)
    time.sleep(2)  # Give Arduino time to reset

    # The file handling is now done inside the loop
    while True:
        incoming_line = ser.readline().decode('utf-8').strip()

        # Filter for the correct line from the Arduino
        if "Speed Delay:" in incoming_line:
            # Extract just the number
            speed_delay_value = incoming_line.replace("Speed Delay: ", "")
            
            # Print the current value to the terminal
            # print(speed_delay_value)
            
            # --- This is the new file handling logic ---
            # It opens the file, writes one value, and immediately closes it.
            # The "w" mode automatically clears the file before writing.
            try:
                with open(file_path, "w") as file:
                    for _ in range(5):
                        file.write(str(inverse_linear_map(float(speed_delay_value), 5, 90, 35, 1000)))
                        if _ < 4:  # Only add a newline if it's not the last iteration
                            file.write("\n")
            except Exception as e:
                print(f"⚠️ Error writing to file: {e}")


except KeyboardInterrupt:
    ser.close()
except Exception as e:
    print("⚠️ Error:", e)