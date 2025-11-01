#!/usr/bin/env python3
"""
Test-Skript für erweiterte Artikel-Operationen
"""
from models import Artikel

def test_artikel():
    print("=== ERWEITERTER ARTIKEL-TEST ===")
    
    # Prüfe Schema
    print("Felder in Artikel-Tabelle:")
    for field_name, field in Artikel._meta.fields.items():
        print(f"  {field_name}: {type(field).__name__}")
    
    # Test-Datensatz erstellen
    print("\n--- Erstelle Test-Artikel ---")
    test_artikel = Artikel.create(
        artikelnummer="ART10001",
        bezeichnung="TEST ARTIKEL",
        ek_preis=100.0,
        aufschlag_art='prozent',
        aufschlag_prozent=30.0,
        mwst_satz=20.0
    )
    
    # Preise berechnen
    test_artikel.berechne_preise()
    test_artikel.save()
    
    print(f"Test-Artikel erstellt: {test_artikel.bezeichnung}")
    print(f"EK: {test_artikel.ek_preis}€, Netto: {test_artikel.preis_netto}€, Brutto: {test_artikel.preis_brutto}€")
    
    # Test mit fixem Aufschlag
    test_artikel2 = Artikel.create(
        artikelnummer="ART10002",
        bezeichnung="TEST ARTIKEL FIX",
        ek_preis=100.0,
        aufschlag_art='fix',
        aufschlag_fix=40.0,
        mwst_satz=20.0
    )
    
    test_artikel2.berechne_preise()
    test_artikel2.save()
    
    print(f"Test-Artikel Fix erstellt: {test_artikel2.bezeichnung}")
    print(f"EK: {test_artikel2.ek_preis}€, Netto: {test_artikel2.preis_netto}€, Brutto: {test_artikel2.preis_brutto}€")
    
    # Test-Datensätze löschen
    test_artikel.delete_instance()
    test_artikel2.delete_instance()
    print("Test-Datensätze gelöscht")

if __name__ == '__main__':
    test_artikel()
