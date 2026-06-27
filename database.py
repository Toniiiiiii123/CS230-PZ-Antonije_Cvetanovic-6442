import sqlite3
import os
from datetime import datetime

DB_PATH = "data/projekat.db"


def trenutno_vreme():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def konekcija():
    if not os.path.exists("data"):
        os.makedirs("data")

    return sqlite3.connect(DB_PATH)


def inicijalizuj_bazu():
    conn = konekcija()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS korisnici (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ime TEXT NOT NULL,
            vreme_povezivanja TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pretplate (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ime_korisnika TEXT NOT NULL,
            kategorija TEXT NOT NULL,
            vreme_pretplate TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dogadjaji (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategorija TEXT NOT NULL,
            posiljalac TEXT NOT NULL,
            poruka TEXT NOT NULL,
            broj_primalaca INTEGER NOT NULL,
            vreme_slanja TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logovi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tekst TEXT NOT NULL,
            vreme TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def dodaj_korisnika(ime):
    conn = konekcija()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO korisnici (ime, vreme_povezivanja)
        VALUES (?, ?)
    """, (ime, trenutno_vreme()))

    conn.commit()
    conn.close()


def dodaj_pretplatu(ime_korisnika, kategorija):
    conn = konekcija()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pretplate (ime_korisnika, kategorija, vreme_pretplate)
        VALUES (?, ?, ?)
    """, (ime_korisnika, kategorija, trenutno_vreme()))

    conn.commit()
    conn.close()


def dodaj_dogadjaj(kategorija, posiljalac, poruka, broj_primalaca):
    conn = konekcija()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO dogadjaji (kategorija, posiljalac, poruka, broj_primalaca, vreme_slanja)
        VALUES (?, ?, ?, ?, ?)
    """, (kategorija, posiljalac, poruka, broj_primalaca, trenutno_vreme()))

    conn.commit()
    conn.close()


def dodaj_log(tekst):
    conn = konekcija()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO logovi (tekst, vreme)
        VALUES (?, ?)
    """, (tekst, trenutno_vreme()))

    conn.commit()
    conn.close()