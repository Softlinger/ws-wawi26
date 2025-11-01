#!/usr/bin/env python3
"""
WS-WAWI26 - Modul Lieferantenverwaltung
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from models import Lieferant, database
import tkinter.messagebox as messagebox

class LieferantenEditor(ttk.Frame):
    """Haupt-Editor für Lieferantenstammdaten."""
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        self.current_lieferant = None
        self.filtered_lieferanten = []
        self.form_entries = {}
        self.unsaved_changes = False
        self.current_tab_index = 0
        
        # Hauptanwendung-Referenz für Callback
        self.main_app = master.master
        
        self._create_main_interface()
    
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
        
        # Event-Handler für Tab-Wechsel
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        
        self.notebook.select(0)
    
    def _create_liste_tab(self):
        """Erstellt die Registerkarte 'Lieferanten' mit Liste und Suche."""
        self.liste_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.liste_tab, text="Lieferanten")
        
        # Suchleiste
        search_frame = ttk.Frame(self.liste_tab)
        search_frame.pack(fill=X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="Suchen:").pack(side=LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side=LEFT, padx=5, fill=X, expand=YES)
        self.search_entry.bind('<KeyRelease>', self._on_search)
        
        # Lieferanten-Tabelle
        table_frame = ttk.Frame(self.liste_tab)
        table_frame.pack(fill=BOTH, expand=YES, padx=5, pady=5)
        
        columns = ('lieferantennr', 'name', 'adresse', 'kontakt', 'kategorie')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Spaltenüberschriften
        self.tree.heading('lieferantennr', text='Lieferanten-Nr')
        self.tree.heading('name', text='Name')
        self.tree.heading('adresse', text='Adresse')
        self.tree.heading('kontakt', text='Kontakt')
        self.tree.heading('kategorie', text='Kategorie')
        
        # Spaltenbreiten
        self.tree.column('lieferantennr', width=100)
        self.tree.column('name', width=200)
        self.tree.column('adresse', width=200)
        self.tree.column('kontakt', width=150)
        self.tree.column('kategorie', width=120)
        
        # Scrollbar für Treeview
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.bind('<Double-1>', self._on_double_click)
        
        self._load_lieferanten_liste()
    
    def _create_neu_tab(self):
        """Erstellt die Registerkarte 'Neu' für Lieferantenanlage."""
        self.neu_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.neu_tab, text="Neu")
        
        # Platzhalter - wird bei Tab-Wechsel gefüllt
        self.neu_placeholder = ttk.Label(self.neu_tab, 
                                        text="Klicken Sie auf 'Neu' um einen Lieferanten anzulegen",
                                        font=("Helvetica", 12))
        self.neu_placeholder.pack(expand=YES)
    
    def _create_bearbeiten_tab(self):
        """Erstellt die Registerkarte 'Bearbeiten' für Lieferantenänderung."""
        self.bearbeiten_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.bearbeiten_tab, text="Bearbeiten")
        
        self.bearbeiten_placeholder = ttk.Label(self.bearbeiten_tab, 
                                               text="Wählen Sie einen Lieferanten aus der Liste aus (Doppelklick)",
                                               font=("Helvetica", 12))
        self.bearbeiten_placeholder.pack(expand=YES)
    
    def _on_tab_changed(self, event):
        """Wird aufgerufen wenn eine andere Registerkarte ausgewählt wird."""
        new_tab_index = self.notebook.index(self.notebook.select())
        
        print(f"Tab gewechselt von {self.current_tab_index} zu {new_tab_index}")
        
        # Prüfe ob ungespeicherte Änderungen vorhanden sind
        if self.unsaved_changes and new_tab_index != self.current_tab_index:
            if not self._confirm_unsaved_changes():
                # Abbruch: Zurück zum vorherigen Tab
                self.notebook.select(self.current_tab_index)
                return
        
        # Tab-Wechsel durchführen
        if new_tab_index == 1:  # Neu-Tab
            self._initialize_neu_tab()
        elif new_tab_index == 0:  # Liste-Tab
            self._load_lieferanten_liste()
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
                self._save_new_lieferant()
                return True
            elif self.current_tab_index == 2:  # Bearbeiten-Tab
                self._save_lieferant()
                return True
        else:
            return True
    
    def _initialize_neu_tab(self):
        """Initialisiert den Neu-Tab mit leeren Feldern."""
        print("Initialisiere Neu-Tab...")
        
        # Alten Inhalt löschen
        for widget in self.neu_tab.winfo_children():
            widget.destroy()
        
        self.form_entries = {}
        self.unsaved_changes = False
        self._create_lieferanten_form(self.neu_tab, is_new=True)
        
        # Bearbeitungsmodus aktivieren
        self._enable_edit_mode()
    
    def _on_field_change(self, event=None):
        """Wird aufgerufen wenn sich ein Feld ändert."""
        self.unsaved_changes = True
    
    def _create_lieferanten_form(self, parent, is_new=False):
        """Erstellt das Lieferanten-Formular mit Registerkarten."""
        main_container = ttk.Frame(parent)
        main_container.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        form_notebook = ttk.Notebook(main_container)
        form_notebook.pack(fill=BOTH, expand=YES)
        
        # Stammdaten-Tab
        stamm_tab = ttk.Frame(form_notebook)
        form_notebook.add(stamm_tab, text="Stammdaten")
        
        labels_stamm = [
            "Lieferantennummer", "Firmenname", "Fa. Erweiterung", 
            "Anrede/Titel", "Vorname", "Nachname", 
            "Straße", "Zusatz", "PLZ", "Ort", "Land"
        ]
        fields_stamm = [
            'lieferantennr', 'firmenname', 'firma_erweiterung',
            'anrede', 'vorname', 'nachname',
            'strasse', 'strasse_zusatz', 'plz', 'ort', 'land'
        ]
        
        self._create_form_section(stamm_tab, labels_stamm, fields_stamm, is_new)
        
        # Kontakt-Tab
        kontakt_tab = ttk.Frame(form_notebook)
        form_notebook.add(kontakt_tab, text="Kontakt")
        
        labels_kontakt = [
            "1_Telefon", "1_Name", "2_Telefon", "2_Name",
            "E-Mail", "Bestell-E-Mail", "Homepage", "Fax"
        ]
        fields_kontakt = [
            'telefon1', 'telefon1_name', 'telefon2', 'telefon2_name',
            'email', 'email_bestellung', 'homepage', 'fax'
        ]
        
        self._create_form_section(kontakt_tab, labels_kontakt, fields_kontakt, is_new)
        
        # Finanz-Tab
        finanz_tab = ttk.Frame(form_notebook)
        form_notebook.add(finanz_tab, text="Finanz")
        
        labels_finanz = [
            "UID-Nummer", "Bankverbindung", "IBAN", "BIC",
            "Zahlungsbedingungen", "Skonto [%]", "Lieferzeit [Tage]"
        ]
        fields_finanz = [
            'uid_nummer', 'bankverbindung', 'iban', 'bic',
            'zahlungsbedingungen', 'skonto', 'lieferzeit'
        ]
        
        self._create_form_section(finanz_tab, labels_finanz, fields_finanz, is_new)
        
        # Sonstiges-Tab
        sonstiges_tab = ttk.Frame(form_notebook)
        form_notebook.add(sonstiges_tab, text="Sonstiges")
        
        labels_sonstiges = ["Kategorie", "Bewertung [1-5]", "Notizen"]
        fields_sonstiges = ['kategorie', 'bewertung', 'notizen']
        
        self._create_form_section(sonstiges_tab, labels_sonstiges, fields_sonstiges, is_new)
        
        # Optionsfelder für Sonstiges-Tab
        options_frame = ttk.Frame(sonstiges_tab)
        options_frame.grid(row=len(labels_sonstiges), column=0, columnspan=2, sticky=W, pady=10)
        
        self.hauptlieferant_var = tk.BooleanVar(value=False)
        haupt_check = ttk.Checkbutton(options_frame, text="Hauptlieferant", 
                       variable=self.hauptlieferant_var)
        haupt_check.pack(side=LEFT, padx=5)
        haupt_check.bind('<Button-1>', self._on_field_change)
        
        # Button-Leiste
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=X, pady=(20, 5))
        
        ttk.Button(button_frame, text="Abbrechen", 
                  command=self._cancel_edit, bootstyle=SECONDARY, width=15).pack(side=LEFT, padx=5)
        
        ttk.Frame(button_frame).pack(side=LEFT, fill=X, expand=YES)
        
        if is_new:
            ttk.Button(button_frame, text="Lieferant anlegen", 
                      command=self._save_new_lieferant, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
        else:
            ttk.Button(button_frame, text="Änderungen speichern", 
                      command=self._save_lieferant, bootstyle=PRIMARY, width=15).pack(side=RIGHT, padx=5)
        
        # Bei Bearbeiten: Werte aus Datenbank setzen
        if not is_new and self.current_lieferant:
            self.hauptlieferant_var.set(self.current_lieferant.hauptlieferant)
    
    def _create_form_section(self, parent, labels, field_names, is_new):
        """Erstellt einen Abschnitt des Formulars."""
        for i, (label_text, field_name) in enumerate(zip(labels, field_names)):
            ttk.Label(parent, text=label_text, 
                     font=('Helvetica', 9)).grid(row=i, column=0, sticky=W, padx=5, pady=3)
            
            # Besondere Behandlung für Notizen (Textfeld statt Entry)
            if field_name == 'notizen':
                entry = tk.Text(parent, width=50, height=5, 
                               font=('Helvetica', 9), bg='white')
                entry.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
            else:
                entry = ttk.Entry(parent, width=50, font=('Helvetica', 9))
                entry.grid(row=i, column=1, sticky=EW, padx=5, pady=3)
                entry.bind('<KeyRelease>', self._on_field_change)
            
            if field_name == 'lieferantennr' and is_new:
                entry.insert('1.0' if field_name == 'notizen' else '0', self._generate_lieferantennr())
                if field_name != 'notizen':
                    entry.config(state='readonly')
            elif not is_new and self.current_lieferant:
                value = getattr(self.current_lieferant, field_name)
                entry.insert('1.0' if field_name == 'notizen' else '0', str(value) if value is not None else '')
            
            self.form_entries[field_name] = entry
        
        parent.columnconfigure(1, weight=1)

    
    def _generate_lieferantennr(self):
        """Generiert eine neue Lieferantennummer im Format L100000."""
        try:
            last_lieferant = Lieferant.select().order_by(Lieferant.id.desc()).first()
            if last_lieferant and last_lieferant.lieferantennr.startswith('L'):
                try:
                    last_nr = int(last_lieferant.lieferantennr[1:])
                    new_nr = last_nr + 1
                except ValueError:
                    new_nr = 100000
            else:
                new_nr = 100000
            return f"L{new_nr}"
        except:
            return "L100000"
    
    def _load_lieferanten_liste(self):
        """Lädt alle Lieferanten in die Liste."""
        self.tree.delete(*self.tree.get_children())
        self.filtered_lieferanten = list(Lieferant.select().order_by(Lieferant.firmenname))
        
        for lieferant in self.filtered_lieferanten:
            name = lieferant.firmenname or f"{lieferant.vorname or ''} {lieferant.nachname or ''}".strip()
            adresse = f"{lieferant.strasse}, {lieferant.plz} {lieferant.ort}"
            kontakt = lieferant.telefon1 or lieferant.email or ''
            kategorie = lieferant.kategorie or ''
            
            self.tree.insert('', 'end', values=(
                lieferant.lieferantennr, name, adresse, kontakt, kategorie
            ), tags=(lieferant.id,))
    
    def _on_search(self, event=None):
        """Filtert die Lieferantenliste bei Eingabe in der Suchleiste."""
        search_text = self.search_var.get().lower()
        
        if len(search_text) < 3:
            self._load_lieferanten_liste()
            return
        
        self.tree.delete(*self.tree.get_children())
        
        for lieferant in self.filtered_lieferanten:
            search_fields = [
                lieferant.lieferantennr or '',
                lieferant.firmenname or '',
                lieferant.vorname or '',
                lieferant.nachname or '',
                lieferant.strasse or '',
                lieferant.plz or '',
                lieferant.ort or '',
                lieferant.telefon1 or '',
                lieferant.email or '',
                lieferant.kategorie or ''
            ]
            
            if any(search_text in str(field).lower() for field in search_fields):
                name = lieferant.firmenname or f"{lieferant.vorname or ''} {lieferant.nachname or ''}".strip()
                adresse = f"{lieferant.strasse}, {lieferant.plz} {lieferant.ort}"
                kontakt = lieferant.telefon1 or lieferant.email or ''
                kategorie = lieferant.kategorie or ''
                
                self.tree.insert('', 'end', values=(
                    lieferant.lieferantennr, name, adresse, kontakt, kategorie
                ), tags=(lieferant.id,))
    
    def _on_double_click(self, event):
        """Öffnet Lieferanten zum Bearbeiten bei Doppelklick."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            lieferant_id = item['tags'][0]
            self._open_lieferant_bearbeiten(lieferant_id)
    
    def _open_lieferant_bearbeiten(self, lieferant_id):
        """Öffnet einen Lieferanten zur Bearbeitung."""
        try:
            self.current_lieferant = Lieferant.get_by_id(lieferant_id)
            
            # Bearbeiten-Tab neu aufbauen
            for widget in self.bearbeiten_tab.winfo_children():
                widget.destroy()
            
            self.form_entries = {}
            self.unsaved_changes = False
            self._create_lieferanten_form(self.bearbeiten_tab, is_new=False)
            
            self.hauptlieferant_var.set(self.current_lieferant.hauptlieferant)
            
            self.notebook.select(2)
            self.notebook.tab(2, text=f"Bearbeiten: {self.current_lieferant.lieferantennr}")
            
            self._enable_edit_mode()
            
        except Lieferant.DoesNotExist:
            messagebox.showerror("Fehler", "Lieferant nicht gefunden")
    
    def _save_new_lieferant(self):
        """Speichert einen neuen Lieferanten."""
        try:
            with database.atomic():
                lieferant_data = {}
                
                for field_name, entry in self.form_entries.items():
                    if field_name == 'notizen':
                        lieferant_data[field_name] = entry.get('1.0', 'end-1c').strip()
                    else:
                        lieferant_data[field_name] = entry.get().strip()
                
                lieferant_data['hauptlieferant'] = self.hauptlieferant_var.get()
                
                # Pflichtfelder prüfen
                if not lieferant_data['firmenname'] and not (lieferant_data['vorname'] and lieferant_data['nachname']):
                    messagebox.showwarning("Warnung", "Bitte Firmenname oder Vor- und Nachname angeben!")
                    return
                
                new_lieferant = Lieferant.create(**lieferant_data)
                messagebox.showinfo("Erfolg", f"Lieferant {new_lieferant.lieferantennr} erfolgreich angelegt!")
                
                self.notebook.select(0)
                self._load_lieferanten_liste()
                self.search_var.set("")
                self.unsaved_changes = False
                self._disable_edit_mode()
                
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Anlegen: {e}")
    
    def _save_lieferant(self):
        """Speichert Änderungen an einem bestehenden Lieferanten."""
        if not self.current_lieferant:
            return
        
        try:
            with database.atomic():
                for field_name, entry in self.form_entries.items():
                    if field_name == 'notizen':
                        new_value = entry.get('1.0', 'end-1c').strip()
                    else:
                        new_value = entry.get().strip()
                    setattr(self.current_lieferant, field_name, new_value)
                
                self.current_lieferant.hauptlieferant = self.hauptlieferant_var.get()
                self.current_lieferant.save()
                
                messagebox.showinfo("Erfolg", f"Änderungen an Lieferant {self.current_lieferant.lieferantennr} gespeichert!")
                
                self.notebook.select(0)
                self._load_lieferanten_liste()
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
    lieferanten_editor = LieferantenEditor(app)
    app.mainloop()
