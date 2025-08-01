# hushh_mcp/agents/smart_assistant/manifest.py

from hushh_mcp.constants import ConsentScope

AGENT_MANIFEST = {
    "agent_id": "agent_smart_assistant",
    "name": "Smart Assistant",
    "description": "Central AI assistant that delegates tasks to specialized agents via TrustLinks",
    "version": "1.0.0",
    "required_scopes": [
        ConsentScope.AGENT_IDENTITY_VERIFY.value
    ],
    "capabilities": [
        "create_delegation_link",
        "delegate_finance_analysis",
        "delegate_health_insights", 
        "get_delegation_status",
        "revoke_delegation",
        "get_available_agents"
    ],
    "delegation_targets": [
        "agent_finance_assistant",
        "agent_health_tracker",
        "agent_shopper"
    ],
    "privacy_policy": "Acts as a trusted intermediary for agent delegation. All operations require explicit user consent and use cryptographically signed TrustLinks.",
    "author": "Hushh Hackathon Team",
    "contact": "team@hushh.ai"
}