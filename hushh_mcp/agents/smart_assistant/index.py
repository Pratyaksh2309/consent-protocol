# hushh_mcp/agents/smart_assistant/index.py

from typing import Dict, List, Optional
from hushh_mcp.consent.token import validate_token
from hushh_mcp.trust.link import create_trust_link, verify_trust_link, is_trusted_for_scope
from hushh_mcp.constants import ConsentScope
from hushh_mcp.types import UserID, AgentID, TrustLink

class SmartAssistantAgent:
    """Central AI assistant that can delegate tasks to other agents via TrustLinks"""
    
    def __init__(self, agent_id: str = "agent_smart_assistant"):
        self.agent_id = AgentID(agent_id)
        self.required_scope = ConsentScope.AGENT_IDENTITY_VERIFY
        self._trust_links: Dict[str, TrustLink] = {}
    
    def create_delegation_link(
        self, 
        user_id: UserID, 
        token_str: str, 
        target_agent: AgentID, 
        scope: ConsentScope
    ) -> TrustLink:
        """Create a TrustLink to delegate permissions to another agent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        if token.user_id != user_id:
            raise PermissionError("Token user ID mismatch")
        
        # Create TrustLink
        trust_link = create_trust_link(
            from_agent=self.agent_id,
            to_agent=target_agent,
            scope=scope,
            signed_by_user=user_id
        )
        
        # Store the trust link
        link_key = f"{self.agent_id}_{target_agent}_{scope.value}"
        self._trust_links[link_key] = trust_link
        
        print(f"TrustLink created: {self.agent_id} -> {target_agent} for scope {scope.value}")
        return trust_link
    
    def delegate_finance_analysis(self, user_id: UserID, token_str: str) -> Dict:
        """Delegate financial analysis to finance agent"""
        # Verify user consent
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        # Check if we have a trust link for finance operations
        finance_agent = AgentID("agent_finance_assistant")
        finance_scope = ConsentScope.VAULT_READ_FINANCE
        link_key = f"{self.agent_id}_{finance_agent}_{finance_scope.value}"
        
        if link_key not in self._trust_links:
            return {
                "error": "No delegation permission for finance operations",
                "suggestion": "Please create a TrustLink first using create_delegation_link()"
            }
        
        trust_link = self._trust_links[link_key]
        
        # Verify trust link is still valid
        if not verify_trust_link(trust_link):
            return {"error": "TrustLink expired or invalid"}
        
        # Simulate delegation to finance agent
        return {
            "status": "delegated",
            "target_agent": finance_agent,
            "scope": finance_scope.value,
            "message": "Financial analysis request delegated to finance assistant",
            "trust_link_signature": trust_link.signature[:16] + "..."
        }
    
    def delegate_health_insights(self, user_id: UserID, token_str: str) -> Dict:
        """Delegate health insights to health tracker agent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        # Check for health delegation trust link
        health_agent = AgentID("agent_health_tracker")
        health_scope = ConsentScope.CUSTOM_SESSION_WRITE
        link_key = f"{self.agent_id}_{health_agent}_{health_scope.value}"
        
        if link_key not in self._trust_links:
            return {
                "error": "No delegation permission for health operations",
                "suggestion": "Please create a TrustLink first using create_delegation_link()"
            }
        
        trust_link = self._trust_links[link_key]
        
        if not verify_trust_link(trust_link):
            return {"error": "TrustLink expired or invalid"}
        
        return {
            "status": "delegated",
            "target_agent": health_agent,
            "scope": health_scope.value,
            "message": "Health insights request delegated to health tracker",
            "trust_link_signature": trust_link.signature[:16] + "..."
        }
    
    def get_delegation_status(self, user_id: UserID, token_str: str) -> Dict:
        """Get status of all active delegations"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        active_links = []
        expired_links = []
        
        for link_key, trust_link in self._trust_links.items():
            if trust_link.signed_by_user == user_id:
                link_info = {
                    "from_agent": trust_link.from_agent,
                    "to_agent": trust_link.to_agent,
                    "scope": trust_link.scope,
                    "created_at": trust_link.created_at,
                    "expires_at": trust_link.expires_at
                }
                
                if verify_trust_link(trust_link):
                    active_links.append(link_info)
                else:
                    expired_links.append(link_info)
        
        return {
            "user_id": user_id,
            "active_delegations": active_links,
            "expired_delegations": expired_links,
            "total_active": len(active_links)
        }
    
    def revoke_delegation(self, user_id: UserID, token_str: str, target_agent: AgentID, scope: ConsentScope) -> bool:
        """Revoke a specific delegation"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        link_key = f"{self.agent_id}_{target_agent}_{scope.value}"
        
        if link_key in self._trust_links:
            trust_link = self._trust_links[link_key]
            if trust_link.signed_by_user == user_id:
                del self._trust_links[link_key]
                print(f"Delegation revoked: {self.agent_id} -> {target_agent} for {scope.value}")
                return True
        
        return False
    
    def get_available_agents(self) -> List[Dict]:
        """Get list of available agents for delegation"""
        return [
            {
                "agent_id": "agent_finance_assistant",
                "name": "Finance Assistant",
                "capabilities": ["spending_analysis", "budget_recommendations"],
                "required_scope": ConsentScope.VAULT_READ_FINANCE.value
            },
            {
                "agent_id": "agent_health_tracker", 
                "name": "Health Tracker",
                "capabilities": ["health_insights", "wellness_recommendations"],
                "required_scope": ConsentScope.CUSTOM_SESSION_WRITE.value
            },
            {
                "agent_id": "agent_shopper",
                "name": "Shopping Assistant", 
                "capabilities": ["deal_search", "price_comparison"],
                "required_scope": ConsentScope.VAULT_READ_EMAIL.value
            }
        ]