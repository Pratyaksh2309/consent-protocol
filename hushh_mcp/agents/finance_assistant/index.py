# hushh_mcp/agents/finance_assistant/index.py

import json
import time
from typing import List, Dict, Optional
from hushh_mcp.consent.token import validate_token
from hushh_mcp.vault.encrypt import encrypt_data, decrypt_data
from hushh_mcp.constants import ConsentScope
from hushh_mcp.types import UserID, VaultRecord, VaultKey, EncryptedPayload
from hushh_mcp.config import VAULT_ENCRYPTION_KEY

class FinanceAssistantAgent:
    """AI agent for personal finance management with consent-based access"""
    
    def __init__(self, agent_id: str = "agent_finance_assistant"):
        self.agent_id = agent_id
        self.required_scope = ConsentScope.VAULT_READ_FINANCE
        self._vault_storage: Dict[str, VaultRecord] = {}
    
    def store_financial_data(self, user_id: UserID, token_str: str, financial_data: Dict) -> bool:
        """Store encrypted financial data with user consent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        if token.user_id != user_id:
            raise PermissionError("Token user ID mismatch")
        
        # Encrypt the financial data
        data_json = json.dumps(financial_data)
        encrypted_payload = encrypt_data(data_json, VAULT_ENCRYPTION_KEY)
        
        # Create vault record
        vault_key = VaultKey(user_id=user_id, scope=self.required_scope)
        vault_record = VaultRecord(
            key=vault_key,
            data=encrypted_payload,
            agent_id=self.agent_id,
            created_at=int(time.time() * 1000),
            metadata={"data_type": "financial_profile", "version": "1.0"}
        )
        
        # Store in vault
        storage_key = f"{user_id}_{self.required_scope.value}"
        self._vault_storage[storage_key] = vault_record
        
        print(f"Financial data stored for user {user_id}")
        return True
    
    def get_spending_analysis(self, user_id: UserID, token_str: str) -> Dict:
        """Analyze spending patterns with user consent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        if token.user_id != user_id:
            raise PermissionError("Token user ID mismatch")
        
        # Retrieve and decrypt financial data
        storage_key = f"{user_id}_{self.required_scope.value}"
        if storage_key not in self._vault_storage:
            return {"error": "No financial data found"}
        
        vault_record = self._vault_storage[storage_key]
        decrypted_data = decrypt_data(vault_record.data, VAULT_ENCRYPTION_KEY)
        financial_data = json.loads(decrypted_data)
        
        # Perform analysis
        analysis = self._analyze_spending(financial_data)
        
        print(f"Spending analysis generated for user {user_id}")
        return analysis
    
    def get_budget_recommendations(self, user_id: UserID, token_str: str) -> List[str]:
        """Generate budget recommendations with user consent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        # Retrieve financial data
        storage_key = f"{user_id}_{self.required_scope.value}"
        if storage_key not in self._vault_storage:
            return ["Please add your financial data first"]
        
        vault_record = self._vault_storage[storage_key]
        decrypted_data = decrypt_data(vault_record.data, VAULT_ENCRYPTION_KEY)
        financial_data = json.loads(decrypted_data)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(financial_data)
        
        print(f"Budget recommendations generated for user {user_id}")
        return recommendations
    
    def _analyze_spending(self, financial_data: Dict) -> Dict:
        """Internal method to analyze spending patterns"""
        transactions = financial_data.get("transactions", [])
        
        if not transactions:
            return {"message": "No transactions to analyze"}
        
        # Calculate spending by category
        category_spending = {}
        total_spending = 0
        
        for transaction in transactions:
            category = transaction.get("category", "Other")
            amount = abs(float(transaction.get("amount", 0)))
            
            if transaction.get("type") == "debit":
                category_spending[category] = category_spending.get(category, 0) + amount
                total_spending += amount
        
        # Calculate percentages
        category_percentages = {}
        for category, amount in category_spending.items():
            category_percentages[category] = round((amount / total_spending) * 100, 2) if total_spending > 0 else 0
        
        return {
            "total_spending": total_spending,
            "spending_by_category": category_spending,
            "category_percentages": category_percentages,
            "analysis_date": int(time.time() * 1000)
        }
    
    def _generate_recommendations(self, financial_data: Dict) -> List[str]:
        """Internal method to generate budget recommendations"""
        analysis = self._analyze_spending(financial_data)
        recommendations = []
        
        if "category_percentages" in analysis:
            percentages = analysis["category_percentages"]
            
            # High spending categories
            if percentages.get("Food", 0) > 30:
                recommendations.append("Consider meal planning to reduce food expenses (currently >30% of spending)")
            
            if percentages.get("Entertainment", 0) > 15:
                recommendations.append("Look for free entertainment options (currently >15% of spending)")
            
            if percentages.get("Shopping", 0) > 20:
                recommendations.append("Try the 24-hour rule before non-essential purchases")
            
            # Savings recommendations
            income = financial_data.get("monthly_income", 0)
            if income > 0:
                savings_rate = (income - analysis.get("total_spending", 0)) / income * 100
                if savings_rate < 20:
                    recommendations.append("Aim to save at least 20% of your income")
        
        if not recommendations:
            recommendations.append("Your spending looks balanced! Keep up the good work.")
        
        return recommendations