#!/usr/bin/env python3
"""
WS-WAWI26 - Modul Kundenverwaltung
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from models import Kunde, Ort, database
import tkinter.messagebox as messagebox

class KundenEditor(ttk.Frame):
    """Haupt-Editor für Kundenstammdaten."""
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        self.current_kunde = None
        self.filtered_kunden = []
        self.form_entries = {}
        self.unsaved_changes = False
        self.current_tab_index = 0
        
        # Hauptanwendung-Referenz für Callback
        self.main_app = master.master
        
        # Orte-Daten für Autovervollständigung laden
        self.orte_liste = self._lade_orte_liste()
        self.plz_zu_ort = self._lade_plz_mapping()
        self.ort_zu_plz = self._lade_ort_mapping()
        
        self._create_main_interface()
    
    def _lade_orte_liste(self):
        """Lädt eine Liste aller eindeutigen Orte."""
        try:
            orte = Ort.select(Ort.ort).distinct().order_by(Ort.ort)
            return [ort.ort for ort in orte]
        except Exception as e:
            print(f"Fehler beim Laden der Orte: {e}")
            return []
    
    def _lade_plz_mapping(self):
        """Erstellt ein Mapping von PLZ zu Ort."""
        mapping = {}
        try:
            eintraege = Ort.select().order_by(Ort.plz)
            for eintrag in eintraege:
                mapping[eintrag.plz] = eintrag.ort
        except Exception as e:
            print(f"Fehler beim PLZ-Mapping: {e}")
        return mapping
    
    def _lade_ort_mapping(self):
        """Erstellt ein Mapping von Ort zu PLZ-Liste."""
        mapping = {}
        try:
            eintraege = Ort.select().order_by(Ort.ort)
            for eintrag in eintraege:
                if eintrag.ort not in mapping:
                    mapping[eintrag.ort] = []
                mapping[eintrag.ort].append(eintrag.plz)
        except Exception as e:
            print(f"Fehler beim Ort-Mapping: {e}")
        return mapping
    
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
        """Erstellt die Registerkarte 'Kunden' mit Liste und Suche."""
        self.liste_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.liste_tab, text="Kunden")
        
        # Suchleiste
        search_frame = ttk.Frame(self.liste_tab)
        search_frame.pack(fill=X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="Suchen:").pack(side=LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side=LEFT, padx=5, fill=X, expand=YES)
        self.search_entry.bind('<KeyRelease>', self._on_search)
        
        # Kunden-Tabelle
        table_frame = ttk.Frame(self.liste_tab)
        table_frame.pack(fill=BOTH, expand=YES, padx=5, pady=5)
        
        columns = ('kundennr', 'name', 'adresse', 'kontakt')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Spaltenüberschriften
        self.tree.heading('kundennr', text='Kunden-Nr')
        self.tree.heading('name', text='Name')
        self.tree.heading('adresse', text='Adresse')
        self.tree.heading('kontakt', text='Kontakt')
        
        # Spaltenbreiten
        self.tree.column('kundennr', width=100)
        self.tree.column('name', width=200)
        self.tree.column('adresse', width=250)
        self.tree.column('kontakt', width=150)
        
        # Scrollbar für Treeview
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.bind('<Double-1>', self._on_double_click)
        
        self._load_kunden_liste()
    
    def _create_neu_tab(self):
        """Erstellt die Registerkarte 'Neu' für Kundenanlage."""
        self.neu_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.neu_tab, text="Neu")
        
        self.neu_placeholder = ttk.Label(self.neu_tab, 
                                        text="Klicken Sie hier um einen neuen Kunden anzulegen",
                                        font=("Helvetica", 12))
        self.neu_placeholder.pack(expand=YES)
    
    def _create_bearbeiten_tab(self):
        """Erstellt die Registerkarte 'Bearbeiten' für Kundenänderung."""
        self.bearbeiten_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.bearbeiten_tab, text="Bearbeiten")
        
        self.bearbeiten_placeholder = ttk.Label(self.bearbeiten_tab, 
                                               text="Wählen Sie einen Kunden aus der Liste aus",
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
            self._load_kunden_liste()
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
            if self.current_tab_index == 1:  # Neu-Tab
                self._save_new_kunde()
                return True
            elif self.current_tab_index == 2:  # Bearbeiten-Tab
                self._save_kunde()
                return True
        else:
            return True
    
    def _initialize_neu_tab(self):
        """Initialisiert den Neu-Tab mit leeren Feldern."""
        for widget in self.neu_tab.winfo_children():
            widget.destroy()
        
        self.form_entries = {}
        self.unsaved_changes = False
        self._create_kunden_form(self.neu_tab, is_new=True)
        self._enable_edit_mode()
    
    def _on_field_change(self, event=None):
        """Wird aufgerufen wenn sich ein Feld ändert."""
        self.unsaved_changes = True
    
    def _on_ort_auswahl(self, event):
        """Wird aufgerufen wenn ein Ort ausgewählt wird - füllt PLZ-Combobox."""
        ort = event.widget.get()
        if ort and ort in self.ort_zu_plz:
            plz_liste = self.ort_zu_plz[ort]
            self.form_entries['plz'].config(values=plz_liste)
            
            # Erste PLZ automatisch auswählen falls nur eine vorhanden
            if len(plz_liste) == 1:
                self.form_entries['plz'].set(plz_liste[0])
    
    def _on_plz_auswahl(self, event):
        """Wird aufgerufen wenn eine PLZ ausgewählt wird - füllt Ort-Feld."""
        plz = event.widget.get()
        if plz and plz in self.plz_zu_ort:
            ort = self.plz_zu_ort[plz]
            self.form_entries['ort'].set(ort)
    
    def _on_ort_keyrelease(self, event):
        """Autovervollständigung für Ort bei Tastatureingabe."""
        current_text = event.widget.get().lower()
        if current_text:
            # Filtere Orte die den eingegebenen Text enthalten
            filtered_orte = [ort for ort in self.orte_liste if current_text in ort.lower()]
            event.widget.config(values=filtered_orte)
        else:
            event.widget.config(values=self.orte_liste)
    
    def _on_plz_keyrelease(self, event):
        """Autovervollständigung für PLZ bei Tastatureingabe."""
        current_text = event.widget.get()
        if current_text:
            # Filtere PLZ die den eingegebenen Text enthalten
            filtered_plz = [plz for plz in self.plz_zu_ort.keys() if current_text in plz]
            event.widget.config(values=filtered_plz)
    
    def _create_kunden_form(self, parent, is_new=False):
        """Erstellt das Kunden-Formular mit Registerkarten."""
        main_container = ttk.Frame(parent)
        main_container.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        form_notebook = ttk.Notebook(main_container)
        form_notebook.pack(fill=BOTH, expand=YES)
        
        # Stammdaten-Tab
        stamm_tab = ttk.Frame(form_notebook)
        form_notebook.add(stamm_tab, text="Stammdaten")
        
        labels_stamm = [
            "Kundenummer", "Firmenname", "Fa. Erweiterung", 
            "Anrede/Titel", "Vorname", "Nachname", 
            "Straße", "Zusatz", "PLZ", "Ort", "Land"
        ]
        fields_stamm = [
            'kundennr', 'firmenname', 'firma_erweiterung',
            'anrede', 'vorname', 'nachname',
            'strasse', 'strasse_zusatz', 'plz', 'ort', 'land'
        ]
        
        self._create_form_section(stamm_tab, labels_stamm, fields_stamm, is_new)
        
        # Kontakt-Tab
        kontakt_tab = ttk.Frame(form_notebook)
        form_notebook.add(kontakt_tab, text="Kontakt")
        
        labels_kontakt = [
            "1_Telefon", "1_Name", "2_Telefon", "2_Name",
            "E-Mail", "Rechnungs-E-Mail", "Homepage"
        ]
        fields_kontakt = [
            'telefon1', 'telefon1_name', 'telefon2', 'telefon2_name',
            'email', 'email_rechnung', 'homepage'
        ]
        
        self._create_form_section(kontakt_tab, labels_kontakt, fields_kontakt, is_new)
        
        # Finanz-Tab
        finanz_tab = ttk.Frame(form_notebook)
        form_notebook.add(finanz_tab, text="Finanz")
        
        labels_finanz = ["UID-Nummer", "Sonstiges"]
        fields_finanz = ['uid_nummer', 'sonstiges']
        
        self._create_form_section(finanz_tab, labels_finanz, fields_finanz, is_new)
        
        # Optionsfelder für Finanz-Tab
        options_frame = ttk.Frame(finanz_tab)
        options_frame.grid(row=len(labels_finanz), column=0, columnspan=2, sticky=W, pady=10)
        
        self.nettopreise_var = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="Netto-Rechnung", 
                       variable=self.nettopreise_var).pack(side=LEFT, padx=5)
        
        self.kreditsperre_var = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="Kreditsperre", 
                       variable=self.kreditsperre_var).pack(side=LEFT, padx=5)
        
        # Button-Leiste
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=X, pady=(20, 5))
        
        ttk.Button(button_frame, text="Abbrechen", 
                  command=self._cancel_edit, bootstyle=SECONDARY, width=15).pack(side=LEFT, padx=5)
        
        ttk.Frame(button_frame).pack(side=LEFT, fill=X, expand=YES)
        
        if is_new:
            ttk.Button(button_frame, text="Kunde anlegen", 
                      command=self._save_new_kunde, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
        else:
            ttk.Button(button_frame, text="Änderungen speichern", 
                      command=self._save_kunde, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
        
        if not is_new and self.current_kunde:
            self.nettopreise_var.set(self.current_kunde.nettopreise)
            self.kreditsperre_var.set(self.current_kunde.kreditsperre)
    
    def _create_form_section(self, parent, labels, field_names, is_new):
        """Erstellt einen Abschnitt des Formulars."""
        for i, (label_text, field_name) in enumerate(zip(labels, field_names)):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=W, padx=5, pady=2)
            
            if field_name == 'ort':
                # Combobox für Orte mit Autovervollständigung
                ort_var = tk.StringVar()
                combobox = ttk.Combobox(parent, textvariable=ort_var, 
                                       values=self.orte_liste, width=37)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=2)
                combobox.bind('<<ComboboxSelected>>', self._on_ort_auswahl)
                combobox.bind('<KeyRelease>', self._on_ort_keyrelease)
                
                if not is_new and self.current_kunde:
                    ort_var.set(getattr(self.current_kunde, 'ort') or '')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'plz':
                # Combobox für PLZ (wird dynamisch gefüllt)
                plz_var = tk.StringVar()
                combobox = ttk.Combobox(parent, textvariable=plz_var, width=37)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=2)
                combobox.bind('<<ComboboxSelected>>', self._on_plz_auswahl)
                combobox.bind('<KeyRelease>', self._on_plz_keyrelease)
                
                if not is_new and self.current_kunde:
                    plz_var.set(getattr(self.current_kunde, 'plz') or '')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'land':
                # Combobox für Länder
                land_var = tk.StringVar(value='AT')
                laender = ['AT', 'DE', 'CH', 'IT', 'HU', 'CZ', 'SK', 'SI']
                combobox = ttk.Combobox(parent, textvariable=land_var, 
                                       values=laender, width=37)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=2)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                
                if not is_new and self.current_kunde:
                    land_var.set(getattr(self.current_kunde, 'land') or 'AT')
                
                self.form_entries[field_name] = combobox
                
            elif field_name == 'anrede':
                # Combobox für Anrede
                anrede_var = tk.StringVar()
                anreden = ['', 'Herr', 'Frau', 'Firma', 'Herr Dr.', 'Frau Dr.', 'Herr Mag.', 'Frau Mag.']
                combobox = ttk.Combobox(parent, textvariable=anrede_var, 
                                       values=anreden, width=37)
                combobox.grid(row=i, column=1, sticky=EW, padx=5, pady=2)
                combobox.bind('<<ComboboxSelected>>', self._on_field_change)
                
                if not is_new and self.current_kunde:
                    anrede_var.set(getattr(self.current_kunde, 'anrede') or '')
                
                self.form_entries[field_name] = combobox
                
            else:
                # Normales Entry-Feld für andere Felder
                entry = ttk.Entry(parent, width=40)
                entry.grid(row=i, column=1, sticky=EW, padx=5, pady=2)
                entry.bind('<KeyRelease>', self._on_field_change)
                
                if field_name == 'kundennr' and is_new:
                    entry.insert(0, self._generate_kundennr())
                    entry.config(state='readonly')
                elif not is_new and self.current_kunde:
                    value = getattr(self.current_kunde, field_name)
                    entry.insert(0, str(value) if value is not None else '')
                
                self.form_entries[field_name] = entry
        
        parent.columnconfigure(1, weight=1)
    
    def _generate_kundennr(self):
        """Generiert eine neue Kundennummer im Format K100000."""
        try:
            last_kunde = Kunde.select().order_by(Kunde.id.desc()).first()
            if last_kunde and last_kunde.kundennr.startswith('K'):
                try:
                    last_nr = int(last_kunde.kundennr[1:])
                    new_nr = last_nr + 1
                except ValueError:
                    new_nr = 100000
            else:
                new_nr = 100000
            return f"K{new_nr}"
        except:
            return "K100000"
    
    def _load_kunden_liste(self):
        """Lädt alle Kunden in die Liste."""
        self.tree.delete(*self.tree.get_children())
        self.filtered_kunden = list(Kunde.select().order_by(Kunde.nachname, Kunde.firmenname))
        
        for kunde in self.filtered_kunden:
            # Name zusammensetzen
            if kunde.firmenname:
                name = kunde.firmenname
            else:
                name = f"{kunde.vorname or ''} {kunde.nachname or ''}".strip()
            
            # Adresse zusammensetzen
            adresse = f"{kunde.strasse}, {kunde.plz} {kunde.ort}"
            
            # Kontakt zusammensetzen
            kontakt = kunde.telefon1 or kunde.email or ''
            
            self.tree.insert('', 'end', values=(
                kunde.kundennr, name, adresse, kontakt
            ), tags=(kunde.id,))
    
    def _on_search(self, event=None):
        """Filtert die Kundenliste bei Eingabe in der Suchleiste."""
        search_text = self.search_var.get().lower()
        
        if len(search_text) < 3:
            self._load_kunden_liste()
            return
        
        self.tree.delete(*self.tree.get_children())
        
        for kunde in self.filtered_kunden:
            search_fields = [
                kunde.kundennr or '',
                kunde.firmenname or '',
                kunde.vorname or '',
                kunde.nachname or '',
                kunde.strasse or '',
                kunde.plz or '',
                kunde.ort or '',
                kunde.telefon1 or '',
                kunde.email or ''
            ]
            
            if any(search_text in str(field).lower() for field in search_fields):
                name = kunde.firmenname if kunde.firmenname else f"{kunde.vorname or ''} {kunde.nachname or ''}".strip()
                adresse = f"{kunde.strasse}, {kunde.plz} {kunde.ort}"
                kontakt = kunde.telefon1 or kunde.email or ''
                
                self.tree.insert('', 'end', values=(
                    kunde.kundennr, name, adresse, kontakt
                ), tags=(kunde.id,))
    
    def _on_double_click(self, event):
        """Öffnet Kunden zum Bearbeiten bei Doppelklick."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            kunde_id = item['tags'][0]
            self._open_kunde_bearbeiten(kunde_id)
    
    def _open_kunde_bearbeiten(self, kunde_id):
        """Öffnet einen Kunden zur Bearbeitung."""
        try:
            self.current_kunde = Kunde.get_by_id(kunde_id)
            
            for widget in self.bearbeiten_tab.winfo_children():
                widget.destroy()
            
            self.form_entries = {}
            self.unsaved_changes = False
            self._create_kunden_form(self.bearbeiten_tab, is_new=False)
            
            self.nettopreise_var.set(self.current_kunde.nettopreise)
            self.kreditsperre_var.set(self.current_kunde.kreditsperre)
            
            self.notebook.select(2)
            self.notebook.tab(2, text=f"Bearbeiten: {self.current_kunde.kundennr}")
            
            self._enable_edit_mode()
            
        except Kunde.DoesNotExist:
            messagebox.showerror("Fehler", "Kunde nicht gefunden")
    
    def _save_new_kunde(self):
        """Speichert einen neuen Kunden."""
        try:
            with database.atomic():
                kunde_data = {}
                
                for field_name, entry in self.form_entries.items():
                    kunde_data[field_name] = entry.get().strip()
                
                kunde_data['nettopreise'] = self.nettopreise_var.get()
                kunde_data['kreditsperre'] = self.kreditsperre_var.get()
                
                # Pflichtfelder prüfen
                if not kunde_data['firmenname'] and not (kunde_data['vorname'] and kunde_data['nachname']):
                    messagebox.showwarning("Warnung", "Bitte Firmenname oder Vor- und Nachname angeben!")
                    return
                
                if not kunde_data['strasse'] or not kunde_data['plz'] or not kunde_data['ort']:
                    messagebox.showwarning("Warnung", "Bitte vollständige Adresse angeben!")
                    return
                
                new_kunde = Kunde.create(**kunde_data)
                messagebox.showinfo("Erfolg", f"Kunde {new_kunde.kundennr} erfolgreich angelegt!")
                
                self.notebook.select(0)
                self._load_kunden_liste()
                self.search_var.set("")
                self.unsaved_changes = False
                self._disable_edit_mode()
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Anlegen: {e}")
    
    def _save_kunde(self):
        """Speichert Änderungen an einem bestehenden Kunden."""
        if not self.current_kunde:
            return
        
        try:
            with database.atomic():
                for field_name, entry in self.form_entries.items():
                    setattr(self.current_kunde, field_name, entry.get().strip())
                
                self.current_kunde.nettopreise = self.nettopreise_var.get()
                self.current_kunde.kreditsperre = self.kreditsperre_var.get()
                self.current_kunde.save()
                
                messagebox.showinfo("Erfolg", f"Änderungen an Kunde {self.current_kunde.kundennr} gespeichert!")
                
                self.notebook.select(0)
                self._load_kunden_liste()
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
    kunden_editor = KundenEditor(app)
    app.mainloop()
