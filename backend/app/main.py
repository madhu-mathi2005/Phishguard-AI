from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import uuid
import csv
from datetime import datetime
import os
import re 

from app.agent.agent_executor import create_phishguard_agent
from app.agent.callback import WebSocketCallbackHandler
from app.agent.tools.ml_classifier import create_features_for_single_url
from app.services.explainability import get_shap_summary, generate_natural_language_explanation

app = FastAPI(title="PhishGuard AI API", description="API for real-time, explainable phishing detection.")

def _extract_json_from_response(text: str) -> str | None:
    """
    Finds and extracts the first valid JSON object from a string that might contain other text.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)
    return None

origins = ["http://localhost:3000", "localhost:3000"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
class ConnectionManager:
    def __init__(self): self.active_connections: dict[str, WebSocket] = {}
    async def connect(self, ws: WebSocket, client_id: str): await ws.accept(); self.active_connections[client_id] = ws
    def disconnect(self, client_id: str):
        if client_id in self.active_connections: del self.active_connections[client_id]
    async def send_personal_message(self, msg: str, client_id: str):
        if client_id in self.active_connections: await self.active_connections[client_id].send_text(msg)
manager = ConnectionManager()
agent_executor = create_phishguard_agent()
class URLRequest(BaseModel): url: str; client_id: str
class FeedbackRequest(BaseModel): url: str; verdict: str; is_correct: bool

@app.websocket("/ws/agent-trace/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        await manager.send_personal_message(json.dumps({"type": "status", "message": "Connection established."}), client_id)
        while True: await websocket.receive_text()
    except WebSocketDisconnect: manager.disconnect(client_id)

@app.post("/api/analyze")
async def analyze_url(request: URLRequest):
    websocket = manager.active_connections.get(request.client_id)
    if not websocket: return {"error": "WebSocket connection not found."}
    callback_handler = WebSocketCallbackHandler(websocket)
    normalized_url = request.url.strip()
    if not normalized_url.startswith(('http://', 'https://')):
        normalized_url = 'http://' + normalized_url
        await manager.send_personal_message(json.dumps({"type": "status", "message": f"Normalized to: {normalized_url}"}), request.client_id)

    try:
        agent_response = await agent_executor.ainvoke({"input": f"Analyze the URL: {normalized_url}"}, {"callbacks": [callback_handler]})
        raw_output = agent_response['output']
        json_string = _extract_json_from_response(raw_output)

        if not json_string:
            raise ValueError(f"Agent failed to produce any valid JSON block. Raw output: {raw_output}")

        final_verdict_data = json.loads(json_string)

    except Exception as e:
        error_message = f"Agent execution error: {str(e)}"
        await manager.send_personal_message(json.dumps({"type": "error", "message": error_message}), request.client_id)
        return {"error": error_message}
    
    try:
        feature_vector, feature_names = create_features_for_single_url(normalized_url)
        shap_summary = get_shap_summary(feature_vector, feature_names)
        natural_language_explanation = generate_natural_language_explanation(url=normalized_url, final_verdict=final_verdict_data.get("verdict", "N/A"), shap_values_summary=shap_summary)
        final_response = {**final_verdict_data, "shap_explanation": natural_language_explanation}
        await manager.send_personal_message(json.dumps({"type": "final_result", "data": final_response}), request.client_id)
        return final_response
    except Exception as e:
        error_message = f"Explanation generation failed: {str(e)}"
        await manager.send_personal_message(json.dumps({"type": "error", "message": error_message}), request.client_id)
        return final_verdict_data

@app.post("/api/feedback")
async def receive_feedback(feedback: FeedbackRequest):
    FEEDBACK_FILE = "data/feedback/user_feedback.csv"
    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
    true_label = (1 if feedback.is_correct else 0) if feedback.verdict in ["Phishing", "Suspicious"] else (0 if feedback.is_correct else 1)
    feedback_data = {'timestamp': datetime.now().isoformat(), 'url': feedback.url, 'original_verdict': feedback.verdict, 'user_feedback_is_correct': feedback.is_correct, 'true_label': true_label}
    file_exists = os.path.exists(FEEDBACK_FILE)
    with open(FEEDBACK_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=feedback_data.keys())
        if not file_exists: writer.writeheader()
        writer.writerow(feedback_data)
    return {"status": "success", "message": "Feedback received. Thank you!"}
