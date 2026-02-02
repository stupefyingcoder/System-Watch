"""
FastAPI Webhook Receiver for Spike + n8n
Works as a backend for your Streamlit dashboard
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import os
import uvicorn

app = FastAPI(title="Alert Webhook Receiver")

# =========================
# CONFIG & STORAGE
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
incidents_store: List[Dict] = []
MAX_INCIDENTS = 100

N8N_STORE_FILE = "n8n_alerts.json"


# =========================
# MODELS
# =========================

class IncidentWebhook(BaseModel):
    title: str
    priority: Optional[str] = "p3"
    severity: Optional[str] = "sev3"
    metadata: Optional[str] = None
    status: Optional[str] = "triggered"
    integration: Optional[str] = None
    escalation: Optional[str] = None


# =========================
# HEALTH CHECKS
# =========================

@app.get("/")
async def root():
    return {
        "status": "running",
        "service": "Alert Webhook Receiver",
        "incidents_count": len(incidents_store),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "incidents": len(incidents_store)}


# =========================
# 🔹 SPIKE WEBHOOK (EXISTING)
# =========================

@app.post("/webhook/spike")
async def receive_spike_webhook(request: Request):
    try:
        payload = await request.json()

        incident = {
            "id": f"inc_{datetime.now().timestamp()}",
            "title": payload.get("title", "Untitled Incident"),
            "priority": payload.get("priority", "p3"),
            "severity": payload.get("severity", "sev3"),
            "status": payload.get("status", "triggered"),
            "metadata": payload.get("metadata", ""),
            "created_at": datetime.now().isoformat(),
            "source": "spike_webhook"
        }

        incidents_store.insert(0, incident)

        if len(incidents_store) > MAX_INCIDENTS:
            incidents_store.pop()

        return {
            "status": "success",
            "message": "Spike incident received",
            "incident_id": incident["id"],
            "total_incidents": len(incidents_store)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid payload: {str(e)}")


# =========================
# 🔹 CUSTOM STRUCTURED WEBHOOK
# =========================

@app.post("/webhook/custom")
async def receive_custom_webhook(incident: IncidentWebhook):
    try:
        new_incident = {
            "id": f"inc_{datetime.now().timestamp()}",
            "title": incident.title,
            "priority": incident.priority,
            "severity": incident.severity,
            "status": incident.status,
            "metadata": incident.metadata or "",
            "created_at": datetime.now().isoformat(),
            "source": "custom_webhook"
        }

        incidents_store.insert(0, new_incident)

        if len(incidents_store) > MAX_INCIDENTS:
            incidents_store.pop()

        return {
            "status": "success",
            "message": "Custom incident received",
            "incident_id": new_incident["id"],
            "total_incidents": len(incidents_store)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing incident: {str(e)}")


# =========================
# 🔹 **NEW — n8n WEBHOOK (IMPORTANT)**
# =========================

@app.post("/webhook/n8n")
async def receive_n8n_webhook(request: Request):
    """
    Endpoint for n8n Webhook Node
    You should use THIS URL in n8n:
    POST /webhook/n8n
    """

    try:
        data = await request.json()

        # Create incident in same format as dashboard expects
        incident = {
            "id": f"inc_{datetime.now().timestamp()}",
            "title": data.get("title", "n8n Alert"),
            "priority": data.get("priority", "p3"),
            "severity": data.get("severity", "sev3"),
            "status": data.get("status", "triggered"),
            "metadata": json.dumps(data, indent=2),
            "created_at": datetime.now().isoformat(),
            "source": "n8n"
        }

        incidents_store.insert(0, incident)

        if len(incidents_store) > MAX_INCIDENTS:
            incidents_store.pop()

        # ALSO SAVE TO FILE FOR STREAMLIT (IMPORTANT)
        with open(N8N_STORE_FILE, "w") as f:
            json.dump(incidents_store, f, indent=2)

        return {
            "status": "received",
            "message": "n8n alert stored",
            "incident_id": incident["id"],
            "total_incidents": len(incidents_store)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid n8n payload: {str(e)}")


# =========================
# INCIDENT RETRIEVAL (FOR DASHBOARD)
# =========================

@app.get("/incidents")
async def get_incidents(status: Optional[str] = None, limit: int = 50):
    filtered = incidents_store

    if status:
        filtered = [i for i in incidents_store if i.get("status") == status]

    return {
        "incidents": filtered[:limit],
        "total": len(filtered),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/incidents/stats")
async def get_incident_stats():
    if not incidents_store:
        return {
            "total": 0,
            "by_priority": {},
            "by_severity": {},
            "by_status": {}
        }

    priority_counts = {}
    severity_counts = {}
    status_counts = {}

    for incident in incidents_store:
        priority = incident.get("priority", "unknown")
        severity = incident.get("severity", "unknown")
        status = incident.get("status", "unknown")

        priority_counts[priority] = priority_counts.get(priority, 0) + 1
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        status_counts[status] = status_counts.get(status, 0) + 1

    return {
        "total": len(incidents_store),
        "by_priority": priority_counts,
        "by_severity": severity_counts,
        "by_status": status_counts,
        "latest_incident": incidents_store[0] if incidents_store else None
    }


@app.delete("/incidents")
async def clear_incidents():
    global incidents_store
    count = len(incidents_store)
    incidents_store = []

    if os.path.exists(N8N_STORE_FILE):
        os.remove(N8N_STORE_FILE)

    return {
        "status": "success",
        "message": f"Cleared {count} incidents",
        "timestamp": datetime.now().isoformat()
    }


# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":
    port = int(os.getenv("FASTAPI_PORT", 8000))

    print(f"""
========================================
🚀 Alert Webhook Receiver Starting
========================================

Docs: http://localhost:{port}/docs
Health: http://localhost:{port}/health

Webhooks:
- POST /webhook/spike
- POST /webhook/custom
- POST /webhook/n8n   ✅ <-- USE THIS FOR n8n

========================================
""")

    uvicorn.run(app, host="0.0.0.0", port=port)
