#!/usr/bin/env python3
"""
Skript zum Aktualisieren der Kunden-Tabelle
"""
from models import *

# Alte Kunden-Tabelle löschen und neu erstellen
Kunde.drop_table()
Kunde.create_table()

print("Kunden-Tabelle wurde aktualisiert.")
