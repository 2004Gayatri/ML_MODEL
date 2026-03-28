import asyncio
import json
import random
import pickle
import pandas as pd
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

# --- FastAPI App Initialization ---
app = FastAPI()

# Allow CORS for React (Vite default port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- WebSocket Connection Manager ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"DEBUG: New connection client={websocket.client.host}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            print(f"DEBUG: Disconnected client={websocket.client.host}")

    async def broadcast(self, message: dict):
        if not self.active_connections:
            return
        
        print(f"DEBUG: Broadcasting to {len(self.active_connections)} clients")
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                print(f"DEBUG: Broadcast error: {e}")
                continue

manager = ConnectionManager()

# --- ML Model Global ---
model = None
results_history = []
request_queue = asyncio.Queue()

@app.on_event("startup")
async def startup_event():
    global model
    try:
        with open("model.pkl", "rb") as f:
            model = pickle.load(f)
        print("ML Model loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}")

    # Start background tasks
    asyncio.create_task(ad_request_producer())
    asyncio.create_task(prediction_consumer())

# --- Background Tasks ---

async def ad_request_producer():
    """Generates fake ad requests every 2 seconds matching generate_data.py logic"""
    categories = ['news', 'gaming', 'finance', 'social', 'travel']
    devices = ['mobile', 'desktop']
    regions = ['north', 'south', 'east', 'west']
    positions = ['top', 'sidebar', 'feed']
    
    while True:
        await asyncio.sleep(2)
        cat = random.choice(categories)
        dev = random.choice(devices)
        reg = random.choice(regions)
        pos = random.choice(positions)
        
        # Logic-based bidding (Matching generate_data.py)
        base_bid = random.uniform(0.1, 2.0)
        if cat == 'finance': base_bid *= 2.5
        if cat == 'travel': base_bid *= 1.8
        
        request = {
            "ad_id": f"#{hex(random.getrandbits(16))[2:].upper()}",
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "device_type": dev,
            "site_category": cat,
            "ad_position": pos,
            "user_region": reg,
            "user_age": random.randint(18, 65),
            "bid_price": round(base_bid, 2)
        }
        await request_queue.put(request)

async def prediction_consumer():
    """Processes ad requests, predicts CTR, and broadcasts results"""
    global model
    while True:
        request = await request_queue.get()
        
        if model:
            # Prepare data for model (The model expects 'site_category', 'device_type', 'ad_position', 'user_region')
            # Mapping missing 'user_region' to a random value
            regions = ["US", "EU", "Asia", "Africa"]
            input_df = pd.DataFrame([{
                "site_category": request["site_category"],
                "device_type": request["device_type"],
                "ad_position": request["ad_position"],
                "user_region": random.choice(regions)
            }])
            
            # Predict CTR (Probability of class 1)
            prob = model.predict_proba(input_df)[0][1]
            
            # Enrich request with Prediction Score
            record = {**request, "prediction_score": round(prob, 4)}
            
            # Store in history
            results_history.append(record)
            if len(results_history) > 100:
                results_history.pop(0)
            
            # Broadcast to WebSocket clients
            await manager.broadcast(record)
            
        request_queue.task_done()

# --- Endpoints ---

@app.get("/results")
async def get_results():
    return results_history

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Wait for data purely to keep connection alive
            # If the client sends data, we just ignore it
            # The broadcast method handles sending data *to* the client
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"DEBUG: WebSocket endpoint error: {e}")
        manager.disconnect(websocket)

@app.get("/")
async def root():
    return {"status": "ok", "message": "AdPulse Backend Running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
