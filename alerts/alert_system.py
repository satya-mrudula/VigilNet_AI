import os
import json
from datetime import datetime
from utils.logger import system_logger

class AlertSystem:
    def __init__(self, alert_log_path='alerts/alert_history.json'):
        self.alert_log_path = alert_log_path
        os.makedirs(os.path.dirname(self.alert_log_path), exist_ok=True)
        
    def generate_alert(self, threat_result):
        """
        Generates and logs an alert if the threat level is high or critical.
        """
        level = threat_result.get('threat_level', 'Low')
        
        # Only log High or Critical alerts
        if level in ['High', 'Critical']:
            alert = {
                'id': f"ALT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                'timestamp': threat_result.get('timestamp'),
                'level': level,
                'classification': threat_result.get('classification'),
                'score': threat_result.get('threat_score'),
                'message': f"[{level}] {threat_result.get('classification')} detected with score {threat_result.get('threat_score')}"
            }
            
            system_logger.warning(f"ALERT GENERATED: {alert['message']}")
            self._save_alert(alert)
            return alert
        return None
        
    def _save_alert(self, alert):
        alerts = []
        if os.path.exists(self.alert_log_path):
            try:
                with open(self.alert_log_path, 'r') as f:
                    alerts = json.load(f)
            except json.JSONDecodeError:
                pass
                
        alerts.append(alert)
        
        # Keep only last 1000 alerts
        if len(alerts) > 1000:
            alerts = alerts[-1000:]
            
        with open(self.alert_log_path, 'w') as f:
            json.dump(alerts, f, indent=4)
            
    def get_recent_alerts(self, limit=10):
        if not os.path.exists(self.alert_log_path):
            return []
        try:
            with open(self.alert_log_path, 'r') as f:
                alerts = json.load(f)
            return list(reversed(alerts))[:limit]
        except:
            return []
