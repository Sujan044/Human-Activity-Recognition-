import threading
import socket
import json
import numpy as np
import joblib
from collections import deque
from fastapi import FastAPI

app = FastAPI()

# Load your trained HAR model
model = joblib.load("trained_model.pkl")

BUFFER = []
WINDOW_SIZE = 200
pred_buffer = deque(maxlen=5)
latest_prediction = "None"

def extract_features(window: np.ndarray):
    features = []
    for axis in range(3):
        axis_data = window[:, axis]
        features.extend([
            axis_data.mean(),
            axis_data.std(),
            axis_data.min(),
            axis_data.max()
        ])
    return np.array(features).reshape(1, -1)

def udp_listener():
    global latest_prediction, BUFFER
    UDP_IP = "0.0.0.0"
    UDP_PORT = 5005
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    print(f"Listening on UDP {UDP_IP}:{UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(4096)
        try:
            # Decode JSON from Sensagram
            json_data = json.loads(data.decode())
            acc_values = json_data.get("values")
            if acc_values:
                BUFFER.append(acc_values)
                if len(BUFFER) > WINDOW_SIZE:
                    BUFFER = BUFFER[-WINDOW_SIZE:]
                if len(BUFFER) == WINDOW_SIZE:
                    window = np.array(BUFFER)
                    features = extract_features(window)
                    prediction = model.predict(features)[0]
                    pred_buffer.append(prediction)
                    latest_prediction = max(set(pred_buffer), key=list(pred_buffer).count)
                    print(f"Live Activity: {latest_prediction}")
        except Exception as e:
            print("Error:", e)

# Start UDP listener in a separate daemon thread
threading.Thread(target=udp_listener, daemon=True).start()

# FastAPI endpoints
@app.get("/")
def home():
    return {"message": "HAR Backend Running!"}

@app.get("/prediction")
def get_prediction():
    return {"latest_prediction": latest_prediction}
