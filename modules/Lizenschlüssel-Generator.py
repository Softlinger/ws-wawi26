#!/usr/bin/env python3
"""
WS-WAWI26 - Lizenzschlüssel-Generator (Standalone)
Version: 1.0 - Professioneller Lizenz-Manager
"""
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter.messagebox as messagebox
import json
import hashlib
from datetime import datetime, timedelta
import random
import string

class LizenzGenerator(ttk.Window):
    """Standalone Lizenzschlüssel-Generator für WS-WAWI26"""
    
    def __init__(self):
        super().__init__(title="WS-WAWI26 Lizenz-Generator v1.0")
        self.geometry("600x500")
        
        self._create_interface()
    
    def _create_interface(self):
        """Erstellt die Generator-Oberfläche"""
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Überschrift
        title_label = ttk.Label(main_frame, text="🔐 WS-WAWI26 Lizenz-Generator", 
                               font=('Helvetica', 16, 'bold'))
        title_label.pack(pady=10)
        
        # Kundeninformationen
        info_frame = ttk.Labelframe(main_frame, text="Kundeninformationen", padding=15)
        info_frame.pack(fill=X, pady=10)
        
        ttk.Label(info_frame, text="Firmenname:").grid(row=0, column=0, sticky=W, padx=5, pady=5)
        self.firmenname_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.firmenname_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(info_frame, text="Kunden-Nr:").grid(row=1, column=0, sticky=W, padx=5, pady=5)
        self.kundennr_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.kundennr_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        
        # Lizenz-Optionen
        option_frame = ttk.Labelframe(main_frame, text="Lizenz-Optionen", padding=15)
        option_frame.pack(fill=X, pady=10)
        
        self.lizenztyp_var = tk.StringVar(value="vollversion")
        ttk.Radiobutton(option_frame, text="Vollversion (1 Jahr)", 
                        variable=self.lizenztyp_var, value="vollversion").grid(row=0, column=0, sticky=W)
        ttk.Radiobutton(option_frame, text="Testversion (30 Tage)", 
                        variable=self.lizenztyp_var, value="testversion").grid(row=1, column=0, sticky=W)
        
        # Generierungsbereich
        generate_frame = ttk.Labelframe(main_frame, text="Lizenzschlüssel", padding=15)
        generate_frame.pack(fill=BOTH, expand=YES, pady=10)
        
        self.lizenzkey_var = tk.StringVar()
        self.lizenzkey_entry = ttk.Entry(generate_frame, textvariable=self.lizenzkey_var, 
                                         font=('Courier New', 10), state='readonly')
        self.lizenzkey_entry.pack(fill=X, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(generate_frame)
        button_frame.pack(fill=X, pady=10)
        
        ttk.Button(button_frame, text="🎲 Lizenzschlüssel generieren", 
                  command=self._generate_license, bootstyle=SUCCESS).pack(side=LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Lizenzdatei speichern", 
                  command=self._save_license, bootstyle=PRIMARY).pack(side=LEFT, padx=5)
        ttk.Button(button_frame, text="📋 In Zwischenablage", 
                  command=self._copy_to_clipboard, bootstyle=SECONDARY).pack(side=LEFT, padx=5)
        
        # Lizenz-Vorschau
        preview_frame = ttk.Labelframe(main_frame, text="Lizenz-Vorschau", padding=15)
        preview_frame.pack(fill=BOTH, expand=YES, pady=10)
        
        self.preview_text = tk.Text(preview_frame, height=8, font=('Courier New', 9))
        self.preview_text.pack(fill=BOTH, expand=YES)
        
        scrollbar = ttk.Scrollbar(preview_frame, command=self.preview_text.yview)
        self.preview_text.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=RIGHT, fill=Y)
    
    def _generate_license(self):
        """Generiert einen neuen Lizenzschlüssel"""
        firmenname = self.firmenname_var.get().strip()
        kundennr = self.kundennr_var.get().strip()
        lizenztyp = self.lizenztyp_var.get()
        
        if not firmenname or not kundennr:
            messagebox.showwarning("Eingabe fehlt", "Bitte Firmenname und Kunden-Nr eingeben!")
            return
        
        # Lizenzdaten erstellen
        if lizenztyp == "vollversion":
            expires = datetime.now() + timedelta(days=365)
            lizenz_key = self._generate_license_key("FULL")
        else:
            expires = datetime.now() + timedelta(days=30)
            lizenz_key = self._generate_license_key("TRIAL")
        
        license_data = {
            'type': 'full' if lizenztyp == 'vollversion' else 'trial',
            'created': datetime.now().isoformat(),
            'expires': expires.isoformat(),
            'customer': firmenname,
            'customer_id': kundennr,
            'version': '1.0',
            'license_key': lizenz_key
        }
        
        # Signatur hinzufügen
        license_data['signature'] = self._create_signature(license_data)
        
        # Anzeige aktualisieren
        self.lizenzkey_var.set(lizenz_key)
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(tk.END, json.dumps(license_data, indent=2, ensure_ascii=False))
        
        messagebox.showinfo("Erfolg", f"Lizenzschlüssel generiert!\n\nKey: {lizenz_key}")
    
    def _generate_license_key(self, typ):
        """Generiert einen unique Lizenzschlüssel"""
        base = f"WSW26-{typ}-"
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        return base + random_part
    
    def _create_signature(self, data):
        """Erstellt Sicherheits-Signatur"""
        # Erstelle einen Hash aus den Lizenzdaten für Integritätsprüfung
        content = f"{data['customer']}{data['customer_id']}{data['license_key']}{data['expires']}"
        signature = hashlib.sha256(content.encode()).hexdigest()
        return signature
    
    def _save_license(self):
        """Speichert die Lizenz in einer Datei"""
        if not self.lizenzkey_var.get():
            messagebox.showwarning("Kein Key", "Bitte erst einen Lizenzschlüssel generieren!")
            return
        
        # Hier könnte man eine Datei-Dialog-Implementierung hinzufügen
        filename = f"lizenz_{self.kundennr_var.get()}.json"
        try:
            license_data = json.loads(self.preview_text.get(1.0, tk.END))
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(license_data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Gespeichert", f"Lizenzdatei wurde als '{filename}' gespeichert!")
        except Exception as e:
            messagebox.showerror("Fehler", f"Speichern fehlgeschlagen: {str(e)}")
    
    def _copy_to_clipboard(self):
        """Kopiert den Lizenzschlüssel in die Zwischenablage"""
        if self.lizenzkey_var.get():
            self.clipboard_clear()
            self.clipboard_append(self.lizenzkey_var.get())
            messagebox.showinfo("Kopiert", "Lizenzschlüssel wurde in die Zwischenablage kopiert!")
        else:
            messagebox.showwarning("Kein Key", "Bitte erst einen Lizenzschlüssel generieren!")

if __name__ == "__main__":
    app = LizenzGenerator()
    app.mainloop()
