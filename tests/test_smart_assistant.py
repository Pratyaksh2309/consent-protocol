# tests/test_smart_assistant.py

import pytest
from hushh_mcp.agents.smart_assistant.index import SmartAssistantAgent
from hushh_mcp.consent.token import issue_token
from hushh_mcp.constants import ConsentScope
from hushh_mcp.types import AgentID

USER_ID = "user_test_assistant"
AGENT_ID = "agent_smart_assistant"

def test_smart_assistant_initialization():
    """Test smart assistant initialization"""
    assistant = SmartAssistantAgent()
    assert assistant.agent_id == "agent_smart_assistant"
    assert assistant.required_scope == ConsentScope.AGENT_IDENTITY_VERIFY

def test_create_delegation_link():
    """Test creating delegation links"""
    assistant = SmartAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.AGENT_IDENTITY_VERIFY)
    
    trust_link = assistant.create_delegation_link(
        USER_ID,
        token.token,
        AgentID("agent_finance_assistant"),
        ConsentScope.VAULT_READ_FINANCE
    )
    
    assert trust_link.from_agent == assistant.agent_id
    assert trust_link.to_agent == "agent_finance_assistant"
    assert trust_link.scope == ConsentScope.VAULT_READ_FINANCE
    assert trust_link.signed_by_user == USER_ID

def test_delegation_without_trust_link():
    """Test delegation without proper trust link"""
    assistant = SmartAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.AGENT_IDENTITY_VERIFY)
    
    # Try to delegate without creating trust link first
    result = assistant.delegate_finance_analysis(USER_ID, token.token)
    
    assert "error" in result
    assert "No delegation permission" in result["error"]

def test_successful_delegation():
    """Test successful delegation with trust link"""
    assistant = SmartAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.AGENT_IDENTITY_VERIFY)
    
    # Create trust link first
    assistant.create_delegation_link(
        USER_ID,
        token.token,
        AgentID("agent_finance_assistant"),
        ConsentScope.VAULT_READ_FINANCE
    )
    
    # Now delegate
    result = assistant.delegate_finance_analysis(USER_ID, token.token)
    
    assert result["status"] == "delegated"
    assert result["target_agent"] == "agent_finance_assistant"
    assert "trust_link_signature" in result

def test_delegation_status():
    """Test getting delegation status"""
    assistant = SmartAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.AGENT_IDENTITY_VERIFY)
    
    # Create multiple trust links
    assistant.create_delegation_link(
        USER_ID, token.token, AgentID("agent_finance_assistant"), ConsentScope.VAULT_READ_FINANCE
    )
    assistant.create_delegation_link(
        USER_ID, token.token, AgentID("agent_health_tracker"), ConsentScope.CUSTOM_SESSION_WRITE
    )
    
    status = assistant.get_delegation_status(USER_ID, token.token)
    
    assert status["user_id"] == USER_ID
    assert status["total_active"] == 2
    assert len(status["active_delegations"]) == 2

def test_revoke_delegation():
    """Test revoking delegation"""
    assistant = SmartAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.AGENT_IDENTITY_VERIFY)
    
    # Create trust link
    assistant.create_delegation_link(
        USER_ID, token.token, AgentID("agent_finance_assistant"), ConsentScope.VAULT_READ_FINANCE
    )
    
    # Revoke it
    revoked = assistant.revoke_delegation(
        USER_ID, token.token, AgentID("agent_finance_assistant"), ConsentScope.VAULT_READ_FINANCE
    )
    
    assert revoked is True
    
    # Verify delegation no longer works
    result = assistant.delegate_finance_analysis(USER_ID, token.token)
    assert "error" in result

def test_get_available_agents():
    """Test getting available agents"""
    assistant = SmartAssistantAgent()
    agents = assistant.get_available_agents()
    
    assert isinstance(agents, list)
    assert len(agents) > 0
    
    # Check structure
    for agent in agents:
        assert "agent_id" in agent
        assert "name" in agent
        assert "capabilities" in agent
        assert "required_scope" in agent

def test_invalid_consent_token():
    """Test operations with invalid consent token"""
    assistant = SmartAssistantAgent()
    
    with pytest.raises(PermissionError, match="Consent validation failed"):
        assistant.create_delegation_link(
            USER_ID, "invalid_token", AgentID("agent_finance_assistant"), ConsentScope.VAULT_READ_FINANCE
        )