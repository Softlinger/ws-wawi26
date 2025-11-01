#!/usr/bin/env python3
"""
Skript zum Erstellen der Orte-Tabelle
"""
from models import database, Ort

def create_orte_table():
    """Erstellt die Orte-Tabelle in der Datenbank."""
    print("=== ORTE-TABELLE ERSTELLEN ===")
    
    try:
        # Prüfen ob Tabelle existiert
        cursor = database.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='orte'")
        exists = cursor.fetchone()
        
        if exists:
            print("Orte-Tabelle existiert bereits.")
            return True
        else:
            # Tabelle erstellen
            Ort.create_table()
            print("Orte-Tabelle wurde erfolgreich erstellt.")
            return True
            
    except Exception as e:
        print(f"FEHLER beim Erstellen der Tabelle: {e}")
        return False

def test_orte_table():
    """Testet ob die Orte-Tabelle funktioniert."""
    print("\n=== TEST ORTE-TABELLE ===")
    
    try:
        # Versuche einen Test-Eintrag zu erstellen
        test_ort = Ort.create(ort="Testort", plz="9999")
        print("✓ Test-Eintrag erfolgreich erstellt")
        
        # Test-Eintrag wieder löschen
        test_ort.delete_instance()
        print("✓ Test-Eintrag erfolgreich gelöscht")
        
        print("✓ Orte-Tabelle funktioniert korrekt")
        return True
        
    except Exception as e:
        print(f"✗ FEHLER: {e}")
        return False

if __name__ == '__main__':
    if create_orte_table():
        test_orte_table()
