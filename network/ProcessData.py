import csv
import os
import struct
import json
from network.MotorValues import MotorValues
from datetime import datetime

def parse_safety_json(json_data):
    """Parses the JSON data for safety status and error codes."""
    if not isinstance(json_data, dict):
        return None
    
    items = list(json_data.items())

    if len(items) < 1:
        return None
    
    emergency_key, emergency_value = items[0]
    

    active_issues = []
    for key, value in items:
        if value is True:
            active_issues.append(key)

    return {"emergency_key": emergency_key, "emergency_value": emergency_value, "active_issues": active_issues}

def process_data_guessing(data):
    # First try: Is it MotorValues (36 bytes)?

    if isinstance(data, dict):
        return data
    
    if len(data) == 36:
        try:
            return MotorValues.from_bytes(data)
        except: pass

    # Second try: Is it a Float? (Check for length 4)
    if len(data) == 4:
        try:
            return struct.unpack('<f', data)[0]
        except: pass

    # Third try: Is it Text?
    try:
        text = data.decode('utf-8', errors='strict').strip('\x00')
        # Only return if it's "meaningful" text (optional)

        if not text:
            return None
        
        if '{' in text and '}' in text:
            start_index = text.find('{')
            end_index = text.rfind('}') + 1
            
            if start_index != -1 and end_index != -1:
                json_str = text[start_index:end_index]
                json_obj = json.loads(json_str)

                safety_results = parse_safety_json(json_obj)

                if safety_results is not None:
                    return safety_results
                
                return json_obj
            
        if text.isprintable() or len(text) > 0:
            return text
    except: pass

    print(f"Unbekanntes Format ({len(data)} Bytes): {data}")
    return None

def save_data_to_csv(data, connection_name, filename="udp_training_data.csv"):
    """saves UDP-data in CSV-Format for later use"""
    file_exists = os.path.isfile(filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        
        # If the file is new, write the header
        if not file_exists:
            writer.writerow(["timestamp", "connection_name", "raw_data", "data_type"])
        
        # Determine the data type and convert to string for storage
        data_type = type(data).__name__
        raw_data = str(data) if data is not None else "None"
        
        writer.writerow([timestamp, connection_name, raw_data, data_type])