#!/usr/bin/env python3
"""
Skript zum Aktualisieren der erweiterten Artikel-Tabelle
"""
from models import *

# Alte Artikel-Tabelle löschen und neu erstellen
Artikel.drop_table()
Artikel.create_table()

print("Erweiterte Artikel-Tabelle wurde aktualisiert.")
