#!/usr/bin/env python3
"""
Skript zum Erstellen der Kategorie-Tabelle
"""
from models import *

# Kategorie-Tabelle erstellen (falls nicht vorhanden)
try:
    Kategorie.create_table()
    print("Kategorie-Tabelle wurde erstellt.")
except Exception as e:
    print(f"Kategorie-Tabelle existiert bereits oder Fehler: {e}")

# Beispiel-Kategorien anlegen
beispiel_kategorien = [
    ("Bürobedarf", "Büromaterial und Schreibwaren"),
    ("Elektronik", "Computer, Hardware und Elektronik"),
    ("Werkzeug", "Handwerkszeug und Maschinen"),
    ("Möbel", "Büromöbel und Einrichtung"),
    ("Dienstleistung", "Service- und Wartungsleistungen"),
    ("IT-Hardware", "Computer, Server, Netzwerk"),
    ("Software", "Anwendungen und Programme"),
    ("Verbrauchsmaterial", "Toner, Papier, Verbrauchsartikel")
]

for name, beschreibung in beispiel_kategorien:
    try:
        Kategorie.create(name=name, beschreibung=beschreibung)
        print(f"Kategorie '{name}' angelegt")
    except Exception as e:
        print(f"Kategorie '{name}' existiert bereits: {e}")

print("Kategorie-Setup abgeschlossen.")
