import serial
import time

from python_modules.states import StateWriter

def read_from_esp32(
    SERIAL_PORT, BAUD_RATE,
    structure, measurement_header, measurement_formater,
    overwrite
):
    esp32 = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    esp32.setDTR(False)
    esp32.setRTS(False)
    time.sleep(0.1)
    esp32.setDTR(True)
    esp32.setRTS(True)
    time.sleep(0.5)
    esp32.reset_input_buffer()

    writer = StateWriter(
        esp32,
        structure, measurement_header, measurement_formater,
        overwrite
    )
    
    print(">>> Reading from ESP32...")

    try:
        writer.read_setup()
        writer.read_measurements()
        
    except KeyboardInterrupt:
        print("\nExiting...")
    
    finally:
        esp32.close()
        print("\nEsp32 connection closed.")

if __name__ == "__main__":
    read_from_esp32()
