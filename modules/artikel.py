#!/usr/bin/env python3
"""
WS-WAWI26 - Modul Artikelverwaltung
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from models import Artikel, Lieferant, Kategorie, database
import tkinter.messagebox as messagebox

class ArtikelEditor(ttk.Frame):
    """Haupt-Editor für Artikelstammdaten."""
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        self.current_artikel = None
        self.filtered_artikel = []
        self.form_entries = {}
        self.unsaved_changes = False
        self.current_tab_index = 0
        
        # Hauptanwendung-Referenz für Callback
        self.main_app = master.master
        
        # Standard-Mengenbezeichnungen
        self.mengen_options = ['Stück', 'Meter', 'Liter', 'kg', 'Std', 'Packung', 'Paar']
        
        # MWST-Sätze aus Firmenstammdaten laden
        self.mwst_saetze = self._lade_mwst_saetze()
        
        # Kategorien aus Datenbank laden
        self.kategorien_liste = self._lade_kategorien()
        
        self._create_main_interface()
    
    def _lade_mwst_saetze(self):
        """Lädt die MWST-Sätze aus den Firmenstammdaten."""
        try:
            from models import Firma
            firma = Firma.get()
            mwst_saetze = []
            
            if firma.mwst_satz_1 and firma.mwst_satz_1 > 0:
                mwst_saetze.append(f"{firma.mwst_satz_1}%")
            if firma.mwst_satz_2 and firma.mwst_satz_2 > 0:
                mwst_saetze.append(f"{firma.mwst_satz_2}%")
            if firma.mwst_satz_3 and firma.mwst_satz_3 > 0:
                mwst_saetze.append(f"{firma.mwst_satz_3}%")
            if firma.mwst_satz_4 and firma.mwst_satz_4 > 0:
                mwst_saetze.append(f"{firma.mwst_satz_4}%")
            
            if not mwst_saetze:
                mwst_saetze = ['20%', '10%', '13%', '0%']
            
            return mwst_saetze
            
        except Exception:
            return ['20%', '10%', '13%', '0%']
    
    def _lade_kategorien(self):
        """Lädt die Kategorien aus der Datenbank."""
        try:
            kategorien = [k.name for k in Kategorie.select().order_by(Kategorie.name)]
            return kategorien
        except Exception:
            return []
    
    def _enable_edit_mode(self):
        """Aktiviert den Bearbeitungsmodus."""
        if hasattr(self.main_app, 'set_edit_mode'):
            self.main_app.set_edit_mode(True)
    
    def _disable_edit_mode(self):
        """Deaktiviert den Bearbeitungsmodus."""
        if hasattr(self.main_app, 'set_edit_mode'):
            self.main_app.set_edit_mode(False)
    
    def _create_main_interface(self):
        """Erstellt die Hauptoberfläche mit Notebook."""
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=BOTH, expand=YES)
        
        self._create_liste_tab()
        self._create_neu_tab()
        self._create_bearbeiten_tab()
        
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.notebook.select(0)
    
    def _create_liste_tab(self):
        """Erstellt die Registerkarte 'Artikel' mit Liste und Suche."""
        self.liste_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.liste_tab, text="Artikel")
        
        # Suchleiste
        search_frame = ttk.Frame(self.liste_tab)
        search_frame.pack(fill=X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="Suchen:").pack(side=LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side=LEFT, padx=5, fill=X, expand=YES)
        self.search_entry.bind('<KeyRelease>', self._on_search)
        
        # Artikel-Tabelle
        table_frame = ttk.Frame(self.liste_tab)
        table_frame.pack(fill=BOTH, expand=YES, padx=5, pady=5)
        
        columns = ('artikelnummer', 'bezeichnung', 'kategorie', 'preis_brutto', 'lagerbestand')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Spaltenüberschriften
        self.tree.heading('artikelnummer', text='Artikel-Nr')
        self.tree.heading('bezeichnung', text='Bezeichnung')
        self.tree.heading('kategorie', text='Kategorie')
        self.tree.heading('preis_brutto', text='VK-Preis Brutto')
        self.tree.heading('lagerbestand', text='Lager')
        
        # Spaltenbreiten
        self.tree.column('artikelnummer', width=100)
        self.tree.column('bezeichnung', width=250)
        self.tree.column('kategorie', width=120)
        self.tree.column('preis_brutto', width=100)
        self.tree.column('lagerbestand', width=80)
        
        # Scrollbar für Treeview
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.bind('<Double-1>', self._on_double_click)
        
        self._load_artikel_liste()
    
    def _create_neu_tab(self):
        """Erstellt die Registerkarte 'Neu' für Artikelanlage."""
        self.neu_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.neu_tab, text="Neu")
        
        self.neu_placeholder = ttk.Label(self.neu_tab, 
                                        text="Klicken Sie hier um einen neuen Artikel anzulegen",
                                        font=("Helvetica", 12))
        self.neu_placeholder.pack(expand=YES)
    
    def _create_bearbeiten_tab(self):
        """Erstellt die Registerkarte 'Bearbeiten' für Artikeländerung."""
        self.bearbeiten_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.bearbeiten_tab, text="Bearbeiten")
        
        self.bearbeiten_placeholder = ttk.Label(self.bearbeiten_tab, 
                                               text="Wählen Sie einen Artikel aus der Liste aus",
                                               font=("Helvetica", 12))
        self.bearbeiten_placeholder.pack(expand=YES)
    
    def _on_tab_changed(self, event):
        """Wird aufgerufen wenn eine andere Registerkarte ausgewählt wird."""
        new_tab_index = self.notebook.index(self.notebook.select())
        
        if self.unsaved_changes and new_tab_index != self.current_tab_index:
            if not self._confirm_unsaved_changes():
                self.notebook.select(self.current_tab_index)
                return
        
        if new_tab_index == 1:  # Neu-Tab
            self._initialize_neu_tab()
        elif new_tab_index == 0:  # Liste-Tab
            self._load_artikel_liste()
            self._disable_edit_mode()
        
        self.current_tab_index = new_tab_index
        self.unsaved_changes = False
    
    def _confirm_unsaved_changes(self):
        """Fragt den Benutzer bei ungespeicherten Änderungen."""
        result = messagebox.askyesnocancel(
            "Ungespeicherte Änderungen",
            "Es gibt ungespeicherte Änderungen. Möchten Sie speichern?",
            detail="'Ja' speichert die Änderungen, 'Nein' verwirft sie, 'Abbrechen' bleibt auf der aktuellen Seite."
        )
        
        if result is None:
            return False
        elif result:
            if self.current_tab_index == 1:
                self._save_new_artikel()
                return True
            elif self.current_tab_index == 2:
                self._save_artikel()
                return True
        else:
            return True
    
    def _initialize_neu_tab(self):
        """Initialisiert den Neu-Tab mit leeren Feldern."""
        for widget in self.neu_tab.winfo_children():
            widget.destroy()
        
        self.form_entries = {}
        self.unsaved_changes = False
        self._create_artikel_form(self.neu_tab, is_new=True)
        self._enable_edit_mode()
    
    def _on_field_change(self, event=None):
        """Wird aufgerufen wenn sich ein Feld ändert."""
        self.unsaved_changes = True
        self._berechne_preise()
    
    def _create_artikel_form(self, parent, is_new=False):
        """Erstellt das Artikel-Formular mit Registerkarten."""
        main_container = ttk.Frame(parent)
        main_container.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        form_notebook = ttk.Notebook(main_container)
        form_notebook.pack(fill=BOTH, expand=YES)
        
        # Stammdaten-Tab
        stamm_tab = ttk.Frame(form_notebook)
        form_notebook.add(stamm_tab, text="Stammdaten")
        
        labels_stamm = [
            "Artikelnummer", "Artikelbezeichnung*", "Artikelbeschreibung",
            "Mengenbezeichnung", "MWST-Satz", "Kategorie", "Hersteller", "Lieferant"
        ]
        fields_stamm = [
            'artikelnummer', 'bezeichnung', 'beschreibung',
            'mengenbezeichnung', 'mwst_satz', 'kategorie', 'hersteller', 'lieferant'
        ]
        
        self._create_stamm_section(stamm_tab, labels_stamm, fields_stamm, is_new)
        
        # Kalkulation-Tab
        kalkulation_tab = ttk.Frame(form_notebook)
        form_notebook.add(kalkulation_tab, text="Kalkulation")
        
        self._create_kalkulation_section(kalkulation_tab, is_new)
        
        # Lager-Tab
        lager_tab = ttk.Frame(form_notebook)
        form_notebook.add(lager_tab, text="Lager")
        
        labels_lager = ["Lagerbestand", "Mindestbestand"]
        fields_lager = ['lagerbestand', 'mindestbestand']
        
        self._create_form_section(lager_tab, labels_lager, fields_lager, is_new)
        
        # Button-Leiste
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=X, pady=(20, 5))
        
        ttk.Button(button_frame, text="Abbrechen", 
                  command=self._cancel_edit, bootstyle=SECONDARY, width=15).pack(side=LEFT, padx=5)
        
        ttk.Frame(button_frame).pack(side=LEFT, fill=X, expand=YES)
        
        if is_new:
            ttk.Button(button_frame, text="Artikel anlegen", 
                      command=self._save_new_artikel, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
        else:
            ttk.Button(button_frame, text="Änderungen speichern", 
                      command=self._save_artikel, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
    
    def _create_stamm_section(self, parent, labels, field_names, is_new):
        """Erstellt den Stammdaten-Abschnitt mit speziellen Widgets."""
        for i, (label_text, field_name) in enumerate(zip(labels, field_names)):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=W, padx=5, pady=3)
            
            if field_name == 'mengenbezeichnung':
                # Combobox für Mengenbezeichnung
                mengen_var = tk.StringVar()
                combobox = ttk.Combobox(parent, textvariable=mengen_var, 
                                       values=self.mengen_options, width=47)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                combobox.bind('<KeyRelease>', self._on_field_change)
                
                if not is_new and self.current_artikel:
                    mengen_var.set(self.current_artikel.mengenbezeichnung)
                else:
                    mengen_var.set('Stück')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'mwst_satz':
                # Combobox für MWST-Sätze
                mwst_var = tk.StringVar()
                combobox = ttk.Combobox(parent, textvariable=mwst_var, 
                                       values=self.mwst_saetze, width=47)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                combobox.bind('<KeyRelease>', self._on_field_change)
                
                if not is_new and self.current_artikel:
                    mwst_var.set(f"{self.current_artikel.mwst_satz}%")
                else:
                    mwst_var.set('20%')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'kategorie':
                # Combobox für Kategorien
                kategorie_var = tk.StringVar()
                combobox = ttk.Combobox(parent, textvariable=kategorie_var, 
                                       values=self.kategorien_liste, width=47)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                combobox.bind('<KeyRelease>', self._on_field_change)
                
                if not is_new and self.current_artikel:
                    kategorie_var.set(self.current_artikel.kategorie or '')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'lieferant':
                # Combobox für Lieferanten
                lieferant_var = tk.StringVar()
                lieferanten = [l.firmenname for l in Lieferant.select()]
                combobox = ttk.Combobox(parent, textvariable=lieferant_var, 
                                       values=lieferanten, width=47)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                combobox.bind('<KeyRelease>', self._on_field_change)
                
                if not is_new and self.current_artikel and self.current_artikel.lieferant:
                    lieferant_var.set(self.current_artikel.lieferant.firmenname)
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'beschreibung':
                # Textfeld für Beschreibung
                text_widget = tk.Text(parent, width=50, height=4)
                text_widget.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                text_widget.bind('<KeyRelease>', self._on_field_change)
                
                if not is_new and self.current_artikel:
                    text_widget.insert('1.0', self.current_artikel.beschreibung or '')
                
                self.form_entries[field_name] = text_widget
                
            else:
                # Normales Entry-Feld
                entry = ttk.Entry(parent, width=50)
                entry.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                entry.bind('<KeyRelease>', self._on_field_change)
                
                if field_name == 'artikelnummer' and is_new:
                    entry.insert(0, self._generate_artikelnummer())
                    entry.config(state='readonly')
                elif not is_new and self.current_artikel:
                    value = getattr(self.current_artikel, field_name)
                    entry.insert(0, str(value) if value is not None else '')
                
                self.form_entries[field_name] = entry
        
        parent.columnconfigure(1, weight=1)
    
    def _create_kalkulation_section(self, parent, is_new):
        """Erstellt den Kalkulations-Abschnitt mit beiden Aufschlagsoptionen."""
        # Einkaufspreis
        ttk.Label(parent, text="Einkaufspreis (EK) [€]:").grid(row=0, column=0, sticky=W, padx=5, pady=3)
        self.ek_entry = ttk.Entry(parent, width=20)
        self.ek_entry.grid(row=0, column=1, sticky=W, padx=5, pady=3)
        self.ek_entry.bind('<KeyRelease>', self._on_field_change)
        
        # Aufschlagsart Auswahl
        ttk.Label(parent, text="Aufschlagsart:").grid(row=1, column=0, sticky=W, padx=5, pady=3)
        self.aufschlag_art_var = tk.StringVar(value='prozent')
        
        aufschlag_frame = ttk.Frame(parent)
        aufschlag_frame.grid(row=1, column=1, sticky=W, padx=5, pady=3)
        
        ttk.Radiobutton(aufschlag_frame, text="Prozentual", 
                       variable=self.aufschlag_art_var, value='prozent',
                       command=self._on_aufschlag_art_change).pack(side=LEFT, padx=5)
        ttk.Radiobutton(aufschlag_frame, text="Fixbetrag", 
                       variable=self.aufschlag_art_var, value='fix',
                       command=self._on_aufschlag_art_change).pack(side=LEFT, padx=5)
        
        # Aufschlag-Felder
        ttk.Label(parent, text="Aufschlag:").grid(row=2, column=0, sticky=W, padx=5, pady=3)
        
        self.aufschlag_frame = ttk.Frame(parent)
        self.aufschlag_frame.grid(row=2, column=1, sticky=W, padx=5, pady=3)
        
        # Prozentualer Aufschlag
        self.aufschlag_prozent_entry = ttk.Entry(self.aufschlag_frame, width=10)
        self.aufschlag_prozent_entry.pack(side=LEFT, padx=5)
        self.aufschlag_prozent_entry.bind('<KeyRelease>', self._on_field_change)
        ttk.Label(self.aufschlag_frame, text="%").pack(side=LEFT, padx=5)
        
        # Fixer Aufschlag
        self.aufschlag_fix_entry = ttk.Entry(self.aufschlag_frame, width=10)
        self.aufschlag_fix_entry.pack(side=LEFT, padx=5)
        self.aufschlag_fix_entry.bind('<KeyRelease>', self._on_field_change)
        ttk.Label(self.aufschlag_frame, text="€").pack(side=LEFT, padx=5)
        self.aufschlag_fix_entry.pack_forget()
        
        # Ergebnisse
        ttk.Separator(parent, orient=HORIZONTAL).grid(row=3, column=0, columnspan=2, sticky=EW, pady=10)
        
        ttk.Label(parent, text="Verkaufspreis Netto [€]:", font=('Helvetica', 9, 'bold')).grid(row=4, column=0, sticky=W, padx=5, pady=3)
        self.netto_label = ttk.Label(parent, text="0,00", font=('Helvetica', 9, 'bold'), foreground='blue')
        self.netto_label.grid(row=4, column=1, sticky=W, padx=5, pady=3)
        
        ttk.Label(parent, text="Verkaufspreis Brutto [€]:", font=('Helvetica', 9, 'bold')).grid(row=5, column=0, sticky=W, padx=5, pady=3)
        self.brutto_label = ttk.Label(parent, text="0,00", font=('Helvetica', 9, 'bold'), foreground='green')
        self.brutto_label.grid(row=5, column=1, sticky=W, padx=5, pady=3)
        
        # Werte setzen
        if not is_new and self.current_artikel:
            self.ek_entry.insert(0, str(self.current_artikel.ek_preis))
            self.aufschlag_art_var.set(self.current_artikel.aufschlag_art)
            
            if self.current_artikel.aufschlag_art == 'prozent':
                self.aufschlag_prozent_entry.insert(0, str(self.current_artikel.aufschlag_prozent))
            else:
                self.aufschlag_fix_entry.insert(0, str(self.current_artikel.aufschlag_fix))
            
            self._on_aufschlag_art_change()
            self.netto_label.config(text=f"{self.current_artikel.preis_netto:.2f}")
            self.brutto_label.config(text=f"{self.current_artikel.preis_brutto:.2f}")
        else:
            self.aufschlag_prozent_entry.insert(0, "30")
            self._on_aufschlag_art_change()
        
        self.form_entries['ek_preis'] = self.ek_entry
        self.form_entries['aufschlag_prozent'] = self.aufschlag_prozent_entry
        self.form_entries['aufschlag_fix'] = self.aufschlag_fix_entry
    
    def _on_aufschlag_art_change(self):
        """Wechselt zwischen prozentualem und fixem Aufschlag."""
        if self.aufschlag_art_var.get() == 'prozent':
            self.aufschlag_prozent_entry.pack(side=LEFT, padx=5)
            self.aufschlag_fix_entry.pack_forget()
        else:
            self.aufschlag_prozent_entry.pack_forget()
            self.aufschlag_fix_entry.pack(side=LEFT, padx=5)
        
        self._berechne_preise()
    
    # ... Rest des Codes (Fortsetzung folgt)
    def _create_form_section(self, parent, labels, field_names, is_new):
        """Erstellt einen normalen Formular-Abschnitt."""
        for i, (label_text, field_name) in enumerate(zip(labels, field_names)):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=W, padx=5, pady=3)
            entry = ttk.Entry(parent, width=50)
            entry.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
            entry.bind('<KeyRelease>', self._on_field_change)
            
            if not is_new and self.current_artikel:
                value = getattr(self.current_artikel, field_name)
                entry.insert(0, str(value) if value is not None else '')
            
            self.form_entries[field_name] = entry
        
        parent.columnconfigure(1, weight=1)
    
    def _berechne_preise(self):
        """Berechnet die Preise basierend auf Aufschlagsart."""
        try:
            ek_preis = float(self.ek_entry.get() or 0)
            
            if self.aufschlag_art_var.get() == 'prozent':
                aufschlag = float(self.aufschlag_prozent_entry.get() or 0)
                preis_netto = ek_preis * (1 + aufschlag / 100)
            else:
                aufschlag = float(self.aufschlag_fix_entry.get() or 0)
                preis_netto = ek_preis + aufschlag
            
            # MWST-Satz aus Combobox extrahieren
            mwst_text = self.form_entries['mwst_satz'].get()
            mwst_satz = float(mwst_text.replace('%', '')) if mwst_text else 0
            
            preis_brutto = preis_netto * (1 + mwst_satz / 100)
            
            self.netto_label.config(text=f"{preis_netto:.2f}")
            self.brutto_label.config(text=f"{preis_brutto:.2f}")
            
        except ValueError:
            self.netto_label.config(text="0,00")
            self.brutto_label.config(text="0,00")
    
    def _generate_artikelnummer(self):
        """Generiert eine neue Artikelnummer im Format ART10000."""
        try:
            last_artikel = Artikel.select().order_by(Artikel.id.desc()).first()
            if last_artikel and last_artikel.artikelnummer.startswith('ART'):
                try:
                    last_nr = int(last_artikel.artikelnummer[3:])
                    new_nr = last_nr + 1
                except ValueError:
                    new_nr = 10000
            else:
                new_nr = 10000
            return f"ART{new_nr}"
        except:
            return "ART10000"
    
    def _load_artikel_liste(self):
        """Lädt alle Artikel in die Liste."""
        self.tree.delete(*self.tree.get_children())
        self.filtered_artikel = list(Artikel.select().order_by(Artikel.bezeichnung))
        
        for artikel in self.filtered_artikel:
            self.tree.insert('', 'end', values=(
                artikel.artikelnummer,
                artikel.bezeichnung,
                artikel.kategorie or '',
                f"{artikel.preis_brutto:.2f} €",
                f"{artikel.lagerbestand} {artikel.mengenbezeichnung}"
            ), tags=(artikel.id,))
    
    def _on_search(self, event=None):
        """Filtert die Artikeliste bei Eingabe in der Suchleiste."""
        search_text = self.search_var.get().lower()
        
        if len(search_text) < 3:
            self._load_artikel_liste()
            return
        
        self.tree.delete(*self.tree.get_children())
        
        for artikel in self.filtered_artikel:
            search_fields = [
                artikel.artikelnummer or '',
                artikel.bezeichnung or '',
                artikel.beschreibung or '',
                artikel.kategorie or '',
                artikel.hersteller or ''
            ]
            
            if any(search_text in str(field).lower() for field in search_fields):
                self.tree.insert('', 'end', values=(
                    artikel.artikelnummer,
                    artikel.bezeichnung,
                    artikel.kategorie or '',
                    f"{artikel.preis_brutto:.2f} €",
                    f"{artikel.lagerbestand} {artikel.mengenbezeichnung}"
                ), tags=(artikel.id,))
    
    def _on_double_click(self, event):
        """Öffnet Artikel zum Bearbeiten bei Doppelklick."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            artikel_id = item['tags'][0]
            self._open_artikel_bearbeiten(artikel_id)
    
    def _open_artikel_bearbeiten(self, artikel_id):
        """Öffnet einen Artikel zur Bearbeitung."""
        try:
            self.current_artikel = Artikel.get_by_id(artikel_id)
            
            for widget in self.bearbeiten_tab.winfo_children():
                widget.destroy()
            
            self.form_entries = {}
            self.unsaved_changes = False
            self._create_artikel_form(self.bearbeiten_tab, is_new=False)
            
            self.notebook.select(2)
            self.notebook.tab(2, text=f"Bearbeiten: {self.current_artikel.artikelnummer}")
            
            self._enable_edit_mode()
            
        except Artikel.DoesNotExist:
            messagebox.showerror("Fehler", "Artikel nicht gefunden")
    
    def _save_new_artikel(self):
        """Speichert einen neuen Artikel."""
        try:
            with database.atomic():
                artikel_data = {}
                
                for field_name, widget in self.form_entries.items():
                    if field_name == 'beschreibung':
                        artikel_data[field_name] = widget.get('1.0', 'end-1c').strip()
                    else:
                        artikel_data[field_name] = widget.get().strip()
                
                # MWST-Satz verarbeiten
                if 'mwst_satz' in artikel_data:
                    mwst_text = artikel_data['mwst_satz']
                    artikel_data['mwst_satz'] = float(mwst_text.replace('%', '')) if mwst_text else 20.0
                
                # Lieferant aus Namen finden
                if 'lieferant' in artikel_data and artikel_data['lieferant']:
                    lieferant_name = artikel_data['lieferant']
                    try:
                        lieferant = Lieferant.get(Lieferant.firmenname == lieferant_name)
                        artikel_data['lieferant'] = lieferant
                    except Lieferant.DoesNotExist:
                        artikel_data['lieferant'] = None
                else:
                    artikel_data['lieferant'] = None
                
                # Aufschlagsart und Werte setzen
                artikel_data['aufschlag_art'] = self.aufschlag_art_var.get()
                
                if artikel_data['aufschlag_art'] == 'prozent':
                    artikel_data['aufschlag_prozent'] = float(artikel_data.get('aufschlag_prozent', 0) or 0)
                    artikel_data['aufschlag_fix'] = 0
                else:
                    artikel_data['aufschlag_fix'] = float(artikel_data.get('aufschlag_fix', 0) or 0)
                    artikel_data['aufschlag_prozent'] = 0
                
                # Preise berechnen
                try:
                    ek_preis = float(artikel_data.get('ek_preis', 0) or 0)
                    mwst_satz = float(artikel_data.get('mwst_satz', 0) or 0)
                    
                    if artikel_data['aufschlag_art'] == 'prozent':
                        aufschlag = float(artikel_data.get('aufschlag_prozent', 0) or 0)
                        artikel_data['preis_netto'] = ek_preis * (1 + aufschlag / 100)
                    else:
                        aufschlag = float(artikel_data.get('aufschlag_fix', 0) or 0)
                        artikel_data['preis_netto'] = ek_preis + aufschlag
                    
                    artikel_data['preis_brutto'] = artikel_data['preis_netto'] * (1 + mwst_satz / 100)
                except ValueError:
                    artikel_data['preis_netto'] = 0
                    artikel_data['preis_brutto'] = 0
                
                # Pflichtfelder prüfen
                if not artikel_data['bezeichnung']:
                    messagebox.showwarning("Warnung", "Bitte Artikelbezeichnung angeben!")
                    return
                
                new_artikel = Artikel.create(**artikel_data)
                messagebox.showinfo("Erfolg", f"Artikel {new_artikel.artikelnummer} erfolgreich angelegt!")
                
                self.notebook.select(0)
                self._load_artikel_liste()
                self.search_var.set("")
                self.unsaved_changes = False
                self._disable_edit_mode()
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Anlegen: {e}")
    
    def _save_artikel(self):
        """Speichert Änderungen an einem bestehenden Artikel."""
        if not self.current_artikel:
            return
        
        try:
            with database.atomic():
                for field_name, widget in self.form_entries.items():
                    if field_name == 'beschreibung':
                        new_value = widget.get('1.0', 'end-1c').strip()
                    else:
                        new_value = widget.get().strip()
                    
                    if field_name == 'mwst_satz':
                        new_value = float(new_value.replace('%', '')) if new_value else 20.0
                    
                    elif field_name == 'lieferant' and new_value:
                        try:
                            lieferant = Lieferant.get(Lieferant.firmenname == new_value)
                            setattr(self.current_artikel, field_name, lieferant)
                            continue
                        except Lieferant.DoesNotExist:
                            setattr(self.current_artikel, field_name, None)
                            continue
                    
                    setattr(self.current_artikel, field_name, new_value)
                
                # Aufschlagsart und Werte setzen
                self.current_artikel.aufschlag_art = self.aufschlag_art_var.get()
                
                if self.current_artikel.aufschlag_art == 'prozent':
                    self.current_artikel.aufschlag_prozent = float(self.aufschlag_prozent_entry.get() or 0)
                    self.current_artikel.aufschlag_fix = 0
                else:
                    self.current_artikel.aufschlag_fix = float(self.aufschlag_fix_entry.get() or 0)
                    self.current_artikel.aufschlag_prozent = 0
                
                # Preise neu berechnen
                try:
                    ek_preis = float(self.current_artikel.ek_preis or 0)
                    mwst_satz = float(self.current_artikel.mwst_satz or 0)
                    
                    if self.current_artikel.aufschlag_art == 'prozent':
                        aufschlag = float(self.current_artikel.aufschlag_prozent or 0)
                        self.current_artikel.preis_netto = ek_preis * (1 + aufschlag / 100)
                    else:
                        aufschlag = float(self.current_artikel.aufschlag_fix or 0)
                        self.current_artikel.preis_netto = ek_preis + aufschlag
                    
                    self.current_artikel.preis_brutto = self.current_artikel.preis_netto * (1 + mwst_satz / 100)
                except ValueError:
                    self.current_artikel.preis_netto = 0
                    self.current_artikel.preis_brutto = 0
                
                self.current_artikel.save()
                messagebox.showinfo("Erfolg", f"Änderungen an Artikel {self.current_artikel.artikelnummer} gespeichert!")
                
                self.notebook.select(0)
                self._load_artikel_liste()
                self.unsaved_changes = False
                self._disable_edit_mode()
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern: {e}")
    
    def _cancel_edit(self):
        """Bricht die Bearbeitung ab und kehrt zur Liste zurück."""
        if self.unsaved_changes:
            if messagebox.askyesno("Änderungen verwerfen", 
                                 "Möchten Sie die ungespeicherten Änderungen verwerfen?"):
                self.notebook.select(0)
                self.unsaved_changes = False
                self._disable_edit_mode()
        else:
            self.notebook.select(0)
            self._disable_edit_mode()

if __name__ == '__main__':
    from main import MainApplication
    app = MainApplication()
    artikel_editor = ArtikelEditor(app)
    app.mainloop()
