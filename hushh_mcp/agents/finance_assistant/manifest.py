# hushh_mcp/agents/finance_assistant/manifest.py

from hushh_mcp.constants import ConsentScope

AGENT_MANIFEST = {
    "agent_id": "agent_finance_assistant",
    "name": "Personal Finance Assistant",
    "description": "AI agent for analyzing spending patterns and providing budget recommendations",
    "version": "1.0.0",
    "required_scopes": [
        ConsentScope.VAULT_READ_FINANCE.value
    ],
    "capabilities": [
        "store_financial_data",
        "get_spending_analysis", 
        "get_budget_recommendations"
    ],
    "data_types": [
        "transactions",
        "monthly_income",
        "financial_goals"
    ],
    "privacy_policy": "All financial data is encrypted using AES-256-GCM and only accessed with explicit user consent",
    "author": "Hushh Hackathon Team",
    "contact": "team@hushh.ai"
}