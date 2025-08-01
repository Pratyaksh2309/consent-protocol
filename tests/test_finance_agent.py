# tests/test_finance_agent.py

import pytest
from hushh_mcp.agents.finance_assistant.index import FinanceAssistantAgent
from hushh_mcp.consent.token import issue_token
from hushh_mcp.constants import ConsentScope

USER_ID = "user_test_finance"
AGENT_ID = "agent_finance_assistant"

def test_finance_agent_initialization():
    """Test finance agent initialization"""
    agent = FinanceAssistantAgent()
    assert agent.agent_id == "agent_finance_assistant"
    assert agent.required_scope == ConsentScope.VAULT_READ_FINANCE

def test_store_financial_data():
    """Test storing financial data with consent"""
    agent = FinanceAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.VAULT_READ_FINANCE)
    
    financial_data = {
        "monthly_income": 5000,
        "transactions": [
            {"type": "debit", "amount": 100, "category": "Food"},
            {"type": "debit", "amount": 50, "category": "Transport"}
        ]
    }
    
    result = agent.store_financial_data(USER_ID, token.token, financial_data)
    assert result is True

def test_store_financial_data_without_consent():
    """Test storing financial data without proper consent"""
    agent = FinanceAssistantAgent()
    # Wrong scope token
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.VAULT_READ_EMAIL)
    
    financial_data = {"monthly_income": 5000}
    
    with pytest.raises(PermissionError, match="Consent validation failed"):
        agent.store_financial_data(USER_ID, token.token, financial_data)

def test_spending_analysis():
    """Test spending analysis functionality"""
    agent = FinanceAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.VAULT_READ_FINANCE)
    
    # Store data first
    financial_data = {
        "monthly_income": 5000,
        "transactions": [
            {"type": "debit", "amount": 200, "category": "Food"},
            {"type": "debit", "amount": 100, "category": "Transport"},
            {"type": "debit", "amount": 300, "category": "Food"}
        ]
    }
    agent.store_financial_data(USER_ID, token.token, financial_data)
    
    # Get analysis
    analysis = agent.get_spending_analysis(USER_ID, token.token)
    
    assert "total_spending" in analysis
    assert "spending_by_category" in analysis
    assert analysis["total_spending"] == 600
    assert analysis["spending_by_category"]["Food"] == 500
    assert analysis["spending_by_category"]["Transport"] == 100

def test_budget_recommendations():
    """Test budget recommendations"""
    agent = FinanceAssistantAgent()
    token = issue_token(USER_ID, AGENT_ID, ConsentScope.VAULT_READ_FINANCE)
    
    # Store data with high food spending
    financial_data = {
        "monthly_income": 1000,
        "transactions": [
            {"type": "debit", "amount": 400, "category": "Food"},  # 40% of income
            {"type": "debit", "amount": 100, "category": "Transport"}
        ]
    }
    agent.store_financial_data(USER_ID, token.token, financial_data)
    
    recommendations = agent.get_budget_recommendations(USER_ID, token.token)
    
    assert isinstance(recommendations, list)
    assert len(recommendations) > 0
    # Should recommend reducing food expenses
    food_recommendation = any("food" in rec.lower() for rec in recommendations)
    assert food_recommendation

def test_user_id_mismatch():
    """Test user ID mismatch protection"""
    agent = FinanceAssistantAgent()
    token = issue_token("user_different", AGENT_ID, ConsentScope.VAULT_READ_FINANCE)
    
    with pytest.raises(PermissionError, match="Token user ID mismatch"):
        agent.store_financial_data(USER_ID, token.token, {"income": 1000})