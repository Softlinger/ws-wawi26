#!/usr/bin/env python3
"""
WS-WAWI26 - Hauptanwendung (modular)
Zentrale Steuerung der Warenwirtschaft.
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

#Themen litera flatly  journal cosmo mint cerulean pulse sandstone sketchy yeti

class MainApplication(ttk.Window):
    """Hauptfenster der Anwendung mit modularer Struktur."""
    def __init__(self):
        super().__init__(themename="yeti")
        self.title("WS-WAWI26 - Weidlinger-Soft")
        self.geometry("1100x900")
        
        # Globale Style-Anpassungen für bessere Lesbarkeit
        self._apply_custom_styles()
        
        self.edit_mode = False
        self.nav_buttons = []
        self.current_module = None
        
        self._create_main_interface()
    
    def _apply_custom_styles(self):
        """Wendet benutzerdefinierte Styles für bessere Lesbarkeit an."""
        style = ttk.Style()
        
        # Dunklere Schriftfarben für bessere Lesbarkeit
        style.configure('TLabel', foreground='#0A0A0A')  # Dunkelgrau statt Schwarz
        style.configure('TButton', foreground='#0A0A0A')
        style.configure('TEntry', foreground='#0A0A0A')
        style.configure('TNotebook', foreground='#0A0A0A')
        style.configure('Treeview', foreground='#0A0A0A')
        
        # Spezielle Styles für Überschriften (noch dunkler für Überschriften)
        style.configure('Header.TLabel', 
                       foreground='#1A1A1A',  # Noch dunkler für Überschriften
                       font=('Helvetica', 12, 'bold'))
    
    def _create_main_interface(self):
        """Erstellt die Hauptoberfläche mit Navigation und Modul-Bereich."""
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Titel
        title_label = ttk.Label(main_frame, text="WS-WAWI26 Warenwirtschaft", 
                               font=("Helvetica", 16, "bold"))
        title_label.pack(pady=10)
        
        # Navigations-Frame
        nav_frame = ttk.Frame(main_frame)
        nav_frame.pack(fill=X, pady=10)
        
        # Navigations-Buttons für Module
        modules = [
            ("Firma", self._show_firma),
            ("Kunden", self._show_kunden),
            ("Lieferanten", self._show_lieferanten),
            ("Artikel", self._show_artikel),
            ("Aufträge", self._show_auftraege),
            ("Einstellungen", self._show_einstellungen)
        ]
        
        for module_name, module_command in modules:
            btn = ttk.Button(nav_frame, text=module_name, command=module_command,
                            bootstyle=OUTLINE, width=15)
            btn.pack(side=LEFT, padx=5)
            self.nav_buttons.append(btn)
        
        # Container für aktives Modul
        self.module_container = ttk.Frame(main_frame)
        self.module_container.pack(fill=BOTH, expand=YES, pady=10)
        
        # Standardmäßig Firmen-Modul anzeigen
        self._show_firma()
    
    def set_edit_mode(self, edit_mode):
        """Aktiviert/Deaktiviert die Navigation während Bearbeitung."""
        self.edit_mode = edit_mode
        
        for btn in self.nav_buttons:
            if edit_mode:
                btn.config(state=DISABLED, bootstyle=SECONDARY)
            else:
                btn.config(state=NORMAL, bootstyle=OUTLINE)
        
        # Fenster-Titel anpassen
        if edit_mode:
            self.title("WS-WAWI26 - BEARBEITUNGSMODUS - Speichern oder Abbrechen")
        else:
            self.title("WS-WAWI26 - Weidlinger-Soft")
    
    def _clear_module_container(self):
        """Löscht alle Widgets aus dem Modul-Container."""
        # Nur löschen wenn nicht im Bearbeitungsmodus
        if not self.edit_mode:
            for widget in self.module_container.winfo_children():
                widget.destroy()
        else:
            # Wenn im Bearbeitungsmodus, warnen
            print("Achtung: Kann Modul nicht wechseln während Bearbeitungsmodus aktiv ist")
    
    def _show_firma(self):
        """Zeigt das Firmen-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.firma import FirmaEditor
        self.current_module = FirmaEditor(self.module_container)
        self.title("WS-WAWI26 - Firmenstammdaten")
    
    def _show_kunden(self):
        """Zeigt das Kunden-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.kunden import KundenEditor
        self.current_module = KundenEditor(self.module_container)
        self.title("WS-WAWI26 - Kundenverwaltung")
    
    def _show_lieferanten(self):
        """Zeigt das Lieferanten-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.lieferanten import LieferantenEditor
        self.current_module = LieferantenEditor(self.module_container)
        self.title("WS-WAWI26 - Lieferantenverwaltung")
    
    def _show_artikel(self):
        """Zeigt das Artikel-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.artikel import ArtikelEditor
        self.current_module = ArtikelEditor(self.module_container)
        self.title("WS-WAWI26 - Artikelverwaltung")

    
    def _show_auftraege(self):
        """Zeigt das Aufträge-Modul (Placeholder)."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        placeholder = ttk.Label(self.module_container, text="Aufträge-Modul - In Entwicklung", 
                               font=("Helvetica", 14))
        placeholder.pack(expand=YES)
        self.title("WS-WAWI26 - Auftragsverwaltung")
 
    def _show_einstellungen(self):
        """Zeigt das Einstellungen-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.einstellungen import EinstellungenEditor
        self.current_module = EinstellungenEditor(self.module_container)
        self.title("WS-WAWI26 - Einstellungen")

    
    def _show_edit_mode_warning(self):
        """Zeigt eine Warnung an, dass Bearbeitungsmodus aktiv ist."""
        import tkinter.messagebox as messagebox
        messagebox.showwarning(
            "Bearbeitungsmodus aktiv", 
            "Sie befinden sich im Bearbeitungsmodus.\n\n" 
            "Bitte speichern oder abbrechen Sie die aktuellen Änderungen, "
            "bevor Sie zu einem anderen Modul wechseln."
        )

def main():
    """Startet die Hauptanwendung."""
    app = MainApplication()
    app.mainloop()

if __name__ == '__main__':
    main()
