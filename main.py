import GUI.interface_gui as interface_gui
import sys
import time
import struct

from datetime import datetime
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QTimer
from network.UDPConnection import UDPConnection
from network.ProcessData import process_data_guessing, save_data_to_csv
from GUI.interface_gui import MainWindow
from network.MotorValues import MotorValues

print("Initializing UDP Connections")
receiveIPAdresse = "172.22.11.1"
sendIPAdresse =  "10.6.56.50" #"172.22.11.2"

connections = {
    "connection": UDPConnection(receiveIPAdresse, sendIPAdresse, 62012, 62011),
    "mode":       UDPConnection(receiveIPAdresse, sendIPAdresse, 62014, 62013),
    "motorData":  UDPConnection(receiveIPAdresse, sendIPAdresse, 62016, 62015),
    "motorValues":UDPConnection(receiveIPAdresse, sendIPAdresse, 62020, 62019),
    "safety":    UDPConnection(receiveIPAdresse, sendIPAdresse, 62022, 62021),
    "HardSafety":UDPConnection(receiveIPAdresse, sendIPAdresse, 62032, 62031),
    "SoftSafety":UDPConnection(receiveIPAdresse, sendIPAdresse, 62034, 62033)
}


print("UDP Connections initialized:")
print(f"Sending to Mode-Port: {sendIPAdresse}:62013")
print(f"Sending to MotorValues-Port: {sendIPAdresse}:62019")

mode_conn = connections["mode"]
motor_conn = connections["motorValues"]
#app_window = None

try:
    print("Sending MODE: RUN (2.0f)")
    run_mode_bytes = struct.pack('<f', 2.0)  # Pack the float value 2.0 into bytes
    mode_conn.send_socket.sendto(run_mode_bytes, mode_conn.send_address)
    print("MODE sent successfully.")

    time.sleep(0.5)  # Short delay to ensure the message is sent before starting the GUI

    # Sending MotorValues
    counter = 0
    print("\n Starting to send MotorValues...")

    while True:
        motor_data = MotorValues()
        motor_data.positionLinear = 10.0 + (counter * 0.1)  # Example changing value
        motor_data.positionRotatory = 0.0 
        motor_data.positionFlexion = 0.0

        #Send the MotorValues object
        motor_conn.send(motor_data)
        print(f"Sent MotorValues: positionLinear={motor_data.positionLinear:.2f}")

        counter += 1
        time.sleep(1)  # Send every 1 second

except KeyboardInterrupt:
    print("\n\n=== Test stopped ===")

    mode_conn.close()
    motor_conn.close()

except Exception as e:
    print(f"An error occurred: {e}")
    mode_conn.close()
    motor_conn.close()
    sys.exit(1)


"""def process_safety_loop(connections, progress_signal=None, result_signal=None):
    print("--- THREAD GESTARTET ---")
    
    if progress_signal is None or result_signal is None:
        print("error: no signals provided to process_safety_loop!")
        return

    checks = [{'key': 'SoftSafety', 'row': 0},
          {'key': 'HardSafety', 'row': 1}
          ]

    try:
        for check in checks:
            key = check['key']
            row = check['row']
            conn = connections.get(key)

            if conn is None:
                print(f"Error: No connection found for key '{key}'")
                continue

            progress_signal.emit((row, "Running", (255, 255, 0)))  # Update status to "Running" with yellow background

            conn.receive()
            #short break so you can always see running status in the GUI
            time.sleep(0.5)

            if conn.udpMessage is not None:
                try:
                    print(f"Processing data for {key}...")
                    data = process_data_guessing(conn.udpMessage)
                    
                    # Check if data is valid 
                    if data is None:
                        raise ValueError("process_data_guessing hat None zurückgegeben (Daten ungültig?)")
                    
                    if not isinstance(data, dict):
                        raise TypeError(f"Expected Dictionary, got: {type(data)}")

                    
                    is_emergency = data.get('emergency_value', False)
                    if is_emergency == False:
                        issues = []
                        issues = data.get('active_issues', [])
                        
                        issues_str = ", ".join(issues)
                        msg = f"{key} failed: {issues_str}"
                        print(f"!!! ERROR !!! {msg}")
                        
                        result_signal.emit((row, "Triggered", (255, 0, 0), msg))
                        break # stop the loop

                    else:
                        print(f"{key}: Okay")
                        result_signal.emit((row, "Okay", (0, 255, 0), ""))
                
                except Exception as e:
                    # Hier landen wir jetzt mit einer LESBAREN Fehlermeldung
                    print(f"Verarbeitungsfehler bei {key}: {e}")
                    print(f"Empfangene Raw-Daten waren: {conn.udpMessage}") # Hilft beim Debuggen!
                    
                    error_msg = f"Data Invalid: {str(e)}"
                    result_signal.emit((row, "Process_Error", (255, 0, 0), error_msg))
                    # Optional: Hier auch abbrechen, wenn Daten kaputt sind
                    break

    except Exception as e:
        result_signal.emit((row, "Thread_Error", (255, 0, 0), f"Error in safety check thread: {str(e)}"))  # Update status to "Thread_Error" with red background and error message

"""
"""try:
    while True:
        for name, conn in connections.items():
            conn.receive()
                
            # save received data in CSV-Format for later use
            if conn.udpMessage is not None:
                save_data_to_csv(conn.udpMessage, name)
                print(f" Gespeichert: {name} -> {conn.udpMessage}")
            
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\n\n=== Datensammlung gestoppt ===")
    print("Daten wurden in 'udp_training_data.csv' gespeichert.")
    
if __name__ == "__main__":
    print("Starting Application...")
    app = QApplication(sys.argv)

    print("Creating Main Window...")
    window = interface_gui.MainWindow(connections=connections)
    
    print("Showing Main Window...")
    window.show()
    
    # Importan: After showing the window, we need to process the events to ensure that the GUI is fully initialized before we start the worker thread.
    app.processEvents() 

    print("Starting Timer for Safety Check (in 1000ms)...")
    # Starts the check after 1 second to ensure the GUI is fully loaded before the worker thread starts.
    QTimer.singleShot(1000, lambda: window.start_safety_check(connections, process_safety_loop))

    print("Starting Event-Loop...")
    sys.exit(app.exec())"""
