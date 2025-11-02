# license_manager.py
#!/usr/bin/env python3
"""
WS-WAWI26 - Einfacher Lizenzmanager (Stufe 1)
"""
import os
import json
import hashlib
from datetime import datetime, timedelta

class LicenseManager:
    """Minimaler Lizenzmanager ohne große Änderungen am Hauptcode"""
    
    def __init__(self):
        self.license_file = "license.key"
        self.app_name = "WS-WAWI26"
        self.version = "0.48"
        
    def validate_license(self):
        """Prüft Lizenzstatus - gibt einfachen Status zurück"""
        if not os.path.exists(self.license_file):
            return self._create_trial_license()
            
        try:
            with open(self.license_file, 'r', encoding='utf-8') as f:
                license_data = json.load(f)
                
            # Einfache Prüfung
            if datetime.now() > datetime.fromisoformat(license_data['expires']):
                return {'valid': False, 'type': 'expired', 'days_left': 0}
                
            days_left = (datetime.fromisoformat(license_data['expires']) - datetime.now()).days
            return {
                'valid': True, 
                'type': license_data.get('type', 'trial'),
                'days_left': days_left,
                'customer': license_data.get('customer', 'Testversion')
            }
            
        except Exception:
            return {'valid': False, 'type': 'error', 'days_left': 0}
    
    def _create_trial_license(self):
        """Erstellt 30-Tage Testversion"""
        trial_data = {
            'type': 'trial',
            'created': datetime.now().isoformat(),
            'expires': (datetime.now() + timedelta(days=30)).isoformat(),
            'customer': 'Testversion',
            'version': self.version
        }
        
        try:
            with open(self.license_file, 'w', encoding='utf-8') as f:
                json.dump(trial_data, f, indent=2)
            return {'valid': True, 'type': 'trial', 'days_left': 30, 'customer': 'Testversion'}
        except Exception:
            return {'valid': False, 'type': 'error', 'days_left': 0}
