import serial
import pynmea2
import time
from datetime import datetime

def read_utc_from_imu(port='COM9', baudrate=115200):
    """
    Read UTC time from IMU560 GPS/INS system
    
    Args:
        port: Serial port (default COM9)
        baudrate: Common rates are 9600, 19200, 38400, 57600, 115200
    """
    
    try:
        # Open serial connection
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=1.0,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE
        )
        
        print(f"Connected to {port} at {baudrate} baud")
        print("Reading UTC time data...\n")
        
        last_print_time = 0
        
        while True:
            try:
                # Read line from serial port
                line = ser.readline().decode('ascii', errors='ignore').strip()
                
                if line:
                    # Check if it's a valid NMEA sentence
                    if line.startswith('$'):
                        try:
                            msg = pynmea2.parse(line)
                            
                            # Extract UTC from different NMEA sentence types
                            utc_time = None
                            utc_date = None
                            
                            # GPRMC contains both time and date
                            if isinstance(msg, pynmea2.types.talker.RMC):
                                if msg.timestamp and msg.datestamp:
                                    utc_time = msg.timestamp
                                    utc_date = msg.datestamp
                            
                            # GPGGA contains time only
                            elif isinstance(msg, pynmea2.types.talker.GGA):
                                if msg.timestamp:
                                    utc_time = msg.timestamp
                            
                            # GPZDA contains full UTC date/time
                            elif isinstance(msg, pynmea2.types.talker.ZDA):
                                if msg.timestamp and msg.datestamp:
                                    utc_time = msg.timestamp
                                    utc_date = msg.datestamp
                            
                            # Print UTC time once per second
                            current_time = time.time()
                            if utc_time and (current_time - last_print_time >= 1.0):
                                if utc_date:
                                    # Full datetime with microseconds
                                    utc_datetime = datetime.combine(utc_date, utc_time)
                                    print(f"UTC DateTime: {utc_datetime.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}")
                                else:
                                    # Time only with microseconds
                                    print(f"UTC Time: {utc_time.strftime('%H:%M:%S.%f')[:-3]}")
                                
                                last_print_time = current_time
                                
                        except pynmea2.ParseError:
                            # If it's not standard NMEA, print raw data
                            if time.time() - last_print_time >= 1.0:
                                print(f"Raw data: {line}")
                                last_print_time = time.time()
                
            except KeyboardInterrupt:
                print("\nStopping...")
                break
            except Exception as e:
                print(f"Error reading data: {e}")
                
    except serial.SerialException as e:
        print(f"Serial port error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check if COM9 is the correct port")
        print("2. Ensure no other program is using the port")
        print("3. Try different baud rates (9600, 19200, 38400, 57600, 115200)")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Serial port closed")

# Alternative: Raw data reader if NMEA parsing doesn't work
def read_raw_data(port='COM9', baudrate=115200):
    """
    Read raw data from IMU560 to identify the protocol
    """
    try:
        ser = serial.Serial(port=port, baudrate=baudrate, timeout=1.0)
        print(f"Reading raw data from {port}...")
        print("Press Ctrl+C to stop\n")
        
        for _ in range(50):  # Read 50 lines to identify pattern
            line = ser.readline()
            print(f"Raw: {line}")
            print(f"Decoded: {line.decode('ascii', errors='ignore').strip()}")
            print("-" * 50)
            time.sleep(0.1)
            
        ser.close()
    except Exception as e:
        print(f"Error: {e}")

# Main execution
if __name__ == "__main__":
    # First, install required packages:
    # pip install pyserial pynmea2
    
    # Try standard NMEA parsing first
    read_utc_from_imu(port='COM9', baudrate=115200)
    
    # If the above doesn't work, uncomment this to see raw data:
    # read_raw_data(port='COM9', baudrate=115200)