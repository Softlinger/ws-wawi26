#!/usr/bin/env python3
"""
WS-WAWI26 - Zentrale Datenmodelle
Datenbankmodell für die Warenwirtschaft.
"""
from peewee import *

# SQLite-Datenbank erstellen. Die Datei liegt im Projektverzeichnis.
database = SqliteDatabase('ws_wawi26.db')

class BaseModel(Model):
    """Basisklasse für alle Modelle. Stellt die Datenbankverbindung bereit."""
    class Meta:
        database = database

class Firma(BaseModel):
    """
    Modul 'Firma': Stammdaten des eigenen Betriebs.
    """
    # TAB Adresse
    firmenname = CharField(max_length=100, default='')
    firmenzusatz = CharField(max_length=100, default='', null=True)
    strasse = CharField(max_length=100, default='')
    plz = CharField(max_length=10, default='')
    ort = CharField(max_length=50, default='')
    uid_nummer = CharField(max_length=30, default='', null=True)
    firmenbuchnummer = CharField(max_length=30, default='', null=True)
    steuernummer = CharField(max_length=30, default='', null=True)
    
    # TAB Kontakt
    telefon1 = CharField(max_length=20, default='', null=True)
    telefon2 = CharField(max_length=20, default='', null=True)
    fax = CharField(max_length=20, default='', null=True)
    email_info = CharField(max_length=100, default='', null=True)
    email_rechnung = CharField(max_length=100, default='', null=True)
    email_buchhaltung = CharField(max_length=100, default='', null=True)
    
    # TAB Finanz - Mehrwertsteuer
    mwst_satz_1 = DecimalField(max_digits=5, decimal_places=2, default=20.0)
    mwst_satz_2 = DecimalField(max_digits=5, decimal_places=2, default=10.0, null=True)
    mwst_satz_3 = DecimalField(max_digits=5, decimal_places=2, default=13.0, null=True)
    mwst_satz_4 = DecimalField(max_digits=5, decimal_places=2, default=0.0, null=True)
    
    # TAB Bank
    konto1_blz = CharField(max_length=20, default='', null=True)
    konto1_iban = CharField(max_length=34, default='', null=True)
    konto1_wortlaut = CharField(max_length=100, default='', null=True)
    konto2_blz = CharField(max_length=20, default='', null=True)
    konto2_iban = CharField(max_length=34, default='', null=True)
    konto2_wortlaut = CharField(max_length=100, default='', null=True)

class Kunde(BaseModel):
    """
    Modul 'Kunden': Erweiterte Stammdaten der Kunden.
    """
    # TAB Stammdaten
    kundennr = CharField(unique=True, max_length=20, default='')
    firmenname = CharField(max_length=100, default='')
    firma_erweiterung = CharField(max_length=100, default='', null=True)
    anrede = CharField(max_length=20, default='', null=True)
    titel = CharField(max_length=30, default='', null=True)
    vorname = CharField(max_length=50, default='', null=True)
    nachname = CharField(max_length=50, default='', null=True)
    strasse = CharField(max_length=100, default='')
    strasse_zusatz = CharField(max_length=50, default='', null=True)
    plz = CharField(max_length=10, default='')
    ort = CharField(max_length=50, default='')
    land = CharField(max_length=2, default='AT')
    
    # TAB Kontakt
    telefon1 = CharField(max_length=30, default='', null=True)
    telefon1_name = CharField(max_length=50, default='', null=True)
    telefon2 = CharField(max_length=30, default='', null=True)
    telefon2_name = CharField(max_length=50, default='', null=True)
    email = CharField(max_length=100, default='', null=True)
    email_rechnung = CharField(max_length=100, default='', null=True)
    homepage = CharField(max_length=100, default='', null=True)
    nettopreise = BooleanField(default=False)
    kreditsperre = BooleanField(default=False)
    
    # TAB Finanz
    uid_nummer = CharField(max_length=30, default='', null=True)
    sonstiges = TextField(null=True)
    
    # Automatische Zeitstempel
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    updated_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])

class Lieferant(BaseModel):
    """
    Modul 'Lieferanten': Erweiterte Stammdaten der Lieferanten.
    """
    # TAB Stammdaten
    lieferantennr = CharField(unique=True, max_length=20, default='')
    firmenname = CharField(max_length=100, default='')
    firma_erweiterung = CharField(max_length=100, default='', null=True)
    anrede = CharField(max_length=20, default='', null=True)
    titel = CharField(max_length=30, default='', null=True)
    vorname = CharField(max_length=50, default='', null=True)
    nachname = CharField(max_length=50, default='', null=True)
    strasse = CharField(max_length=100, default='')
    strasse_zusatz = CharField(max_length=50, default='', null=True)
    plz = CharField(max_length=10, default='')
    ort = CharField(max_length=50, default='')
    land = CharField(max_length=2, default='AT')
    
    # TAB Kontakt
    telefon1 = CharField(max_length=30, default='', null=True)
    telefon1_name = CharField(max_length=50, default='', null=True)
    telefon2 = CharField(max_length=30, default='', null=True)
    telefon2_name = CharField(max_length=50, default='', null=True)
    email = CharField(max_length=100, default='', null=True)
    email_bestellung = CharField(max_length=100, default='', null=True)
    homepage = CharField(max_length=100, default='', null=True)
    fax = CharField(max_length=30, default='', null=True)
    
    # TAB Finanz
    uid_nummer = CharField(max_length=30, default='', null=True)
    bankverbindung = CharField(max_length=100, default='', null=True)
    iban = CharField(max_length=34, default='', null=True)
    bic = CharField(max_length=11, default='', null=True)
    zahlungsbedingungen = CharField(max_length=50, default='', null=True)
    skonto = DecimalField(max_digits=5, decimal_places=2, default=0.0, null=True)
    lieferzeit = IntegerField(default=0, null=True)
    
    # TAB Sonstiges
    hauptlieferant = BooleanField(default=False)
    kategorie = CharField(max_length=50, default='', null=True)
    bewertung = IntegerField(default=0, null=True)
    notizen = TextField(null=True)
    
    # Automatische Zeitstempel
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    updated_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])

class Artikel(BaseModel):
    """
    Modul 'Artikel': Erweiterte Stammdaten der Artikel.
    """
    artikelnummer = CharField(unique=True, max_length=20, default='')
    bezeichnung = CharField(max_length=200, default='')
    beschreibung = TextField(null=True)
    mengenbezeichnung = CharField(max_length=10, default='Stück')
    ek_preis = DecimalField(max_digits=10, decimal_places=2, default=0.0)
    mwst_satz = DecimalField(max_digits=5, decimal_places=2, default=20.0)
    aufschlag_prozent = DecimalField(max_digits=5, decimal_places=2, default=30.0)
    aufschlag_fix = DecimalField(max_digits=10, decimal_places=2, default=0.0)
    aufschlag_art = CharField(max_length=10, default='prozent')
    preis_netto = DecimalField(max_digits=10, decimal_places=2, default=0.0)
    preis_brutto = DecimalField(max_digits=10, decimal_places=2, default=0.0)
    lagerbestand = IntegerField(default=0)
    mindestbestand = IntegerField(default=0)
    kategorie = CharField(max_length=50, default='', null=True)
    hersteller = CharField(max_length=100, default='', null=True)
    lieferant = ForeignKeyField(Lieferant, null=True, backref='artikel')
    
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    updated_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    
    def berechne_preise(self):
        """Berechnet Netto- und Brutto-Preis basierend auf Aufschlagsart."""
        if self.ek_preis:
            if self.aufschlag_art == 'prozent':
                self.preis_netto = self.ek_preis * (1 + self.aufschlag_prozent / 100)
            else:
                self.preis_netto = self.ek_preis + self.aufschlag_fix
            
            self.preis_brutto = self.preis_netto * (1 + self.mwst_satz / 100)
            return True
        return False

class Kategorie(BaseModel):
    """
    Modul 'Einstellungen': Artikel-Kategorien zur Auswahl in Artikeln.
    """
    name = CharField(unique=True, max_length=50, default='')
    beschreibung = TextField(null=True)
    farbe = CharField(max_length=7, default='#FFFFFF')  # Hex-Farbe für visuelle Darstellung
    
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    updated_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])


class Auftrag(BaseModel):
    """
    Modul 'Aufträge': Übersicht über die Kundenaufträge.
    """
    auftragsnummer = CharField(unique=True, max_length=20)
    kunde = ForeignKeyField(Kunde, backref='auftraege')
    datum = DateField()
    status = CharField(max_length=20, default='offen')
    gesamtbetrag = DecimalField(max_digits=10, decimal_places=2, default=0.0)

class Auftragsposition(BaseModel):
    """
    Detailpositionen eines Auftrags.
    """
    auftrag = ForeignKeyField(Auftrag, backref='positionen')
    artikel = ForeignKeyField(Artikel)
    menge = IntegerField(default=1)
    einzelpreis = DecimalField(max_digits=10, decimal_places=2)
    
class Ort(BaseModel):
    """
    Orte-Datenbank mit 1:N Beziehung zwischen Ort und PLZ.
    """
    ort = CharField(max_length=100)
    plz = CharField(max_length=10)
    
    class Meta:
        database = database
        table_name = 'orte'
        indexes = (
            (('ort', 'plz'), True),  # Unique constraint für Ort+PLZ Kombination
        )

# In create_tables() ergänzen:
def create_tables():
    with database:
        database.create_tables([Firma, Kunde, Lieferant, Artikel, Kategorie, Ort, Auftrag, Auftragsposition])
    

def create_tables():
    """Erstellt alle Tabellen in der Datenbank."""
    with database:
        database.create_tables([Firma, Kunde, Lieferant, Artikel, Kategorie, Auftrag, Auftragsposition])


if __name__ == '__main__':
    create_tables()
    print("Tabellen wurden erfolgreich erstellt.")
