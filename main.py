#!/usr/bin/env python3
"""
WS-WAWI26 - Hauptanwendung (modular) mit Lizenzschutz
Zentrale Steuerung der Warenwirtschaft.
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter.messagebox as messagebox
import sys
import os

# Lizenzmanager importieren
sys.path.append(os.path.dirname(__file__))
from license_manager import LicenseManager

#litera flatly  journal cosmo mint cerulean pulse sandstone sketchy yeti

class MainApplication(ttk.Window):
    """Hauptfenster der Anwendung mit modularer Struktur."""
    def __init__(self):
        super().__init__(themename="pulse")
        
        # Lizenzprüfung vor allem anderen
        self.license_mgr = LicenseManager()
        self.license_status = self.license_mgr.validate_license()
        
        # Fenster-Titel mit Lizenzinfo
        license_info = self._get_license_info()
        self.title(f"WS-WAWI26 Version 0.48 - {license_info} - (c) by Weidlinger-Soft")
        self.geometry("1000x900")
        
        # Lizenz-Warnung bei Bedarf
        self._show_license_warning()
        
        # Globale Style-Anpassungen für bessere Lesbarkeit
        self._apply_custom_styles()
        
        self.edit_mode = False
        self.nav_buttons = []
        self.current_module = None
        
        self._create_main_interface()
    
    def _get_license_info(self):
        """Gibt Lizenzinfo für Titel zurück"""
        if not self.license_status['valid']:
            return "LIZENZ ABGELAUFEN"
        
        if self.license_status['type'] == 'trial':
            return f"Testversion ({self.license_status['days_left']} Tage)"
        else:
            return "Vollversion"
    
    def _show_license_warning(self):
        """Zeigt Lizenzwarnung bei Bedarf"""
        if not self.license_status['valid']:
            messagebox.showerror(
                "Lizenz abgelaufen", 
                "Ihre Lizenz ist abgelaufen. Bitte aktivieren Sie eine neue Lizenz."
            )
        elif self.license_status['type'] == 'trial' and self.license_status['days_left'] <= 7:
            messagebox.showwarning(
                "Testversion läuft ab", 
                f"Ihre Testversion läuft in {self.license_status['days_left']} Tagen ab."
            )
    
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
        
        # Titel mit Lizenzinfo
        license_color = '#27AE60' if self.license_status['valid'] else '#E74C3C'
        title_text = f"WS-WAWI26 Warenwirtschaft - {self._get_license_info()}"
        
        title_label = ttk.Label(main_frame, text=title_text, 
                               font=("Helvetica", 16, "bold"),
                               foreground=license_color)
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
            base_title = f"WS-WAWI26 - {self._get_license_info()} - BEARBEITUNGSMODUS"
            self.title(f"{base_title} - Speichern oder Abbrechen")
        else:
            self.title(f"WS-WAWI26 Version 0.48 - {self._get_license_info()} - (c) by Weidlinger-Soft")
    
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
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Firmenstammdaten")
    
    def _show_kunden(self):
        """Zeigt das Kunden-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.kunden import KundenEditor
        self.current_module = KundenEditor(self.module_container)
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Kundenverwaltung")
    
    def _show_lieferanten(self):
        """Zeigt das Lieferanten-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.lieferanten import LieferantenEditor
        self.current_module = LieferantenEditor(self.module_container)
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Lieferantenverwaltung")
    
    def _show_artikel(self):
        """Zeigt das Artikel-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.artikel import ArtikelEditor
        self.current_module = ArtikelEditor(self.module_container)
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Artikelverwaltung")

    
    def _show_auftraege(self):
        """Zeigt das Aufträge-Modul (Placeholder)."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        placeholder = ttk.Label(self.module_container, text="Aufträge-Modul - In Entwicklung", 
                               font=("Helvetica", 14))
        placeholder.pack(expand=YES)
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Auftragsverwaltung")
 
    def _show_einstellungen(self):
        """Zeigt das Einstellungen-Modul."""
        if self.edit_mode:
            self._show_edit_mode_warning()
            return
            
        self._clear_module_container()
        from modules.einstellungen import EinstellungenEditor
        self.current_module = EinstellungenEditor(self.module_container)
        self.title(f"WS-WAWI26 - {self._get_license_info()} - Einstellungen")

    
    def _show_edit_mode_warning(self):
        """Zeigt eine Warnung an, dass Bearbeitungsmodus aktiv ist."""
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
