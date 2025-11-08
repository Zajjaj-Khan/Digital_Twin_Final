import serial
import serial.tools.list_ports
import time
import os

# === Utility Functions ===
def inverse_linear_map(value, input_min, input_max, output_min, output_max):
    """Inverse linear mapping between ranges."""
    if not input_min <= value <= input_max:
        raise ValueError("Input value is outside the specified input range.")
    input_range = input_max - input_min
    output_range = output_max - output_min
    mapped_value = output_max - ((value - input_min) / input_range) * output_range
    return round(mapped_value, 3)


def find_arduino_port():
    """Auto-detect Arduino COM port."""
    for p in serial.tools.list_ports.comports():
        if any(x in p.description for x in ["Arduino", "CH340", "USB-SERIAL"]):
            return p.device
    raise IOError("Arduino not found. Make sure it's connected and drivers are installed.")


def write_scaled_value_to_file(file_path, value, repeats=5):
    """Write scaled value to file multiple times (overwrite file)."""
    with open(file_path, "w") as file:
        for i in range(repeats):
            file.write(str(value))
            if i < repeats - 1:
                file.write("\n")


def read_first_value_from_file(file_path):
    """Read the FIRST numeric value from file (ignores floats, converts to int)."""
    if not os.path.exists(file_path):
        return None
    with open(file_path, "r") as file:
        for line in file:
            line = line.strip()
            if line.replace(".", "", 1).isdigit():  # allow floats like "1000.0"
                return int(float(line))  # convert "1000.0" → 1000
    return None

def linear_map(value, input_min, input_max, output_min, output_max):
    """Normal linear mapping between ranges."""
    if not input_min <= value <= input_max:
        raise ValueError("Input value is outside the specified input range.")
    input_range = input_max - input_min
    output_range = output_max - output_min
    mapped_value = ((value - input_min) / input_range) * output_range + output_min
    return round(mapped_value, 3)


# === Main Program ===
def main():
    try:
        arduino_port = find_arduino_port()
    except Exception as e:
        print("⚠️", e)
        return

    baud = 9600
    file_path = "C:/ProgramData/CODESYS/CODESYSControlWinV3x64/1E940763/output.txt"

    print(f"✅ Found Arduino on {arduino_port}")
    print(f"📄 Logging data to: {file_path}")

    try:
        ser = serial.Serial(arduino_port, baud, timeout=1)
        time.sleep(2)  # Allow Arduino to reset

        while True:
            # === 1. READ FROM ARDUINO ===
            incoming_line = ser.readline().decode("utf-8").strip()

            if "Speed Delay:" in incoming_line:
                try:
                    speed_delay_value = float(incoming_line.replace("Speed Delay: ", ""))
                    scaled_value = inverse_linear_map(speed_delay_value, 5, 90, 35, 1000)

                    # Save scaled value to file
                    write_scaled_value_to_file(file_path, scaled_value)
                    print(f"Arduino → {speed_delay_value} | Scaled → {scaled_value}")

                except Exception as e:
                    print(f"⚠️ Error processing incoming data: {e}")

            # === 2. SEND TO ARDUINO (first value from file) ===
            try:
                file_value = read_first_value_from_file(file_path)
                if file_value is not None:
                    mapped_value = linear_map(file_value, 35, 1000, 5, 90)
                    ser.write(f"{int(mapped_value)}\n".encode())
                    print(f"File → {file_value} | Sent to Arduino → {int(mapped_value)}")
            except Exception as e:
                print(f"⚠️ Error reading file: {e}")

    except KeyboardInterrupt:
        print("\n🛑 Stopped by user.")
        ser.close()
    except Exception as e:
        print("⚠️ Error:", e)


if __name__ == "__main__":
    main()
