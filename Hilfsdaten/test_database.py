#!/usr/bin/env python3
"""
Test-Skript für Datenbankoperationen
"""
from models import Firma, database

def test_firma_operations():
    print("=== DATENBANK-TEST ===")
    
    # 1. Prüfe wie viele Firmen existieren
    anzahl = Firma.select().count()
    print(f"Anzahl Firmen in DB: {anzahl}")
    
    # 2. Zeige alle Firmen an
    if anzahl > 0:
        for firma in Firma.select():
            print(f"Firma {firma.id}: {firma.firmenname}")
            print(f"  Adresse: {firma.strasse}, {firma.plz} {firma.ort}")
            print(f"  MWST Satz 1: {firma.mwst_satz_1}")
    else:
        print("Keine Firmendaten in der Datenbank!")
    
    # 3. Erstelle einen Test-Datensatz
    print("\n--- Erstelle Test-Datensatz ---")
    test_firma = Firma.create(
        firmenname="TEST FIRMA",
        strasse="Teststraße 123",
        plz="9999",
        ort="Teststadt",
        mwst_satz_1=10.0
    )
    print(f"Test-Firma erstellt mit ID: {test_firma.id}")
    
    # 4. Prüfe ob der Datensatz gespeichert wurde
    anzahl_nachher = Firma.select().count()
    print(f"Anzahl Firmen nach Erstellung: {anzahl_nachher}")
    
    # 5. Lösche den Test-Datensatz
    test_firma.delete_instance()
    print("Test-Datensatz gelöscht")

if __name__ == '__main__':
    test_firma_operations()
