#!/usr/bin/env python3
"""
Komplettes Setup-Skript für Orte-Datenbank
"""
import sqlite3
from pathlib import Path
from models import database, Ort

def setup_orte_database():
    """Komplettes Setup der Orte-Datenbank."""
    print("=== KOMPLETTES ORTE-DATENBANK SETUP ===\n")
    
    # 1. Tabelle erstellen
    print("1. Erstelle Orte-Tabelle...")
    try:
        Ort.create_table()
        print("   ✓ Orte-Tabelle erstellt")
    except Exception as e:
        print(f"   ✗ Fehler: {e}")
        return False
    
    # 2. Import-Datei prüfen
    import_datei = 'orte_import_daten.txt'
    if not Path(import_datei).exists():
        print(f"\n2. Import-Datei {import_datei} nicht gefunden!")
        print("   Bitte erstellen Sie die Datei mit folgendem Format:")
        print("   Wien;1010,1020,1030,...")
        print("   Linz;4020,4040")
        print("   usw.")
        return False
    
    # 3. Daten importieren
    print(f"\n2. Importiere Daten aus {import_datei}...")
    try:
        import_orte_from_file(import_datei)
    except Exception as e:
        print(f"   ✗ Import fehlgeschlagen: {e}")
        return False
    
    # 4. Statistik anzeigen
    print("\n3. Statistik anzeigen...")
    show_orte_statistik()
    
    print("\n=== SETUP ABGESCHLOSSEN ===")
    return True

def import_orte_from_file(datei_pfad):
    """Importiert Orte aus einer manuell vorbereiteten Datei mit Encoding-Erkennung."""
    conn = sqlite3.connect('ws_wawi26.db')
    cursor = conn.cursor()
    
    importiert = 0
    fehler = 0
    
    # Encoding-Versuche
    encodings = ['utf-8', 'latin-1', 'windows-1252', 'iso-8859-1']
    successful_encoding = None
    
    for encoding in encodings:
        try:
            with open(datei_pfad, 'r', encoding=encoding) as f:
                # Teste die erste Zeile
                erste_zeile = f.readline()
                print(f"   Encoding {encoding} getestet - erste Zeile: {erste_zeile.strip()}")
                successful_encoding = encoding
                break
        except UnicodeDecodeError:
            continue
    
    if not successful_encoding:
        print("   ✗ Kein passendes Encoding gefunden!")
        return
    
    print(f"   ✓ Verwende Encoding: {successful_encoding}")
    
    try:
        with open(datei_pfad, 'r', encoding=successful_encoding) as f:
            for zeile_nummer, zeile in enumerate(f, 1):
                zeile = zeile.strip()
                
                # Kommentarzeilen und leere Zeilen überspringen
                if not zeile or zeile.startswith('#'):
                    continue
                
                try:
                    # Format: ort;plz1,plz2,plz3,...
                    if ';' not in zeile:
                        print(f"   Zeile {zeile_nummer}: Ungültiges Format - ';' nicht gefunden")
                        fehler += 1
                        continue
                    
                    ort, plz_string = zeile.split(';', 1)
                    ort = ort.strip()
                    
                    if not ort:
                        print(f"   Zeile {zeile_nummer}: Ortname fehlt")
                        fehler += 1
                        continue
                    
                    # PLZ aufteilen und verarbeiten
                    plz_liste = [p.strip() for p in plz_string.split(',') if p.strip()]
                    
                    if not plz_liste:
                        print(f"   Zeile {zeile_nummer}: Keine PLZ gefunden")
                        fehler += 1
                        continue
                    
                    for plz in plz_liste:
                        try:
                            cursor.execute(
                                "INSERT OR IGNORE INTO orte (ort, plz) VALUES (?, ?)",
                                (ort, plz)
                            )
                            importiert += 1
                        except Exception as e:
                            print(f"   Zeile {zeile_nummer}: DB-Fehler für {ort}/{plz} - {e}")
                            fehler += 1
                            
                except Exception as e:
                    print(f"   Zeile {zeile_nummer}: Verarbeitungsfehler - {e}")
                    fehler += 1
        
        conn.commit()
        print(f"   ✓ Importiert: {importiert} Einträge")
        print(f"   ✗ Fehler: {fehler}")
        
    except Exception as e:
        print(f"   ✗ Datei-Fehler: {e}")
        conn.rollback()
    finally:
        conn.close()

def show_orte_statistik():
    """Zeigt eine Statistik der importierten Orte."""
    conn = sqlite3.connect('ws_wawi26.db')
    cursor = conn.cursor()
    
    try:
        # Anzahl Orte und Einträge
        cursor.execute("SELECT COUNT(DISTINCT ort) FROM orte")
        anzahl_orte = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM orte")
        anzahl_eintraege = cursor.fetchone()[0]
        
        print(f"   • Eindeutige Orte: {anzahl_orte}")
        print(f"   • Gesamte Einträge: {anzahl_eintraege}")
        
        # Orte mit meisten PLZ
        cursor.execute("""
            SELECT ort, COUNT(plz) as anzahl_plz 
            FROM orte 
            GROUP BY ort 
            ORDER BY anzahl_plz DESC 
            LIMIT 5
        """)
        print(f"   • Top 5 Orte mit meisten PLZ:")
        for ort, anzahl in cursor.fetchall():
            print(f"     - {ort}: {anzahl} PLZ")
        
    except Exception as e:
        print(f"   ✗ Statistik-Fehler: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    setup_orte_database()
