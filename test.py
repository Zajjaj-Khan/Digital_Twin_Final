import serial
import serial.tools.list_ports 
import time
import os

# --- Helper Functions (Unchanged) ---
def inverse_linear_map(value, input_min, input_max, output_min, output_max):
    """ Inverse map: input_min -> output_max, input_max -> output_min. Returns float. """
    value = max(min(value, input_max), input_min)
    input_range = input_max - input_min
    output_range = output_max - output_min
    mapped_value = output_max - ((value - input_min) / input_range) * output_range
    return round(mapped_value, 3) 

def linear_map(value, input_min, input_max, output_min, output_max):
    """ Standard linear map. Returns integer. """
    value = max(min(value, input_max), input_min)
    input_range = input_max - input_min
    output_range = output_max - output_min
    mapped_value = output_min + ((value - input_min) / input_range) * output_range
    return int(round(mapped_value))

def find_arduino_port():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        if 'Arduino' in p.description or 'CH340' in p.description or 'USB-SERIAL' in p.description:
            return p.device
    raise IOError("Arduino not found. Make sure it's connected and drivers are installed.")
# -----------------------------------------------------------

try:
    arduino_port = find_arduino_port()
except Exception as e:
    print("⚠️", e)
    exit()

baud = 9600

# === SINGLE FILE PATH (Consolidated) ===
# This file will hold two lines: Line 1 (Pot Output), Line 2 (Manual Input)
# NOTE: Ensure this file exists and has at least two lines of dummy data initially!
single_file_path = "C:/ProgramData/CODESYS/CODESYSControlWinV3x64/1E940763/output.txt" 

print(f"✅ Found Arduino on {arduino_port}")
print(f"📄 Reading/Writing to single file: {single_file_path}")

# === Scaling for Potentiometer (Arduino -> File, Line 1) ===
# IN: int 5-90 (Speed Delay) -> OUT: float 1000.0-35.0 (Inverse Scale)
POT_IN_MIN = 5.0
POT_IN_MAX = 90.0
POT_OUT_MIN = 35.0
POT_OUT_MAX = 1000.0

# === Scaling for Arduino Command (File Line 2 -> Arduino) ===
# IN: float 35.0-1000.0 (Manual Command) -> OUT: int 5-90 (Speed Delay)
COMMAND_IN_MIN = 35.0  
COMMAND_IN_MAX = 1000.0
COMMAND_OUT_MIN = 5 
COMMAND_OUT_MAX = 90
# --------------------------------------------------------------------------

try:
    ser = serial.Serial(arduino_port, baud, timeout=1) 
    time.sleep(2) 

    while True:
        # 1. READ FROM ARDUINO (Potentiometer Data)
        incoming_line = ser.readline().decode('utf-8').strip()

        if incoming_line.startswith("Speed Delay:"):
            try:
                speed_delay_value = float(incoming_line.replace("Speed Delay:", "").strip())
                
                # Inverse scale to get the float value for the file (e.g., 5 -> 1000.0)
                scaled_pot_value = inverse_linear_map(
                    speed_delay_value, POT_IN_MIN, POT_IN_MAX, POT_OUT_MIN, POT_OUT_MAX
                )
                
                # 2. WRITE TO FILE (Update Line 1 with Potentiometer Data)
                # Read all lines first to avoid losing the input command line
                try:
                    with open(single_file_path, "r") as file:
                        lines = file.readlines()
                except FileNotFoundError:
                    # Create the file with dummy lines if it doesn't exist
                    lines = ["1000.000\n", "500.000\n"] 
                
                # Ensure we have at least 2 lines (Line 1 for output, Line 2 for input)
                while len(lines) < 2:
                    lines.append("500.000\n") 
                    
                # Overwrite Line 1 with the new Potentiometer value
                lines[0] = f"{scaled_pot_value:.3f}\n" 

                # Write all lines back to the file
                with open(single_file_path, "w") as file:
                    file.writelines(lines) 
            
            except ValueError:
                pass # Ignore malformed serial lines
        
        # 3. READ FROM FILE (Get Manual Command from Line 2)
        try:
            with open(single_file_path, "r") as file:
                lines = file.readlines()
            
            # Read the value from the SECOND line (index 1)
            manual_command_str = lines[1].strip() 
            manual_command_value = float(manual_command_str)
            
            # Scale the float file value (35.0-1000.0) to the integer speed delay (5-90)
            target_speed = linear_map(
                manual_command_value, COMMAND_IN_MIN, COMMAND_IN_MAX, COMMAND_OUT_MIN, COMMAND_OUT_MAX
            )
            
            # 4. WRITE TO ARDUINO (Send Manual Speed Command)
            command_to_send = f"SPEED:{target_speed}\n"
            ser.write(command_to_send.encode('utf-8'))
            
            # print(f"File Input ({manual_command_value}) -> Speed Command: {target_speed}")
            
        except IndexError:
            # This handles the case where the file has been emptied or only has one line
            # It's safest to just continue.
            pass
        except FileNotFoundError:
            pass
        except ValueError:
            pass
        except Exception:
             pass

except KeyboardInterrupt:
    if 'ser' in locals() and ser.is_open:
        ser.close()
    print("\nProgram terminated.")
except Exception as e:
    print("⚠️ Critical Error:", e)