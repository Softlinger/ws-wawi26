#!/usr/bin/env python3
"""
Manuelle Import-Routine für Orte-Datenbank
"""
import csv
import sqlite3
from pathlib import Path

def create_orte_import_template():
    """Erstellt eine Vorlage für die manuelle Datenaufbereitung."""
    template_content = """# ORTE-IMPORT VORLAGE
# Format: ort;plz1,plz2,plz3,...
# Jeder Ort in einer Zeile, mehrere PLZ mit Komma getrennt
# Beispiel:
Wien;1010,1020,1030,1040,1050,1060,1070,1080,1090,1100,1110,1120,1130,1140,1150,1160,1170,1180,1190,1200
Linz;4020,4040
Salzburg;5020,5023,5026
Graz;8010,8020,8041,8042,8043,8044,8045,8046,8047
Innsbruck;6020,6021
Bregenz;6900
Eisenstadt;7000
Klagenfurt;9020
St. Pölten;3100
Klosterneuburg;3400
Krems;3500
Zwettl;3910
Steyr;4400
Wels;4600
Vöcklabruck;4840
Hallein;5400
Bischofshofen;5500
Imst;6460
Reutte;6600
Bludenz;6700
Rankweil;6830
Mattersburg;7210
Markt Neuhodis;7341
Bad Tatzmannsdorf;7431
Güssing;7540
"""
    
    with open('orte_import_vorlage.txt', 'w', encoding='utf-8') as f:
        f.write(template_content)
    print("Import-Vorlage erstellt: orte_import_vorlage.txt")

def import_orte_from_file(datei_pfad):
    """Importiert Orte aus einer manuell vorbereiteten Datei."""
    if not Path(datei_pfad).exists():
        print(f"FEHLER: Datei {datei_pfad} nicht gefunden!")
        return
    
    # SQLite Verbindung für direkten Import
    conn = sqlite3.connect('ws_wawi26.db')
    cursor = conn.cursor()
    
    # Tabelle leeren
    cursor.execute("DELETE FROM orte")
    
    importiert = 0
    fehler = 0
    
    try:
        with open(datei_pfad, 'r', encoding='utf-8') as f:
            for zeile_nummer, zeile in enumerate(f, 1):
                zeile = zeile.strip()
                
                # Kommentarzeilen und leere Zeilen überspringen
                if not zeile or zeile.startswith('#'):
                    continue
                
                try:
                    # Format: ort;plz1,plz2,plz3,...
                    if ';' not in zeile:
                        print(f"Zeile {zeile_nummer}: Ungültiges Format - ';' nicht gefunden")
                        fehler += 1
                        continue
                    
                    ort, plz_string = zeile.split(';', 1)
                    ort = ort.strip()
                    
                    if not ort:
                        print(f"Zeile {zeile_nummer}: Ortname fehlt")
                        fehler += 1
                        continue
                    
                    # PLZ aufteilen und verarbeiten
                    plz_liste = [p.strip() for p in plz_string.split(',') if p.strip()]
                    
                    if not plz_liste:
                        print(f"Zeile {zeile_nummer}: Keine PLZ gefunden")
                        fehler += 1
                        continue
                    
                    for plz in plz_liste:
                        try:
                            cursor.execute(
                                "INSERT INTO orte (ort, plz) VALUES (?, ?)",
                                (ort, plz)
                            )
                            importiert += 1
                        except sqlite3.IntegrityError:
                            # Duplikat überspringen
                            pass
                            
                except Exception as e:
                    print(f"Zeile {zeile_nummer}: Fehler - {e}")
                    fehler += 1
        
        conn.commit()
        print(f"\nImport abgeschlossen:")
        print(f"  Erfolgreich importiert: {importiert} Ort/PLZ-Kombinationen")
        print(f"  Fehler: {fehler}")
        
        # Statistik anzeigen
        cursor.execute("SELECT COUNT(DISTINCT ort) FROM orte")
        anzahl_orte = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM orte")
        anzahl_eintraege = cursor.fetchone()[0]
        
        print(f"  Eindeutige Orte: {anzahl_orte}")
        print(f"  Gesamte Einträge: {anzahl_eintraege}")
        
    except Exception as e:
        print(f"FEHLER beim Import: {e}")
        conn.rollback()
    finally:
        conn.close()

def show_orte_statistik():
    """Zeigt eine Statistik der importierten Orte."""
    conn = sqlite3.connect('ws_wawi26.db')
    cursor = conn.cursor()
    
    print("\n=== ORTE-STATISTIK ===")
    
    # Anzahl Orte und Einträge
    cursor.execute("SELECT COUNT(DISTINCT ort) FROM orte")
    anzahl_orte = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM orte")
    anzahl_eintraege = cursor.fetchone()[0]
    
    print(f"Eindeutige Orte: {anzahl_orte}")
    print(f"Gesamte Einträge: {anzahl_eintraege}")
    
    # Orte mit meisten PLZ
    print("\nOrte mit meisten PLZ:")
    cursor.execute("""
        SELECT ort, COUNT(plz) as anzahl_plz 
        FROM orte 
        GROUP BY ort 
        ORDER BY anzahl_plz DESC 
        LIMIT 10
    """)
    for ort, anzahl in cursor.fetchall():
        print(f"  {ort}: {anzahl} PLZ")
    
    # Beispiele anzeigen
    print("\nBeispiel-Orte:")
    cursor.execute("SELECT ort, plz FROM orte ORDER BY ort LIMIT 15")
    for ort, plz in cursor.fetchall():
        print(f"  {plz} {ort}")
    
    conn.close()

if __name__ == '__main__':
    print("=== ORTE-DATENBANK IMPORT ===\n")
    
    # 1. Vorlage erstellen
    create_orte_import_template()
    print("1. Import-Vorlage erstellt: orte_import_vorlage.txt")
    print("   Bitte bearbeiten Sie die Vorlage mit Ihren Daten")
    
    # 2. Import durchführen (wenn Datei existiert)
    import_datei = 'orte_import_daten.txt'
    if Path(import_datei).exists():
        print(f"\n2. Importiere Daten aus {import_datei}")
        import_orte_from_file(import_datei)
        
        # 3. Statistik anzeigen
        show_orte_statistik()
    else:
        print(f"\n2. Import-Datei {import_datei} nicht gefunden.")
        print("   Bitte erstellen Sie die Datei basierend auf der Vorlage.")
        print("   Dann dieses Skript erneut ausführen.")
