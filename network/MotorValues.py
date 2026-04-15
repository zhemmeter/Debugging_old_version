import struct

class MotorValues:
    def __init__(self):
        self.positionLinear = 0.0
        self.positionRotatory = 0.0
        self.positionFlexion = 0.0

        self.velocityLinear = 0.0
        self.velocityRotatory = 0.0
        self.velocityFlexion = 0.0
        self.appliedForceLinear = 0.0
        self.appliedTorqueRotatory = 0.0
        self.appliedTorqueFlexion = 0.0
    
    def to_bytes(self):
         # Pack the 9 float values into a byte array (36 bytes total)
        return struct.pack('<9f', 
            self.positionLinear, self.positionRotatory, self.positionFlexion,
            self.velocityLinear, self.velocityRotatory, self.velocityFlexion,
            self.appliedForceLinear, self.appliedTorqueRotatory, self.appliedTorqueFlexion)

    @staticmethod
    def from_bytes(data):
        """Wandelt Bytes in ein Objekt um (zum Empfangen)."""
        if len(data) != 36:
            raise ValueError(f"Falsche Länge: Erwartet 36 Bytes, bekam {len(data)}")
        
        # unpacks the 9 floats from the byte data
        values = struct.unpack('<9f', data)
        
        # create a new MotorValues object and assign the unpacked values to the respective attributes
        obj = MotorValues()
        obj.positionLinear = values[0]
        obj.positionRotatory = values[1]
        obj.positionFlexion = values[2]
        obj.velocityLinear = values[3]
        obj.velocityRotatory = values[4]
        obj.velocityFlexion = values[5]
        obj.appliedForceLinear = values[6]
        obj.appliedTorqueRotatory = values[7]
        obj.appliedTorqueFlexion = values[8]
        
        return obj