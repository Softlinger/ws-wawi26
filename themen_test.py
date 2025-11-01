#!/usr/bin/env python3
"""
Test-Skript zur Anzeige aller verfügbaren Themes
"""
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import messagebox

def show_theme_list():
    """Zeigt alle verfügbaren Themes an."""
    themes = ttk.Style().theme_names()
    print("=== VERFÜGBARE TTKBOOTSTRAP THEMES ===")
    
    for i, theme in enumerate(themes, 1):
        print(f"{i:2d}. {theme}")
    
    return themes

def preview_theme(theme_name):
    """Zeigt eine Vorschau des ausgewählten Themes."""
    try:
        # Test-Fenster mit dem Theme erstellen
        preview = ttk.Window(themename=theme_name)
        preview.title(f"Theme Preview: {theme_name}")
        preview.geometry("400x300")
        
        # Test-Widgets hinzufügen
        frame = ttk.Frame(preview)
        frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Titel
        title = ttk.Label(frame, text=f"Theme: {theme_name}", 
                         font=("Helvetica", 16, "bold"))
        title.pack(pady=10)
        
        # Test-Widgets
        ttk.Label(frame, text="Dies ist ein Label").pack(pady=5)
        ttk.Entry(frame, text="Eingabefeld").pack(pady=5)
        ttk.Combobox(frame, values=["Option 1", "Option 2"]).pack(pady=5)
        ttk.Button(frame, text="Test Button", bootstyle=PRIMARY).pack(pady=5)
        ttk.Checkbutton(frame, text="Checkbox").pack(pady=5)
        
        # Info-Text
        info = ttk.Label(frame, text="✓ Schrift sollte gut lesbar sein\n✓ Kontrast ausreichend", 
                        font=("Helvetica", 10))
        info.pack(pady=10)
        
        # Schließen-Button
        ttk.Button(frame, text="Schließen", command=preview.destroy, 
                  bootstyle=SUCCESS).pack(pady=10)
        
        preview.mainloop()
        
    except Exception as e:
        messagebox.showerror("Fehler", f"Theme {theme_name} konnte nicht geladen werden: {e}")

def create_theme_selector():
    """Erstellt eine GUI zur Auswahl aller Themes."""
    root = ttk.Window(themename="litera")
    root.title("Theme Selector - WS-WAWI26")
    root.geometry("600x700")
    
    # Titel
    title = ttk.Label(root, text="TTKbootstrap Theme Selector", 
                     font=("Helvetica", 18, "bold"))
    title.pack(pady=20)
    
    # Beschreibung
    desc = ttk.Label(root, text="Wähle ein Theme für bessere Lesbarkeit aus:", 
                    font=("Helvetica", 12))
    desc.pack(pady=10)
    
    # Theme-Liste in Frame mit Scrollbar
    frame = ttk.Frame(root)
    frame.pack(fill=BOTH, expand=YES, padx=20, pady=10)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(frame)
    scrollbar.pack(side=RIGHT, fill=Y)
    
    # Listbox für Themes
    theme_list = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Helvetica", 11))
    theme_list.pack(side=LEFT, fill=BOTH, expand=YES)
    scrollbar.config(command=theme_list.yview)
    
    # Themes in Listbox füllen
    themes = ttk.Style().theme_names()
    for theme in themes:
        theme_list.insert(tk.END, theme)
    
    # Vorschau-Button
    def show_preview():
        selection = theme_list.curselection()
        if selection:
            theme_name = themes[selection[0]]
            root.withdraw()  # Hauptfenster verstecken
            preview_theme(theme_name)
            root.deiconify()  # Hauptfenster wieder anzeigen
    
    preview_btn = ttk.Button(root, text="Theme Vorschau", command=show_preview, 
                            bootstyle=PRIMARY, width=20)
    preview_btn.pack(pady=10)
    
    # Empfohlene Themes
    recommended = ttk.Label(root, text="Empfohlene Themes für Lesbarkeit:\n• litera • flatly • journal • cosmo • mint
