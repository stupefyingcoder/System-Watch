# 🚨 Spike Dashboard with FastAPI Webhook Integration

A powerful real-time incident monitoring dashboard with:
- **FastAPI** backend for receiving webhook alerts
- **Streamlit** frontend for visualization
- **AI-powered analysis** using Claude
- **Real-time updates** with auto-refresh

## 🎯 Architecture

```
Spike.sh / Custom Alerts
         ↓
    [FastAPI Webhook Receiver] :8000
         ↓
    [In-Memory Storage]
         ↓
    [Streamlit Dashboard] :8501
         ↓
    [Claude AI Analysis]
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start Both Services

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Manual (if scripts don't work):**

Terminal 1 - Start FastAPI:
```bash
python api.py
```

Terminal 2 - Start Streamlit:
```bash
streamlit run app_with_api.py
```

### 3. Access the Dashboard

- **Streamlit UI**: http://localhost:8501
- **FastAPI Docs**: http://localhost:8000/docs
- **Webhook URL**: http://localhost:8000/webhook/spike

## 📡 Webhook Integration

### Send Alerts via HTTP POST

**Using curl:**
```bash
curl -X POST http://localhost:8000/webhook/spike \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Database Connection Pool Exhausted",
    "priority": "p1",
    "severity": "sev1",
    "metadata": "Production database at capacity",
    "status": "triggered"
  }'
```

**Using PowerShell:**
```powershell
$body = @{
    title = "High Memory Usage"
    priority = "p2"
    severity = "sev2"
    metadata = "Memory at 85%"
    status = "triggered"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/webhook/spike" `
  -Method POST `
  -Body $body `
  -ContentType "application/json"
```

**Using Python:**
```python
import requests

incident = {
    "title": "API Response Time Degraded",
    "priority": "p2",
    "severity": "sev2",
    "metadata": "Response time > 2s",
    "status": "triggered"
}

response = requests.post(
    "http://localhost:8000/webhook/spike",
    json=incident
)
print(response.json())
```

### Configure Spike.sh Webhook

1. Go to Spike.sh dashboard
2. Navigate to Settings → Integrations → Webhooks
3. Add webhook URL: `http://your-server:8000/webhook/spike`
4. Configure payload format to match above structure

## 🔧 API Endpoints

### FastAPI Backend (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/webhook/spike` | POST | Receive Spike webhooks |
| `/webhook/custom` | POST | Receive custom webhooks (validated) |
| `/incidents` | GET | Get all incidents |
| `/incidents/stats` | GET | Get incident statistics |
| `/incidents/mock` | POST | Create mock incident for testing |
| `/incidents` | DELETE | Clear all incidents |

**Example: Get Incidents**
```bash
curl http://localhost:8000/incidents?status=triggered&limit=10
```

**Example: Get Statistics**
```bash
curl http://localhost:8000/incidents/stats
```

**Example: Create Mock Incident**
```bash
curl -X POST http://localhost:8000/incidents/mock
```

## 🎨 Dashboard Features

### Main Dashboard
- **Real-time metrics**: Total incidents, P1/P2 counts, SEV1 counts
- **Auto-refresh**: Configurable refresh interval (3-30 seconds)
- **Status filtering**: View triggered, acknowledged, or resolved incidents
- **Source tracking**: See which incidents came from webhooks vs mock data

### AI Analysis Tabs
1. **AI Categorization**: Automatic grouping by type, severity, patterns
2. **AI Summary**: Executive summary with actionable insights
3. **Statistics**: Visual breakdown by priority, severity, status

### Test Features
- **Create Mock Incident**: Generate sample data for testing
- **Clear All Incidents**: Reset the dashboard
- **Live webhook URL**: Copy-paste ready for integrations

## 🔐 Environment Variables

Create `.env` file:

```env
# Optional - for real AI analysis (otherwise uses mock)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional - custom FastAPI URL
FASTAPI_URL=http://localhost:8000

# Optional - custom FastAPI port
FASTAPI_PORT=8000
```

## 🧪 Testing

### 1. Test Webhook Endpoint

```bash
# Create a test incident
curl -X POST http://localhost:8000/incidents/mock

# Verify it appears in dashboard
curl http://localhost:8000/incidents
```

### 2. Test from Streamlit UI

1. Open http://localhost:8501
2. Click "Create Mock Incident" in sidebar
3. Watch it appear in real-time

### 3. Test Auto-Refresh

1. Enable "Auto-refresh" checkbox
2. Adjust refresh interval
3. Send webhook → See instant update

## 📊 Data Storage

**Current Implementation**: In-memory storage (fast, simple, resets on restart)
- Stores up to 100 incidents
- Perfect for demos and testing

**Production Upgrade Options**:
- Redis for distributed caching
- PostgreSQL for persistent storage
- MongoDB for flexible schema

To upgrade, modify `api.py`:
```python
# Replace global incidents_store with:
# - Redis: redis_client.lpush("incidents", json.dumps(incident))
# - PostgreSQL: db.session.add(incident)
# - MongoDB: collection.insert_one(incident)
```

## 🌐 Deployment

### Local Network Access

Make accessible to other devices on your network:

**FastAPI:**
```python
# In api.py, change:
uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Streamlit:**
```bash
streamlit run app_with_api.py --server.address=0.0.0.0
```

Access via: `http://YOUR_LOCAL_IP:8501`

### Production Deployment

**Option 1: Docker**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000 8501
CMD ["python", "api.py"]
```

**Option 2: Cloud Platforms**
- Deploy FastAPI to: Railway, Render, Fly.io
- Deploy Streamlit to: Streamlit Cloud, Heroku
- Update `FASTAPI_URL` in Streamlit app to point to deployed FastAPI

## 🎯 Use Cases

1. **Real-time Monitoring**: Dashboard for NOC/SRE teams
2. **Webhook Testing**: Validate webhook integrations
3. **Incident Aggregation**: Collect alerts from multiple sources
4. **AI Analysis**: Pattern detection and trend analysis
5. **Demo/Training**: Teach incident response workflows

## 🛠️ Troubleshooting

**FastAPI won't start:**
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process using port
taskkill /PID <PID> /F

# Or use different port
set FASTAPI_PORT=8001
python api.py
```

**Streamlit can't connect to FastAPI:**
```bash
# Verify FastAPI is running
curl http://localhost:8000/health

# Check firewall settings
# Set correct URL in Streamlit
set FASTAPI_URL=http://localhost:8000
```

**No incidents showing:**
```bash
# Create test incident
curl -X POST http://localhost:8000/incidents/mock

# Or use Streamlit "Create Mock Incident" button
```

## 📚 Advanced Usage

### Custom Webhook Validation

Edit `api.py` to add authentication:

```python
from fastapi import Header, HTTPException

@app.post("/webhook/spike")
async def receive_spike_webhook(
    request: Request,
    x_webhook_token: str = Header(None)
):
    if x_webhook_token != os.getenv("WEBHOOK_SECRET"):
        raise HTTPException(401, "Invalid webhook token")
    # ... rest of code
```

### Add More Incident Fields

Extend the `IncidentWebhook` model in `api.py`:

```python
class IncidentWebhook(BaseModel):
    title: str
    priority: Optional[str] = "p3"
    severity: Optional[str] = "sev3"
    metadata: Optional[str] = None
    status: Optional[str] = "triggered"
    # Add custom fields:
    service: Optional[str] = None
    team: Optional[str] = None
    tags: Optional[List[str]] = []
```

### Integration Examples

**n8n Workflow:**
```json
{
  "nodes": [
    {
      "type": "HTTP Request",
      "method": "POST",
      "url": "http://localhost:8000/webhook/spike",
      "body": {
        "title": "{{$json.title}}",
        "priority": "{{$json.priority}}",
        "severity": "{{$json.severity}}"
      }
    }
  ]
}
```

**Zapier Integration:**
1. Trigger: Any app (Gmail, Slack, etc.)
2. Action: Webhooks by Zapier → POST
3. URL: `http://your-server:8000/webhook/spike`
4. Payload: Map fields to incident structure

## 📝 License

MIT License - feel free to use and modify

## 🤝 Contributing

Contributions welcome! Please submit PRs or open issues.

---

Built with ❤️ using FastAPI, Streamlit, and Claude AI
