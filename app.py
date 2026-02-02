"""
Spike Dashboard with AI-Based Alert Analysis
A Streamlit dashboard that fetches incidents from Spike.sh API and provides AI-powered analysis
 
DEMO MODE: Using mock data for UI testing
"""
 
import os
import streamlit as st
import requests
from datetime import datetime
from typing import Dict, List, Optional
import json
from dotenv import load_dotenv
load_dotenv()
 
 
# Page config
st.set_page_config(
    page_title="Spike Dashboard - AI Alert Analysis",
    page_icon="🚨",
    layout="wide"
)
 
# API Configuration
SPIKE_API_KEY = os.getenv("SPIKE_API_KEY")
SPIKE_TEAM_ID = os.getenv("SPIKE_TEAM_ID")
SPIKE_BASE_URL = "https://api.spike.sh"
 
# AI Model - using Claude via Anthropic API
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
 
 
def check_env_vars():
    """Validate required environment variables"""
    missing = []
    if not SPIKE_API_KEY:
        missing.append("SPIKE_API_KEY")
    if not SPIKE_TEAM_ID:
        missing.append("SPIKE_TEAM_ID")
    if not ANTHROPIC_API_KEY:
        missing.append("ANTHROPIC_API_KEY")
   
    if missing:
        st.error(f"❌ Missing environment variables: {', '.join(missing)}")
        st.info("Please set these in your .env file or environment")
        st.stop()

 
def fetch_spike_incidents(status: str = "triggered"):
    url = f"{SPIKE_BASE_URL}/incidents"
 
    headers = {
        "x-api-key": SPIKE_API_KEY,
        "x-team-id": SPIKE_TEAM_ID,
        "Accept": "*/*"
    }
 
    try:
        response = requests.get(url, headers=headers, timeout=10)
 
        if response.status_code != 200:
            st.error(f"Spike API error: {response.status_code}")
            return []
 
        data = response.json()
        return data.get("data", [])
 
    except Exception as e:
        st.error(f"Error fetching incidents: {e}")
        return []
 
 
def create_test_incident() -> bool:
    """MOCK - Just show success message"""
    return True
 
 
def analyze_with_ai(incidents: List[Dict], analysis_type: str) -> str:
    """
    MOCK VERSION - Returns fake AI analysis
    """
    if analysis_type == "categorize":
        return """
## 🤖 AI Categorization (MOCK DATA)
 
### Issue Type Distribution:
- **Database Issues**: 1 incident (20%)
- **Performance Issues**: 2 incidents (40%)
- **Infrastructure**: 2 incidents (40%)
 
### Severity Distribution:
- **SEV1 (Critical)**: 1 incident - requires immediate action
- **SEV2 (High)**: 2 incidents - needs attention within hours
- **SEV3 (Medium)**: 2 incidents - can be scheduled
 
### Common Patterns:
- Resource exhaustion across 3 incidents
- All production systems affected
- No network-layer issues detected
 
### Actionable Insights:
⚠️ **URGENT**: Database connection pool needs immediate scaling
📊 Monitor memory usage trends
🔧 Implement automated disk cleanup
        """
    else:  # summarize
        return """
## 📋 Executive Summary (MOCK DATA)
 
### Overview
Currently tracking 5 active incidents with 1 critical issue requiring immediate attention.
 
### Key Incidents:
1. 🔴 **Database Connection Pool Exhausted** (P1/SEV1)
   - Impact: Service degradation
   - Action: Scale connection pool immediately
 
2. 🟠 **API Response Time Degradation** (P2/SEV2)
   - Impact: User experience affected
   - Action: Profile and optimize
 
### Recommendations:
- Address P1 issue within 1 hour
- Review resource allocation
- Set up automated monitoring
        """
 
 
def display_incident_card(incident: Dict):
    """Display a single incident as a card"""
    priority = incident.get("priority", "unknown")
    severity = incident.get("severity", "unknown")
    title = incident.get("title", "Untitled Incident")
   
    # Color coding based on priority
    priority_colors = {
        "p1": "🔴",
        "p2": "🟠",
        "p3": "🟡",
        "p4": "🟢",
        "p5": "⚪"
    }
   
    icon = priority_colors.get(priority, "⚫")
   
    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])
       
        with col1:
            st.markdown(f"### {icon} {title}")
       
        with col2:
            st.metric("Priority", priority.upper())
       
        with col3:
            st.metric("Severity", severity.upper())
       
        # Additional details
        if incident.get("metadata"):
            st.text(f"Details: {incident['metadata']}")
       
        st.divider()
 
 
def main():
    """Main dashboard application"""
   
    # Check environment variables
    check_env_vars()
   
    # Show demo mode banner
    #st.info("🧪 **DEMO MODE**: Using mock data. Configure API keys in .env to use real Spike API")
   
    # Header
    st.title("🚨 Spike Dashboard - AI Alert Analysis")
    st.markdown("**Real-time incident monitoring with AI-powered insights**")
   
    # Sidebar controls
    with st.sidebar:
        st.header("⚙️ Controls")
       
        incident_status = st.selectbox(
            "Incident Status",
            ["triggered", "acknowledged", "resolved"],
            index=0
        )
       
        auto_refresh = st.checkbox("Auto-refresh (30s)", value=False)
       
        st.divider()
       
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
       
        st.divider()
       
        st.subheader("🧪 Test Actions")
        if st.button("Create Test Incident", use_container_width=True):
            with st.spinner("Creating test incident..."):
                if create_test_incident():
                    st.success("✅ Test incident created!")
                    st.info("Refresh the dashboard to see it")
                else:
                    st.error("Failed to create test incident")
   
    # Auto-refresh
    if auto_refresh:
        st.rerun()
   
    # Fetch incidents
    with st.spinner(f"Fetching {incident_status} incidents..."):
        incidents = fetch_spike_incidents(incident_status)
   
    if incidents is None:
        st.error("Failed to fetch incidents from Spike API")
        st.info("Check your API credentials and try again")
        return
   
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
   
    with col1:
        st.metric("Total Incidents", len(incidents))
   
    with col2:
        critical = sum(1 for i in incidents if i.get("priority") == "p1")
        st.metric("Critical (P1)", critical)
   
    with col3:
        high = sum(1 for i in incidents if i.get("priority") == "p2")
        st.metric("High (P2)", high)
   
    with col4:
        sev1 = sum(1 for i in incidents if i.get("severity") == "sev1")
        st.metric("Severity 1", sev1)
   
    st.divider()
   
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["📊 Incidents", "🤖 AI Categorization", "📝 AI Summary"])
   
    with tab1:
        st.subheader(f"Current {incident_status.title()} Incidents")
       
        if not incidents:
            st.info(f"No {incident_status} incidents found")
        else:
            for incident in incidents:
                display_incident_card(incident)
   
    with tab2:
        st.subheader("🤖 AI-Powered Alert Categorization")
       
        if not incidents:
            st.info("No incidents to categorize")
        else:
            if st.button("🧠 Analyze & Categorize Incidents", use_container_width=True):
                with st.spinner("AI is analyzing incidents..."):
                    analysis = analyze_with_ai(incidents, "categorize")
                    st.markdown(analysis)
   
    with tab3:
        st.subheader("📝 AI-Powered Incident Summary")
       
        if not incidents:
            st.info("No incidents to summarize")
        else:
            if st.button("📋 Generate Summary", use_container_width=True):
                with st.spinner("AI is generating summary..."):
                    summary = analyze_with_ai(incidents, "summarize")
                    st.markdown(summary)
   
    # Footer
    st.divider()
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
 
 
if __name__ == "__main__":
    main()
 