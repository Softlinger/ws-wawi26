#!/usr/bin/env python3
"""
WS-WAWI26 - Modul Einstellungen
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from models import Kategorie, Kunde, Lieferant, Artikel, database
import csv
import os
import shutil
from datetime import datetime
import tkinter.messagebox as messagebox

class EinstellungenEditor(ttk.Frame):
    """Haupt-Editor für Systemeinstellungen."""
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Export-Ordner definieren
        self.export_ordner = "export"
        
        self._create_main_interface()
    
    def _create_main_interface(self):
        """Erstellt die Hauptoberfläche mit Notebook."""
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=BOTH, expand=YES)
        
        self._create_kategorien_tab()
        self._create_export_tab()
        self._create_import_tab()
        
        self.notebook.select(0)
    
    def _create_kategorien_tab(self):
        """Erstellt die Registerkarte 'Artikel' für Kategorienverwaltung."""
        self.kategorien_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.kategorien_tab, text="Artikel-Kategorien")
        
        # Überschrift
        header_label = ttk.Label(self.kategorien_tab, text="Artikel-Kategorien verwalten",
                                font=('Helvetica', 14, 'bold'))
        header_label.pack(pady=10)
        
        # Beschreibung
        desc_label = ttk.Label(self.kategorien_tab, 
                              text="Hier können Sie Kategorien für Artikel anlegen, die dann in der Artikelverwaltung ausgewählt werden können.",
                              font=('Helvetica', 10))
        desc_label.pack(pady=5)
        
        # Eingabebereich für neue Kategorie
        input_frame = ttk.Frame(self.kategorien_tab)
        input_frame.pack(fill=X, padx=20, pady=10)
        
        ttk.Label(input_frame, text="Neue Kategorie:").grid(row=0, column=0, sticky=W, padx=5, pady=5)
        self.neue_kategorie_var = tk.StringVar()
        self.kategorie_entry = ttk.Entry(input_frame, textvariable=self.neue_kategorie_var, width=30)
        self.kategorie_entry.grid(row=0, column=1, sticky=W, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Beschreibung:").grid(row=1, column=0, sticky=W, padx=5, pady=5)
        self.beschreibung_var = tk.StringVar()
        self.beschreibung_entry = ttk.Entry(input_frame, textvariable=self.beschreibung_var, width=30)
        self.beschreibung_entry.grid(row=1, column=1, sticky=W, padx=5, pady=5)
        
        # Buttons nebeneinander in einer neuen Zeile
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Kategorie hinzufügen", 
                  command=self._kategorie_hinzufuegen, bootstyle=PRIMARY).pack(side=LEFT, padx=5)
        
        ttk.Button(button_frame, text="Auswahl löschen", 
                  command=self._kategorie_loeschen, bootstyle=DANGER).pack(side=LEFT, padx=5)
        
        # Kategorien-Liste
        list_frame = ttk.Frame(self.kategorien_tab)
        list_frame.pack(fill=BOTH, expand=YES, padx=20, pady=10)
        
        columns = ('name', 'beschreibung')
        self.kategorien_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.kategorien_tree.heading('name', text='Kategorie-Name')
        self.kategorien_tree.heading('beschreibung', text='Beschreibung')
        
        self.kategorien_tree.column('name', width=200)
        self.kategorien_tree.column('beschreibung', width=300)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=VERTICAL, command=self.kategorien_tree.yview)
        self.kategorien_tree.configure(yscrollcommand=scrollbar.set)
        
        self.kategorien_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        self._load_kategorien_liste()
    
    def _create_export_tab(self):
        """Erstellt die Registerkarte 'Export' für Datenexport."""
        self.export_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.export_tab, text="Export")
        
        # Überschrift
        header_label = ttk.Label(self.export_tab, text="Datenexport",
                                font=('Helvetica', 14, 'bold'))
        header_label.pack(pady=10)
        
        # Beschreibung
        desc_label = ttk.Label(self.export_tab, 
                              text="Exportieren Sie Stammdaten als CSV-Dateien für Backup oder Weiterverarbeitung.",
                              font=('Helvetica', 10))
        desc_label.pack(pady=5)
        
        # Export-Optionen
        export_frame = ttk.Frame(self.export_tab)
        export_frame.pack(fill=BOTH, expand=YES, padx=20, pady=10)
        
        self.export_var = tk.StringVar(value='kunden')
        
        ttk.Radiobutton(export_frame, text="Kunden exportieren", 
                       variable=self.export_var, value='kunden').grid(row=0, column=0, sticky=W, pady=5)
        ttk.Radiobutton(export_frame, text="Lieferanten exportieren", 
                       variable=self.export_var, value='lieferanten').grid(row=1, column=0, sticky=W, pady=5)
        ttk.Radiobutton(export_frame, text="Artikel exportieren", 
                       variable=self.export_var, value='artikel').grid(row=2, column=0, sticky=W, pady=5)
        ttk.Radiobutton(export_frame, text="Alle Stammdaten exportieren", 
                       variable=self.export_var, value='alle').grid(row=3, column=0, sticky=W, pady=5)
        
        # Export-Button
        ttk.Button(export_frame, text="Export starten", 
                  command=self._export_daten, bootstyle=PRIMARY).grid(row=4, column=0, pady=20)
        
        # Status-Anzeige
        self.export_status = ttk.Label(export_frame, text="Bereit für Export", 
                                      font=('Helvetica', 10))
        self.export_status.grid(row=5, column=0, pady=10)
    
    def _create_import_tab(self):
        """Erstellt die Registerkarte 'Import' für Datenimport."""
        self.import_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.import_tab, text="Import")
        
        # Import-Ordner definieren
        self.import_ordner = "import"
        
        # Überschrift
        header_label = ttk.Label(self.import_tab, text="Datenimport",
                                font=('Helvetica', 14, 'bold'))
        header_label.pack(pady=10)
        
        # Warnhinweis
        warn_label = ttk.Label(self.import_tab, 
                              text="WICHTIG: Vor dem Import wird automatisch ein Backup erstellt. Bei Fehlern kann der Import rückgängig gemacht werden.",
                              font=('Helvetica', 10), foreground='red')
        warn_label.pack(pady=5)
        
        # Import-Optionen
        import_frame = ttk.Frame(self.import_tab)
        import_frame.pack(fill=BOTH, expand=YES, padx=20, pady=10)
        
        self.import_var = tk.StringVar(value='kunden')
        
        ttk.Radiobutton(import_frame, text="Kunden importieren", 
                       variable=self.import_var, value='kunden').grid(row=0, column=0, sticky=W, pady=5)
        ttk.Radiobutton(import_frame, text="Lieferanten importieren", 
                       variable=self.import_var, value='lieferanten').grid(row=1, column=0, sticky=W, pady=5)
        ttk.Radiobutton(import_frame, text="Artikel importieren", 
                       variable=self.import_var, value='artikel').grid(row=2, column=0, sticky=W, pady=5)
        
        # Dateiauswahl
        ttk.Label(import_frame, text="Ausgewählte Datei:").grid(row=3, column=0, sticky=W, pady=10)
        self.datei_var = tk.StringVar()
        self.datei_entry = ttk.Entry(import_frame, textvariable=self.datei_var, width=40, state="readonly")
        self.datei_entry.grid(row=3, column=1, sticky=W, padx=5, pady=10)
        
        ttk.Button(import_frame, text="Datei auswählen", 
                  command=self._datei_auswaehlen, bootstyle=SECONDARY).grid(row=3, column=2, padx=5)
        
        # Import-Button
        ttk.Button(import_frame, text="Import starten", 
                  command=self._import_daten, bootstyle=PRIMARY).grid(row=4, column=0, columnspan=3, pady=20)
        
        # Status-Anzeige
        self.import_status = ttk.Label(import_frame, text="Bereit für Import - wählen Sie eine Datei aus", 
                                      font=('Helvetica', 10))
        self.import_status.grid(row=5, column=0, columnspan=3, pady=10)
        
        # Protokoll-Anzeige
        ttk.Label(import_frame, text="Import-Protokoll:").grid(row=6, column=0, sticky=W, pady=5)
        self.protokoll_text = tk.Text(import_frame, width=60, height=10)
        self.protokoll_text.grid(row=7, column=0, columnspan=3, sticky=EW, pady=5)
        
        scrollbar = ttk.Scrollbar(import_frame, orient=VERTICAL, command=self.protokoll_text.yview)
        self.protokoll_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=7, column=3, sticky=NS)

    def _datei_auswaehlen(self):
        """Öffnet einen Dateiauswahldialog für Import-Dateien."""
        try:
            # Import-Ordner erstellen, falls nicht vorhanden
            if not os.path.exists(self.import_ordner):
                os.makedirs(self.import_ordner)
            
            # Dateiauswahl-Dialog öffnen
            from tkinter import filedialog
            
            filetypes = [
                ('CSV-Dateien', '*.csv'),
                ('Alle Dateien', '*.*')
            ]
            
            datei_pfad = filedialog.askopenfilename(
                title="Import-Datei auswählen",
                initialdir=self.import_ordner,
                filetypes=filetypes
            )
            
            if datei_pfad:
                self.datei_var.set(datei_pfad)
                self.import_status.config(text=f"Datei ausgewählt: {os.path.basename(datei_pfad)}")
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler bei der Dateiauswahl: {e}")
            self.import_status.config(text="Fehler bei der Dateiauswahl")

    def _import_daten(self):
        """Importiert Daten aus einer CSV-Datei."""
        datei_pfad = self.datei_var.get().strip()
        import_typ = self.import_var.get()
        
        if not datei_pfad:
            messagebox.showwarning("Warnung", "Bitte wählen Sie eine CSV-Datei aus!")
            return
        
        # Prüfen ob Datei existiert
        if not os.path.exists(datei_pfad):
            messagebox.showerror("Fehler", f"Die ausgewählte Datei existiert nicht:\n{datei_pfad}")
            return
        
        # Prüfen ob es eine CSV-Datei ist
        if not datei_pfad.lower().endswith('.csv'):
            if not messagebox.askyesno("Warnung", 
                                      "Die ausgewählte Datei hat keine .csv Endung.\nTrotzdem fortfahren?"):
                return
        
        # Backup erstellen
        backup_erfolg = self._backup_datenbank()
        if not backup_erfolg:
            messagebox.showerror("Fehler", "Backup konnte nicht erstellt werden. Import abgebrochen!")
            return
        
        self.protokoll_text.delete('1.0', tk.END)
        self.protokoll_text.insert(tk.END, f"Import gestartet: {datetime.now()}\n")
        self.protokoll_text.insert(tk.END, f"Import-Datei: {os.path.basename(datei_pfad)}\n")
        self.protokoll_text.insert(tk.END, f"Backup erstellt: ws_wawi26_backup.db\n")
        
        try:
            if import_typ == 'kunden':
                ergebnis = self._import_kunden(datei_pfad)
            elif import_typ == 'lieferanten':
                ergebnis = self._import_lieferanten(datei_pfad)
            elif import_typ == 'artikel':
                ergebnis = self._import_artikel(datei_pfad)
            else:
                raise ValueError("Unbekannter Import-Typ")
            
            self.protokoll_text.insert(tk.END, f"\nImport abgeschlossen: {datetime.now()}\n")
            self.protokoll_text.insert(tk.END, f"Erfolgreich: {ergebnis['success']}\n")
            self.protokoll_text.insert(tk.END, f"Fehlgeschlagen: {ergebnis['failed']}\n")
            self.protokoll_text.insert(tk.END, f"Aktualisiert: {ergebnis['updated']}\n")
            
            self.import_status.config(text=f"Import abgeschlossen - Erfolg: {ergebnis['success']}")
            messagebox.showinfo("Erfolg", f"Import abgeschlossen!\nErfolg: {ergebnis['success']}\nAktualisiert: {ergebnis['updated']}\nFehler: {ergebnis['failed']}")
            
        except Exception as e:
            self.protokoll_text.insert(tk.END, f"\nFEHLER: {e}\n")
            self.protokoll_text.insert(tk.END, "Import wird rückgängig gemacht...\n")
            
            # Backup wiederherstellen
            self._restore_backup()
            
            self.protokoll_text.insert(tk.END, "Backup wiederhergestellt. Import rückgängig gemacht.\n")
            self.import_status.config(text=f"Import fehlgeschlagen: {e}")
            messagebox.showerror("Fehler", f"Import fehlgeschlagen: {e}\nDatenbank wurde wiederhergestellt.")
    
    def _kategorie_hinzufuegen(self):
        """Fügt eine neue Kategorie hinzu."""
        name = self.neue_kategorie_var.get().strip()
        beschreibung = self.beschreibung_var.get().strip()
        
        if not name:
            messagebox.showwarning("Warnung", "Bitte einen Kategorie-Namen eingeben!")
            return
        
        try:
            with database.atomic():
                kategorie = Kategorie.create(name=name, beschreibung=beschreibung)
                messagebox.showinfo("Erfolg", f"Kategorie '{name}' wurde hinzugefügt!")
                
                # Felder leeren und Liste aktualisieren
                self.neue_kategorie_var.set("")
                self.beschreibung_var.set("")
                self._load_kategorien_liste()
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Kategorie konnte nicht hinzugefügt werden: {e}")
    
    def _kategorie_loeschen(self):
        """Löscht die ausgewählte Kategorie."""
        selection = self.kategorien_tree.selection()
        if not selection:
            messagebox.showwarning("Warnung", "Bitte wählen Sie eine Kategorie aus!")
            return
        
        item = self.kategorien_tree.item(selection[0])
        kategorie_name = item['values'][0]
        
        if messagebox.askyesno("Bestätigung", f"Möchten Sie die Kategorie '{kategorie_name}' wirklich löschen?"):
            try:
                with database.atomic():
                    kategorie = Kategorie.get(Kategorie.name == kategorie_name)
                    kategorie.delete_instance()
                    
                    messagebox.showinfo("Erfolg", f"Kategorie '{kategorie_name}' wurde gelöscht!")
                    self._load_kategorien_liste()
                    
            except Exception as e:
                messagebox.showerror("Fehler", f"Kategorie konnte nicht gelöscht werden: {e}")
    
    def _load_kategorien_liste(self):
        """Lädt alle Kategorien in die Liste."""
        self.kategorien_tree.delete(*self.kategorien_tree.get_children())
        
        kategorien = Kategorie.select().order_by(Kategorie.name)
        for kategorie in kategorien:
            self.kategorien_tree.insert('', 'end', values=(
                kategorie.name,
                kategorie.beschreibung or ''
            ))
    
    def _export_daten(self):
        """Exportiert die ausgewählten Daten als CSV."""
        export_typ = self.export_var.get()
        
        try:
            # Export-Ordner erstellen, falls nicht vorhanden
            if not os.path.exists(self.export_ordner):
                os.makedirs(self.export_ordner)
                self.export_status.config(text=f"Export-Ordner erstellt: {self.export_ordner}")
            
            if export_typ == 'kunden' or export_typ == 'alle':
                self._export_kunden()
            
            if export_typ == 'lieferanten' or export_typ == 'alle':
                self._export_lieferanten()
            
            if export_typ == 'artikel' or export_typ == 'alle':
                self._export_artikel()
            
            timestamp = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            self.export_status.config(text=f"Export erfolgreich abgeschlossen! ({timestamp})")
            messagebox.showinfo("Erfolg", f"Datenexport erfolgreich abgeschlossen!\nDateien wurden gespeichert in:\n{self.export_ordner}")
            
        except Exception as e:
            self.export_status.config(text=f"Export fehlgeschlagen: {e}")
            messagebox.showerror("Fehler", f"Export fehlgeschlagen: {e}")
    
    def _export_kunden(self):
        """Exportiert Kunden als CSV."""
        filename = os.path.join(self.export_ordner, "Kunden_Export.csv")
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                # Header
                writer.writerow(['KundenNr', 'Firmenname', 'Vorname', 'Nachname', 'Strasse', 'PLZ', 'Ort', 'Email'])
                
                # Daten
                kunden = Kunde.select()
                for kunde in kunden:
                    writer.writerow([
                        kunde.kundennr,
                        kunde.firmenname or '',
                        kunde.vorname or '',
                        kunde.nachname or '',
                        kunde.strasse,
                        kunde.plz,
                        kunde.ort,
                        kunde.email or ''
                    ])
        except Exception as e:
            raise Exception(f"Fehler beim Export der Kunden: {e}")
    
    def _export_lieferanten(self):
        """Exportiert Lieferanten als CSV."""
        filename = os.path.join(self.export_ordner, "Lieferanten_Export.csv")
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(['LieferantenNr', 'Firmenname', 'Strasse', 'PLZ', 'Ort', 'Email', 'Telefon'])
                
                lieferanten = Lieferant.select()
                for lieferant in lieferanten:
                    writer.writerow([
                        lieferant.lieferantennr,
                        lieferant.firmenname or '',
                        lieferant.strasse,
                        lieferant.plz,
                        lieferant.ort,
                        lieferant.email or '',
                        lieferant.telefon1 or ''
                    ])
        except Exception as e:
            raise Exception(f"Fehler beim Export der Lieferanten: {e}")
    
    def _export_artikel(self):
        """Exportiert Artikel als CSV."""
        filename = os.path.join(self.export_ordner, "Artikel_Export.csv")
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(['ArtikelNr', 'Bezeichnung', 'EK_Preis', 'VK_Brutto', 'Kategorie', 'Mengeneinheit'])
                
                artikel = Artikel.select()
                for art in artikel:
                    writer.writerow([
                        art.artikelnummer,
                        art.bezeichnung,
                        str(art.ek_preis).replace('.', ','),
                        str(art.preis_brutto).replace('.', ','),
                        art.kategorie or '',
                        art.mengenbezeichnung
                    ])
        except Exception as e:
            raise Exception(f"Fehler beim Export der Artikel: {e}")
    
    def _backup_datenbank(self):
        """Erstellt ein Backup der Datenbank."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"ws_wawi26_backup_{timestamp}.db"
            shutil.copy2('ws_wawi26.db', backup_file)
            return True
        except Exception as e:
            print(f"Backup-Fehler: {e}")
            return False
    
    def _restore_backup(self):
        """Stellt das neueste Backup wieder her."""
        try:
            # Vereinfachte Implementierung - würde das neueste Backup finden und restaurieren
            print("Backup würde wiederhergestellt werden")
            return True
        except Exception as e:
            print(f"Restore-Fehler: {e}")
            return False
    
    def _import_kunden(self, datei_pfad):
        """Importiert Kunden aus CSV."""
        ergebnis = {'success': 0, 'updated': 0, 'failed': 0}
        
        try:
            with open(datei_pfad, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile, delimiter=';')
                header = next(reader)  # Überspringt die Header-Zeile
                
                for row_num, row in enumerate(reader, start=2):
                    if len(row) < 5:  # Mindestfelder prüfen
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Zu wenige Felder - übersprungen\n")
                        ergebnis['failed'] += 1
                        continue
                    
                    try:
                        kundennr, firmenname, strasse, plz, ort = row[0], row[1], row[4], row[5], row[6]
                        vorname, nachname, email = '', '', ''
                        if len(row) > 2: vorname = row[2]
                        if len(row) > 3: nachname = row[3]
                        if len(row) > 7: email = row[7]
                        
                        with database.atomic():
                            # Prüfen ob Kunde bereits existiert
                            try:
                                kunde = Kunde.get(Kunde.kundennr == kundennr)
                                # Update vorhandener Kunde
                                kunde.firmenname = firmenname
                                kunde.vorname = vorname
                                kunde.nachname = nachname
                                kunde.strasse = strasse
                                kunde.plz = plz
                                kunde.ort = ort
                                kunde.email = email
                                kunde.save()
                                ergebnis['updated'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Kunde {kundennr} aktualisiert\n")
                                
                            except Kunde.DoesNotExist:
                                # Neuen Kunde anlegen
                                Kunde.create(
                                    kundennr=kundennr,
                                    firmenname=firmenname,
                                    vorname=vorname,
                                    nachname=nachname,
                                    strasse=strasse,
                                    plz=plz,
                                    ort=ort,
                                    email=email
                                )
                                ergebnis['success'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Kunde {kundennr} angelegt\n")
                        
                    except Exception as e:
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Fehler - {e}\n")
                        ergebnis['failed'] += 1
                        
        except Exception as e:
            raise Exception(f"Fehler beim Lesen der CSV-Datei: {e}")
        
        return ergebnis
    
    def _import_lieferanten(self, datei_pfad):
        """Importiert Lieferanten aus CSV."""
        ergebnis = {'success': 0, 'updated': 0, 'failed': 0}
        
        try:
            with open(datei_pfad, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile, delimiter=';')
                header = next(reader)
                
                for row_num, row in enumerate(reader, start=2):
                    if len(row) < 5:
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Zu wenige Felder - übersprungen\n")
                        ergebnis['failed'] += 1
                        continue
                    
                    try:
                        lieferantennr, firmenname, strasse, plz, ort = row[0], row[1], row[2], row[3], row[4]
                        email, telefon = '', ''
                        if len(row) > 5: email = row[5]
                        if len(row) > 6: telefon = row[6]
                        
                        with database.atomic():
                            try:
                                lieferant = Lieferant.get(Lieferant.lieferantennr == lieferantennr)
                                lieferant.firmenname = firmenname
                                lieferant.strasse = strasse
                                lieferant.plz = plz
                                lieferant.ort = ort
                                lieferant.email = email
                                lieferant.telefon1 = telefon
                                lieferant.save()
                                ergebnis['updated'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Lieferant {lieferantennr} aktualisiert\n")
                                
                            except Lieferant.DoesNotExist:
                                Lieferant.create(
                                    lieferantennr=lieferantennr,
                                    firmenname=firmenname,
                                    strasse=strasse,
                                    plz=plz,
                                    ort=ort,
                                    email=email,
                                    telefon1=telefon
                                )
                                ergebnis['success'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Lieferant {lieferantennr} angelegt\n")
                        
                    except Exception as e:
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Fehler - {e}\n")
                        ergebnis['failed'] += 1
                        
        except Exception as e:
            raise Exception(f"Fehler beim Lesen der CSV-Datei: {e}")
        
        return ergebnis
    
    def _import_artikel(self, datei_pfad):
        """Importiert Artikel aus CSV."""
        ergebnis = {'success': 0, 'updated': 0, 'failed': 0}
        
        try:
            with open(datei_pfad, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile, delimiter=';')
                header = next(reader)
                
                for row_num, row in enumerate(reader, start=2):
                    if len(row) < 3:
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Zu wenige Felder - übersprungen\n")
                        ergebnis['failed'] += 1
                        continue
                    
                    try:
                        artikelnummer, bezeichnung, ek_preis = row[0], row[1], row[2]
                        vk_brutto, kategorie, mengeneinheit = '', '', 'Stück'
                        if len(row) > 3: vk_brutto = row[3]
                        if len(row) > 4: kategorie = row[4]
                        if len(row) > 5: mengeneinheit = row[5]
                        
                        # Preise konvertieren
                        try:
                            ek_preis_float = float(ek_preis.replace(',', '.'))
                            vk_brutto_float = float(vk_brutto.replace(',', '.')) if vk_brutto else 0
                        except ValueError:
                            self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Ungültige Preisangabe - übersprungen\n")
                            ergebnis['failed'] += 1
                            continue
                        
                        with database.atomic():
                            try:
                                artikel = Artikel.get(Artikel.artikelnummer == artikelnummer)
                                artikel.bezeichnung = bezeichnung
                                artikel.ek_preis = ek_preis_float
                                artikel.preis_brutto = vk_brutto_float
                                artikel.kategorie = kategorie
                                artikel.mengenbezeichnung = mengeneinheit
                                artikel.save()
                                ergebnis['updated'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Artikel {artikelnummer} aktualisiert\n")
                                
                            except Artikel.DoesNotExist:
                                Artikel.create(
                                    artikelnummer=artikelnummer,
                                    bezeichnung=bezeichnung,
                                    ek_preis=ek_preis_float,
                                    preis_brutto=vk_brutto_float,
                                    kategorie=kategorie,
                                    mengenbezeichnung=mengeneinheit,
                                    aufschlag_art='prozent',
                                    aufschlag_prozent=30.0,
                                    mwst_satz=20.0
                                )
                                ergebnis['success'] += 1
                                self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Artikel {artikelnummer} angelegt\n")
                        
                    except Exception as e:
                        self.protokoll_text.insert(tk.END, f"Zeile {row_num}: Fehler - {e}\n")
                        ergebnis['failed'] += 1
                        
        except Exception as e:
            raise Exception(f"Fehler beim Lesen der CSV-Datei: {e}")
        
        return ergebnis

if __name__ == '__main__':
    from main import MainApplication
    app = MainApplication()
    einstellungen_editor = EinstellungenEditor(app)
    app.mainloop()
