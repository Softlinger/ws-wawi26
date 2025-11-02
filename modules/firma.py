#!/usr/bin/env python3
"""
WS-WAWI26 - Modul Firmenstammdaten
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from models import Firma, database
import tkinter.messagebox as messagebox

class FirmaEditor(ttk.Frame):
    """Editor für die Firmenstammdaten."""
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Hauptanwendung-Referenz
        self.main_app = master.master
        
        # Datenbankverbindung und Firmendaten-Objekt
        self.firma_instance = self._get_firma_data()
        
        self.entries = {}
        
        # Haupt-Notebook (Registerkarten) erstellen
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=BOTH, expand=YES)
        
        # Registerkarten erstellen mit verbesserten Labels
        self._create_adresse_tab()
        self._create_kontakt_tab()
        self._create_finanz_tab()
        self._create_bank_tab()
        
        # Button-Leiste unten
        self._create_button_bar()
        
        # Initial sind die Felder nicht bearbeitbar
        self._disable_editing()

    def _create_adresse_tab(self):
        """Erstellt die Registerkarte 'Adresse'."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Adresse")
        
        # Überschrift mit besserer Lesbarkeit
        header_label = ttk.Label(tab, text="Firmenadresse", 
                                font=('Helvetica', 11, 'bold'))
        header_label.grid(row=0, column=0, columnspan=2, sticky=W, pady=(0, 10))
        
        labels = [
            "Firmenname*", "Zusatz", "Straße*", "PLZ*", "Ort*",
            "UID-Nummer", "Firmenbuchnummer", "Steuernummer"
        ]
        fields = [
            'firmenname', 'firmenzusatz', 'strasse', 'plz', 'ort',
            'uid_nummer', 'firmenbuchnummer', 'steuernummer'
        ]
        
        self._create_form_fields(tab, labels, fields, start_row=1)


    def _get_firma_data(self):
        """Lädt den Firmendatensatz oder erstellt einen leeren mit Default-Werten."""
        try:
            # Versuche, den ersten (einzigen) Datensatz zu laden
            firma = Firma.get()
            print(f"Firmendaten geladen: {firma.firmenname}")
            return firma
        except Firma.DoesNotExist:
            # Falls kein Datensatz existiert, erstelle einen neuen mit Default-Werten
            print("Keine Firmendaten gefunden. Lege neuen Datensatz an...")
            firma = Firma.create(
                firmenname="Meine Firma GmbH",
                strasse="Musterstraße 1",
                plz="1234",
                ort="Musterstadt",
                mwst_satz_1=20.0
            )
            print(f"Neue Firma erstellt mit ID: {firma.id}")
            return firma
        except Exception as e:
            print(f"Fehler beim Laden der Firmendaten: {e}")
            # Fallback: Neuen Datensatz erstellen
            return Firma.create(
                firmenname="Fehler-Fallback",
                strasse="", plz="", ort="", mwst_satz_1=20.0
            )



    def _create_kontakt_tab(self):
        """Erstellt die Registerkarte 'Kontakt'."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Kontakt")
        
        labels = [
            "Telefon 1", "Telefon 2", "Fax", "Info-Email",
            "Rechnungs-Email", "Buchhaltungs-Email"
        ]
        fields = [
            'telefon1', 'telefon2', 'fax', 'email_info',
            'email_rechnung', 'email_buchhaltung'
        ]
        
        self._create_form_fields(tab, labels, fields)

    def _create_finanz_tab(self):
        """Erstellt die Registerkarte 'Finanz' mit Mehrwertsteuer."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Finanz")
        
        labels = ["Mehrwertsteuer Satz 1 [%]", "Satz 2 [%]", "Satz 3 [%]", "Satz 4 [%]"]
        fields = ['mwst_satz_1', 'mwst_satz_2', 'mwst_satz_3', 'mwst_satz_4']
        
        self._create_form_fields(tab, labels, fields)

    def _create_bank_tab(self):
        """Erstellt die Registerkarte 'Bank'."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Bank")
        
        # Konto 1
        ttk.Label(tab, text="Konto 1", font='-size 10 -weight bold').grid(row=0, column=0, sticky=W, pady=(10, 5))
        labels_konto1 = ["Bankleitzahl", "IBAN", "Kontowortlaut"]
        fields_konto1 = ['konto1_blz', 'konto1_iban', 'konto1_wortlaut']
        self._create_form_fields(tab, labels_konto1, fields_konto1, start_row=1)
        
        # Konto 2
        ttk.Label(tab, text="Konto 2", font='-size 10 -weight bold').grid(row=10, column=0, sticky=W, pady=(20, 5))
        labels_konto2 = ["Bankleitzahl", "IBAN", "Kontowortlaut"]
        fields_konto2 = ['konto2_blz', 'konto2_iban', 'konto2_wortlaut']
        self._create_form_fields(tab, labels_konto2, fields_konto2, start_row=11)

    def _create_form_fields(self, parent, labels, field_names, start_row=0):
        """Hilfsfunktion zum Erstellen von Label/Entry-Paaren in einem Grid."""
        for i, (label_text, field_name) in enumerate(zip(labels, field_names)):
            row = start_row + i
            # Label (UNVERÄNDERT lassen)
            ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky=W, padx=5, pady=2)
            
            # Entry-Feld mit VERBESSERTER LESBARKEIT
            entry = ttk.Entry(parent, width=40, font=('Segoe UI', 10))
            
            # Wichtige Änderung: Bessere Textfarbe für bessere Lesbarkeit
            # Konfiguriere den Entry-Style für dunklen Text
            entry.configure(foreground='#000000')  # Schwarz für maximale Lesbarkeit
            
            entry.grid(row=row, column=1, sticky=EW, padx=5, pady=2)
            
            # Feldwert einfügen (mit Formatierung für Dezimalzahlen)
            field_value = getattr(self.firma_instance, field_name)
            if field_name.startswith('mwst_satz_'):
                # Dezimalzahlen korrekt formatieren
                entry.insert(0, str(field_value) if field_value is not None else "0")
            else:
                entry.insert(0, str(field_value) if field_value is not None else '')
            
            self.entries[field_name] = entry
        
        # Spalte 1 soll expandieren
        parent.columnconfigure(1, weight=1)

    def _create_button_bar(self):
        """Erstellt die Button-Leiste mit 'Ändern' und 'Speichern'."""
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=X, pady=10)
        
        # 'Ändern' Button - Setzt Felder auf bearbeitbar
        ttk.Button(
            button_frame,
            text="Ändern",
            command=self._enable_editing,
            bootstyle=SECONDARY
        ).pack(side=LEFT, padx=5)
        
        # 'Speichern' Button - Speichert Daten in DB
        ttk.Button(
            button_frame,
            text="Speichern",
            command=self._save_data,
            bootstyle=PRIMARY
        ).pack(side=LEFT, padx=5)

    def _enable_editing(self):
        """Aktiviert alle Eingabefelder zum Bearbeiten."""
        for entry in self.entries.values():
            entry.config(state=NORMAL)
            # Textfarbe auch im bearbeitbaren Modus sicherstellen
            entry.configure(foreground='#000000')
        
        # Bearbeitungsmodus aktivieren
        if hasattr(self.main_app, 'set_edit_mode'):
            self.main_app.set_edit_mode(True)

    def _disable_editing(self):
        """Deaktiviert alle Eingabefelder (schreibgeschützt)."""
        for entry in self.entries.values():
            entry.config(state=DISABLED)
            # Textfarbe auch im schreibgeschützten Modus sicherstellen
            entry.configure(foreground='#000000')
        
        # Bearbeitungsmodus deaktivieren
        if hasattr(self.main_app, 'set_edit_mode'):
            self.main_app.set_edit_mode(False)

    def _save_data(self):
        """Speichert die Daten aus den Feldern in der Datenbank."""
        try:
            with database.atomic():
                for field_name, entry_widget in self.entries.items():
                    # Holen des neuen Wertes aus dem Entry-Feld
                    new_value = entry_widget.get()
                    
                    # Spezielle Behandlung für Dezimalfelder (MWST-Sätze)
                    if field_name.startswith('mwst_satz_'):
                        if new_value.strip() == '':
                            new_value = None
                        else:
                            try:
                                new_value = float(new_value)
                            except ValueError:
                                new_value = 0.0
                    
                    # Setzen des Attributes auf der Model-Instanz
                    setattr(self.firma_instance, field_name, new_value)
                
                # Speichern der Instanz in der Datenbank
                self.firma_instance.save()
            
            # Nach dem Speichern Felder wieder deaktivieren
            self._disable_editing()
            
            # Erfolgsmeldung anzeigen
            messagebox.showinfo("Erfolg", "Firmendaten erfolgreich gespeichert!")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern: {e}")

# Modul kann auch eigenständig ausgeführt werden
if __name__ == '__main__':
    from main import MainApplication
    app = MainApplication()
    firma_editor = FirmaEditor(app)
    app.mainloop()
