import socket
import threading
import time

HOST = "127.0.0.1"
PORT = 5000

KATEGORIJE = ["ispiti", "domaci", "predavanja", "rezultati", "obavestenja"]


def primi_poruke(client):
    while True:
        try:
            poruka = client.recv(1024).decode("utf-8")

            if not poruka:
                break

            print("\n" + poruka.strip())

        except:
            break


def prikazi_meni():
    print("\n--- MENI ---")
    print("1. Pretplati se na kategoriju")
    print("2. Posalji novi dogadjaj")
    print("3. Prikazi kategorije")
    print("4. Prikazi moje pretplate")
    print("5. Izlaz")


def prikazi_kategorije():
    print("\nDostupne kategorije:")
    for kategorija in KATEGORIJE:
        print("-", kategorija)


def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
    except:
        print("Greska: server nije pokrenut.")
        return

    poruka_servera = client.recv(1024).decode("utf-8")
    print(poruka_servera.strip())

    ime = input("Ime: ")
    client.sendall((ime + "\n").encode("utf-8"))

    nit = threading.Thread(target=primi_poruke, args=(client,))
    nit.daemon = True
    nit.start()

    time.sleep(0.5)

    while True:
        prikazi_meni()
        opcija = input("Izaberite opciju: ")

        if opcija == "1":
            prikazi_kategorije()
            kategorija = input("Unesite kategoriju: ").lower()

            if kategorija not in KATEGORIJE:
                print("Greska: uneli ste nepostojecu kategoriju.")
            else:
                client.sendall((f"SUBSCRIBE|{kategorija}\n").encode("utf-8"))
                time.sleep(0.5)

        elif opcija == "2":
            prikazi_kategorije()
            kategorija = input("Unesite kategoriju dogadjaja: ").lower()

            if kategorija not in KATEGORIJE:
                print("Greska: uneli ste nepostojecu kategoriju.")
            else:
                tekst = input("Unesite tekst dogadjaja: ")
                client.sendall((f"EVENT|{kategorija}|{tekst}\n").encode("utf-8"))
                time.sleep(0.5)

        elif opcija == "3":
            prikazi_kategorije()

        elif opcija == "4":
            client.sendall("MY_SUBSCRIPTIONS\n".encode("utf-8"))
            time.sleep(0.5)

        elif opcija == "5":
            client.sendall("EXIT\n".encode("utf-8"))
            print("Odjavili ste se sa sistema.")
            break

        else:
            print("Nepostojeca opcija.")

    client.close()


main()