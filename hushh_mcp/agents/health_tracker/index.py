# hushh_mcp/agents/health_tracker/index.py

import json
import time
from typing import List, Dict, Optional
from hushh_mcp.consent.token import validate_token
from hushh_mcp.vault.encrypt import encrypt_data, decrypt_data
from hushh_mcp.constants import ConsentScope
from hushh_mcp.types import UserID, VaultRecord, VaultKey
from hushh_mcp.config import VAULT_ENCRYPTION_KEY

class HealthTrackerAgent:
    """AI agent for health data tracking and wellness insights"""
    
    def __init__(self, agent_id: str = "agent_health_tracker"):
        self.agent_id = agent_id
        self.required_scope = ConsentScope.CUSTOM_SESSION_WRITE  # Using custom scope for health data
        self._vault_storage: Dict[str, VaultRecord] = {}
    
    def log_health_data(self, user_id: UserID, token_str: str, health_data: Dict) -> bool:
        """Log health metrics with user consent"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        if token.user_id != user_id:
            raise PermissionError("Token user ID mismatch")
        
        # Add timestamp to health data
        health_data["logged_at"] = int(time.time() * 1000)
        
        # Encrypt the health data
        data_json = json.dumps(health_data)
        encrypted_payload = encrypt_data(data_json, VAULT_ENCRYPTION_KEY)
        
        # Create vault record
        vault_key = VaultKey(user_id=user_id, scope=self.required_scope)
        vault_record = VaultRecord(
            key=vault_key,
            data=encrypted_payload,
            agent_id=self.agent_id,
            created_at=int(time.time() * 1000),
            metadata={"data_type": "health_metrics", "version": "1.0"}
        )
        
        # Store in vault (append to existing data)
        storage_key = f"{user_id}_{self.required_scope.value}"
        if storage_key in self._vault_storage:
            # Retrieve existing data and append
            existing_record = self._vault_storage[storage_key]
            existing_data = decrypt_data(existing_record.data, VAULT_ENCRYPTION_KEY)
            existing_logs = json.loads(existing_data)
            
            if "health_logs" not in existing_logs:
                existing_logs["health_logs"] = []
            
            existing_logs["health_logs"].append(health_data)
            
            # Re-encrypt and store
            updated_json = json.dumps(existing_logs)
            encrypted_payload = encrypt_data(updated_json, VAULT_ENCRYPTION_KEY)
            vault_record.data = encrypted_payload
            vault_record.updated_at = int(time.time() * 1000)
        else:
            # First time logging
            initial_data = {"health_logs": [health_data]}
            data_json = json.dumps(initial_data)
            encrypted_payload = encrypt_data(data_json, VAULT_ENCRYPTION_KEY)
            vault_record.data = encrypted_payload
        
        self._vault_storage[storage_key] = vault_record
        
        print(f"Health data logged for user {user_id}")
        return True
    
    def get_health_insights(self, user_id: UserID, token_str: str) -> Dict:
        """Generate health insights from logged data"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        if token.user_id != user_id:
            raise PermissionError("Token user ID mismatch")
        
        # Retrieve health data
        storage_key = f"{user_id}_{self.required_scope.value}"
        if storage_key not in self._vault_storage:
            return {"message": "No health data found. Start logging your metrics!"}
        
        vault_record = self._vault_storage[storage_key]
        decrypted_data = decrypt_data(vault_record.data, VAULT_ENCRYPTION_KEY)
        health_data = json.loads(decrypted_data)
        
        # Generate insights
        insights = self._analyze_health_trends(health_data.get("health_logs", []))
        
        print(f"Health insights generated for user {user_id}")
        return insights
    
    def get_wellness_recommendations(self, user_id: UserID, token_str: str) -> List[str]:
        """Get personalized wellness recommendations"""
        valid, reason, token = validate_token(token_str, expected_scope=self.required_scope)
        
        if not valid:
            raise PermissionError(f"Consent validation failed: {reason}")
        
        # Retrieve health data
        storage_key = f"{user_id}_{self.required_scope.value}"
        if storage_key not in self._vault_storage:
            return ["Start logging your health metrics to get personalized recommendations!"]
        
        vault_record = self._vault_storage[storage_key]
        decrypted_data = decrypt_data(vault_record.data, VAULT_ENCRYPTION_KEY)
        health_data = json.loads(decrypted_data)
        
        # Generate recommendations
        recommendations = self._generate_wellness_recommendations(health_data.get("health_logs", []))
        
        print(f"Wellness recommendations generated for user {user_id}")
        return recommendations
    
    def _analyze_health_trends(self, health_logs: List[Dict]) -> Dict:
        """Analyze health trends from logged data"""
        if not health_logs:
            return {"message": "No health data to analyze"}
        
        # Sort logs by timestamp
        sorted_logs = sorted(health_logs, key=lambda x: x.get("logged_at", 0))
        
        # Calculate averages and trends
        metrics = {}
        for log in sorted_logs:
            for key, value in log.items():
                if key != "logged_at" and isinstance(value, (int, float)):
                    if key not in metrics:
                        metrics[key] = []
                    metrics[key].append(value)
        
        # Calculate statistics
        insights = {
            "total_logs": len(health_logs),
            "date_range": {
                "first_log": sorted_logs[0].get("logged_at"),
                "latest_log": sorted_logs[-1].get("logged_at")
            },
            "metrics_summary": {}
        }
        
        for metric, values in metrics.items():
            if values:
                insights["metrics_summary"][metric] = {
                    "average": round(sum(values) / len(values), 2),
                    "latest": values[-1],
                    "trend": "improving" if len(values) > 1 and values[-1] > values[0] else "stable"
                }
        
        return insights
    
    def _generate_wellness_recommendations(self, health_logs: List[Dict]) -> List[str]:
        """Generate wellness recommendations based on health data"""
        if not health_logs:
            return ["Start logging your health metrics to get personalized recommendations!"]
        
        recommendations = []
        latest_log = health_logs[-1] if health_logs else {}
        
        # Sleep recommendations
        if "sleep_hours" in latest_log:
            sleep_hours = latest_log["sleep_hours"]
            if sleep_hours < 7:
                recommendations.append("Try to get 7-9 hours of sleep for optimal health")
            elif sleep_hours > 9:
                recommendations.append("Consider maintaining a consistent sleep schedule")
        
        # Exercise recommendations
        if "exercise_minutes" in latest_log:
            exercise_minutes = latest_log["exercise_minutes"]
            if exercise_minutes < 30:
                recommendations.append("Aim for at least 30 minutes of exercise daily")
            elif exercise_minutes > 120:
                recommendations.append("Great job staying active! Remember to include rest days")
        
        # Water intake recommendations
        if "water_glasses" in latest_log:
            water_glasses = latest_log["water_glasses"]
            if water_glasses < 8:
                recommendations.append("Try to drink 8 glasses of water daily for proper hydration")
        
        # Stress level recommendations
        if "stress_level" in latest_log:
            stress_level = latest_log["stress_level"]
            if stress_level > 7:
                recommendations.append("Consider stress-reduction techniques like meditation or deep breathing")
        
        if not recommendations:
            recommendations.append("Your health metrics look good! Keep up the healthy habits.")
        
        return recommendations