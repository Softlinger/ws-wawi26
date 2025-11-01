#!/usr/bin/env python3
"""
Skript zum Aktualisieren der Einstellungen-Tabellen
"""
from models import *

# Kategorien-Tabelle erstellen
Kategorie.drop_table()
Kategorie.create_table()

# Beispiel-Kategorien anlegen
beispiel_kategorien = [
    ("Bürobedarf", "Büromaterial und Schreibwaren"),
    ("Elektronik", "Computer, Hardware und Elektronik"),
    ("Werkzeug", "Handwerkszeug und Maschinen"),
    ("Möbel", "Büromöbel und Einrichtung"),
    ("Dienstleistung", "Service- und Wartungsleistungen")
]

for name, beschreibung in beispiel_kategorien:
    Kategorie.create(name=name, beschreibung=beschreibung)

print("Einstellungen-Tabellen wurden aktualisiert.")
print(f"{len(beispiel_kategorien)} Beispiel-Kategorien angelegt.")
