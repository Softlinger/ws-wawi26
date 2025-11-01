#!/usr/bin/env python3
"""
Test-Skript für Lieferanten-Operationen
"""
from models import Lieferant

def test_lieferanten():
    print("=== LIEFERANTEN-TEST ===")
    
    # Prüfe wie viele Lieferanten existieren
    anzahl = Lieferant.select().count()
    print(f"Anzahl Lieferanten in DB: {anzahl}")
    
    # Zeige Schema
    print("Felder in Lieferant-Tabelle:")
    for field_name, field in Lieferant._meta.fields.items():
        print(f"  {field_name}: {type(field).__name__}")
    
    # Test-Datensatz erstellen
    print("\n--- Erstelle Test-Lieferant ---")
    test_lieferant = Lieferant.create(
        lieferantennr="L100001",
        firmenname="TEST LIEFERANT GmbH",
        strasse="Teststraße 123",
        plz="9999",
        ort="Teststadt"
    )
    print(f"Test-Lieferant erstellt: {test_lieferant.firmenname}")
    
    # Prüfe ob Abfrage funktioniert
    lieferanten = list(Lieferant.select().order_by(Lieferant.firmenname))
    print(f"Lieferanten nach Abfrage: {len(lieferanten)}")
    
    # Test-Datensatz löschen
    test_lieferant.delete_instance()
    print("Test-Datensatz gelöscht")

if __name__ == '__main__':
    test_lieferanten()
