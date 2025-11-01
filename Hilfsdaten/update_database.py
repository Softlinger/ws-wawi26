#!/usr/bin/env python3
"""
Skript zum Aktualisieren der Datenbankstruktur.
ACHTUNG: Löscht vorhandene Firmendaten!
"""
from models import *

# Tabelle löschen und neu erstellen
Firma.drop_table()
Firma.create_table()

print("Tabelle 'Firma' wurde aktualisiert (alle Daten wurden gelöscht).")
