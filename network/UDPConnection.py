import socket
from network.MotorValues import MotorValues
from network.ProcessData import process_data_guessing

class UDPConnection:
    def __init__(self, receiveIPAdresse, sendIPAdresse, receivePort, sendPort):

        self.udpMessage = None

        self.send_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.send_address = (sendIPAdresse, sendPort)

        self.receive_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.receive_socket.bind((receiveIPAdresse, receivePort))
        self.receive_socket.settimeout(1.0)  # Set timeout for non-blocking receive

    def receive(self):
        try:
            data, addr = self.receive_socket.recvfrom(1024)
            self.udpMessage = process_data_guessing(data)
            print(f"Received from {addr}: {self.udpMessage}")
        except socket.timeout:
            pass  # No data received, continue without blocking

    #only for MotorValues
    def send(self, data):
        bytes_to_send = data.to_bytes()
        self.send_socket.sendto(bytes_to_send, self.send_address)