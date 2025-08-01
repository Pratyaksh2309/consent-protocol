# demo.py - Comprehensive demo of the Hushh PDA Hackathon implementation

import json
from hushh_mcp.auth.simple_auth import SimpleAuth
from hushh_mcp.consent.token import issue_token
from hushh_mcp.constants import ConsentScope
from hushh_mcp.agents.finance_assistant.index import FinanceAssistantAgent
from hushh_mcp.agents.health_tracker.index import HealthTrackerAgent
from hushh_mcp.agents.smart_assistant.index import SmartAssistantAgent
from hushh_mcp.agents.shopping import HushhShoppingAgent

def demo_authentication():
    """Demo the authentication system"""
    print("=== AUTHENTICATION DEMO ===")
    
    # Register a user
    try:
        user_id = SimpleAuth.register_user(
            email="demo@hushh.ai",
            password="secure123",
            name="Demo User"
        )
        print(f"User registered: {user_id}")
    except ValueError as e:
        print(f"User already exists: {e}")
        # Get existing user info
        success, session_token, user_id = SimpleAuth.login("demo@hushh.ai", "secure123")
        if success:
            print(f"Existing user logged in: {user_id}")
    
    # Login
    success, session_token, user_id = SimpleAuth.login("demo@hushh.ai", "secure123")
    if success:
        print(f"Login successful. Session: {session_token[:16]}...")
        
        # Validate session
        valid, validated_user_id = SimpleAuth.validate_session(session_token)
        print(f"Session valid: {valid}, User: {validated_user_id}")
        
        return user_id, session_token
    else:
        print("Login failed")
        return None, None

def demo_consent_tokens(user_id):
    """Demo consent token issuance and validation"""
    print("\n=== CONSENT TOKENS DEMO ===")
    
    # Issue tokens for different scopes
    finance_token = issue_token(user_id, "agent_finance_assistant", ConsentScope.VAULT_READ_FINANCE)
    health_token = issue_token(user_id, "agent_health_tracker", ConsentScope.CUSTOM_SESSION_WRITE)
    shopping_token = issue_token(user_id, "agent_shopper", ConsentScope.VAULT_READ_EMAIL)
    assistant_token = issue_token(user_id, "agent_smart_assistant", ConsentScope.AGENT_IDENTITY_VERIFY)
    
    print(f"Finance token: {finance_token.token[:32]}...")
    print(f"Health token: {health_token.token[:32]}...")
    print(f"Shopping token: {shopping_token.token[:32]}...")
    print(f"Assistant token: {assistant_token.token[:32]}...")
    
    return {
        "finance": finance_token.token,
        "health": health_token.token,
        "shopping": shopping_token.token,
        "assistant": assistant_token.token
    }

def demo_finance_agent(user_id, token):
    """Demo the finance assistant agent"""
    print("\n=== FINANCE AGENT DEMO ===")
    
    finance_agent = FinanceAssistantAgent()
    
    # Sample financial data
    financial_data = {
        "monthly_income": 5000,
        "transactions": [
            {"type": "debit", "amount": 1200, "category": "Rent", "date": "2024-01-01"},
            {"type": "debit", "amount": 400, "category": "Food", "date": "2024-01-02"},
            {"type": "debit", "amount": 200, "category": "Entertainment", "date": "2024-01-03"},
            {"type": "debit", "amount": 300, "category": "Shopping", "date": "2024-01-04"},
            {"type": "debit", "amount": 150, "category": "Transportation", "date": "2024-01-05"}
        ]
    }
    
    # Store financial data
    finance_agent.store_financial_data(user_id, token, financial_data)
    
    # Get spending analysis
    analysis = finance_agent.get_spending_analysis(user_id, token)
    print(f"Spending Analysis: {json.dumps(analysis, indent=2)}")
    
    # Get budget recommendations
    recommendations = finance_agent.get_budget_recommendations(user_id, token)
    print("Budget Recommendations:")
    for rec in recommendations:
        print(f"  - {rec}")

def demo_health_agent(user_id, token):
    """Demo the health tracker agent"""
    print("\n=== HEALTH AGENT DEMO ===")
    
    health_agent = HealthTrackerAgent()
    
    # Log some health data
    health_data_entries = [
        {"sleep_hours": 7.5, "exercise_minutes": 45, "water_glasses": 8, "stress_level": 3},
        {"sleep_hours": 6.0, "exercise_minutes": 30, "water_glasses": 6, "stress_level": 7},
        {"sleep_hours": 8.0, "exercise_minutes": 60, "water_glasses": 10, "stress_level": 2}
    ]
    
    for entry in health_data_entries:
        health_agent.log_health_data(user_id, token, entry)
    
    # Get health insights
    insights = health_agent.get_health_insights(user_id, token)
    print(f"Health Insights: {json.dumps(insights, indent=2)}")
    
    # Get wellness recommendations
    recommendations = health_agent.get_wellness_recommendations(user_id, token)
    print("Wellness Recommendations:")
    for rec in recommendations:
        print(f"  - {rec}")

def demo_shopping_agent(user_id, token):
    """Demo the shopping agent"""
    print("\n=== SHOPPING AGENT DEMO ===")
    
    shopping_agent = HushhShoppingAgent()
    
    # Search for deals
    deals = shopping_agent.search_deals(user_id, token)
    print("Personalized Deals:")
    for deal in deals:
        print(f"  - {deal}")

def demo_smart_assistant(user_id, tokens):
    """Demo the smart assistant with TrustLinks"""
    print("\n=== SMART ASSISTANT DEMO ===")
    
    assistant = SmartAssistantAgent()
    
    # Show available agents
    agents = assistant.get_available_agents()
    print("Available Agents:")
    for agent in agents:
        print(f"  - {agent['name']} ({agent['agent_id']})")
    
    # Create delegation links
    print("\nCreating TrustLinks...")
    
    finance_link = assistant.create_delegation_link(
        user_id, 
        tokens["assistant"], 
        "agent_finance_assistant", 
        ConsentScope.VAULT_READ_FINANCE
    )
    
    health_link = assistant.create_delegation_link(
        user_id,
        tokens["assistant"],
        "agent_health_tracker", 
        ConsentScope.CUSTOM_SESSION_WRITE
    )
    
    # Test delegation
    print("\nTesting Delegations...")
    
    finance_result = assistant.delegate_finance_analysis(user_id, tokens["assistant"])
    print(f"Finance Delegation: {json.dumps(finance_result, indent=2)}")
    
    health_result = assistant.delegate_health_insights(user_id, tokens["assistant"])
    print(f"Health Delegation: {json.dumps(health_result, indent=2)}")
    
    # Check delegation status
    status = assistant.get_delegation_status(user_id, tokens["assistant"])
    print(f"\nDelegation Status: {json.dumps(status, indent=2)}")

def main():
    """Run the complete demo"""
    print("=== HUSHH PDA HACKATHON DEMO ===")
    print("Demonstrating consent-based AI agents with encrypted data storage\n")
    
    # 1. Authentication
    user_id, session_token = demo_authentication()
    if not user_id:
        print("Demo failed - authentication required")
        return
    
    # 2. Consent Tokens
    tokens = demo_consent_tokens(user_id)
    
    # 3. Individual Agents
    demo_finance_agent(user_id, tokens["finance"])
    demo_health_agent(user_id, tokens["health"])
    demo_shopping_agent(user_id, tokens["shopping"])
    
    # 4. Smart Assistant with TrustLinks
    demo_smart_assistant(user_id, tokens)
    
    print("\n=== DEMO COMPLETED ===")
    print("All agents successfully demonstrated consent-based access control!")
    print("Data encrypted with AES-256-GCM")
    print("Consent verified with HMAC-SHA256 signed tokens")
    print("Agent delegation secured with cryptographic TrustLinks")

if __name__ == "__main__":
    main()