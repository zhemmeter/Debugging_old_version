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