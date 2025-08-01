# hushh_mcp/agents/health_tracker/manifest.py

from hushh_mcp.constants import ConsentScope

AGENT_MANIFEST = {
    "agent_id": "agent_health_tracker",
    "name": "Health & Wellness Tracker",
    "description": "AI agent for tracking health metrics and providing wellness insights",
    "version": "1.0.0",
    "required_scopes": [
        ConsentScope.CUSTOM_SESSION_WRITE.value
    ],
    "capabilities": [
        "log_health_data",
        "get_health_insights",
        "get_wellness_recommendations"
    ],
    "data_types": [
        "sleep_hours",
        "exercise_minutes", 
        "water_glasses",
        "stress_level",
        "weight",
        "heart_rate"
    ],
    "privacy_policy": "All health data is encrypted and only accessed with explicit user consent. Data is never shared with third parties.",
    "author": "Hushh Hackathon Team",
    "contact": "team@hushh.ai"
}