import socket
import threading
import os
from datetime import datetime

import database
from broker import Broker

HOST = "127.0.0.1"
PORT = 5000

KATEGORIJE = ["ispiti", "domaci", "predavanja", "rezultati", "obavestenja"]

clients = {}
broker = Broker()

if not os.path.exists("data"):
    os.makedirs("data")

database.inicijalizuj_bazu()


def trenutno_vreme():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def upisi_u_fajl(naziv_fajla, tekst):
    fajl = open(naziv_fajla, "a", encoding="utf-8")
    fajl.write(tekst + "\n")
    fajl.close()


def posalji(klijent, poruka):
    try:
        klijent.send((poruka + "\n").encode("utf-8"))
    except:
        pass


def upisi_log(tekst):
    upisi_u_fajl("data/log.txt", tekst)
    database.dodaj_log(tekst)


def obradi_klijenta(klijent, adresa):
    ime = "Nepoznat"

    try:
        posalji(klijent, "Unesite ime:")
        ime = klijent.recv(1024).decode("utf-8").strip()

        clients[klijent] = ime
        database.dodaj_korisnika(ime)

        tekst = f"{trenutno_vreme()} | Korisnik {ime} se povezao sa adrese {adresa}"
        print(tekst)
        upisi_log(tekst)

        posalji(klijent, "Povezani ste na server.")

        while True:
            zahtev = klijent.recv(1024).decode("utf-8").strip()

            if zahtev == "":
                break

            delovi = zahtev.split("|")

            if delovi[0] == "SUBSCRIBE":
                kategorija = delovi[1]

                if kategorija in KATEGORIJE:
                    broker.pretplati(kategorija, klijent)

                    tekst = f"{trenutno_vreme()} | {ime} se pretplatio na kategoriju: {kategorija}"
                    print(tekst)

                    upisi_u_fajl("data/pretplate.txt", tekst)
                    database.dodaj_pretplatu(ime, kategorija)
                    upisi_log(tekst)

                    posalji(klijent, f"Uspesno ste se pretplatili na kategoriju: {kategorija}")
                else:
                    posalji(klijent, "Greska: kategorija ne postoji.")

            elif delovi[0] == "EVENT":
                kategorija = delovi[1]
                poruka = delovi[2]

                if kategorija in KATEGORIJE:
                    tekst_poruke = f"[{kategorija}] {poruka}"
                    broj = broker.posalji_dogadjaj(kategorija, tekst_poruke)

                    tekst = f"{trenutno_vreme()} | Dogadjaj | Kategorija: {kategorija} | Poslao: {ime} | Poruka: {poruka}"
                    print(tekst)

                    upisi_u_fajl("data/dogadjaji.txt", tekst)
                    database.dodaj_dogadjaj(kategorija, ime, poruka, broj)
                    upisi_log(tekst)

                    posalji(klijent, f"Dogadjaj je poslat korisnicima. Broj primalaca: {broj}")
                else:
                    posalji(klijent, "Greska: kategorija dogadjaja ne postoji.")

            elif delovi[0] == "MY_SUBSCRIPTIONS":
                moje = broker.vrati_pretplate(klijent)

                if len(moje) == 0:
                    posalji(klijent, "Trenutno nemate nijednu pretplatu.")
                else:
                    posalji(klijent, "Vase pretplate: " + ", ".join(moje))

            elif delovi[0] == "EXIT":
                break

            else:
                posalji(klijent, "Nepoznata komanda.")

    except:
        pass

    broker.ukloni_klijenta(klijent)

    if klijent in clients:
        del clients[klijent]

    tekst = f"{trenutno_vreme()} | Korisnik {ime} se odjavio"
    print(tekst)
    upisi_log(tekst)

    klijent.close()


def pokreni_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print("======================================")
    print("EVENT-BASED PRETPLATNICKI SISTEM")
    print("Server je pokrenut.")
    print(f"Adresa servera: {HOST}")
    print(f"Port: {PORT}")
    print("Baza podataka je inicijalizovana.")
    print("Broker je pokrenut.")
    print("Cekam klijente...")
    print("======================================")

    while True:
        klijent, adresa = server.accept()
        nit = threading.Thread(target=obradi_klijenta, args=(klijent, adresa))
        nit.start()


pokreni_server()