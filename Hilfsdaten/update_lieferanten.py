#!/usr/bin/env python3
"""
Skript zum Aktualisieren der Lieferanten-Tabelle
"""
from models import *

# Alte Lieferanten-Tabelle löschen und neu erstellen
Lieferant.drop_table()
Lieferant.create_table()

print("Lieferanten-Tabelle wurde aktualisiert.")
