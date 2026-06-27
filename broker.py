class Broker:
    def __init__(self):
        self.pretplate = {}

    def pretplati(self, kategorija, klijent):
        if kategorija not in self.pretplate:
            self.pretplate[kategorija] = []

        if klijent not in self.pretplate[kategorija]:
            self.pretplate[kategorija].append(klijent)

    def posalji_dogadjaj(self, kategorija, poruka):
        broj = 0

        if kategorija in self.pretplate:
            for klijent in self.pretplate[kategorija]:
                try:
                    klijent.send((poruka + "\n").encode("utf-8"))
                    broj += 1
                except:
                    pass

        return broj

    def vrati_pretplate(self, klijent):
        lista = []

        for kategorija in self.pretplate:
            if klijent in self.pretplate[kategorija]:
                lista.append(kategorija)

        return lista

    def ukloni_klijenta(self, klijent):
        for kategorija in self.pretplate:
            if klijent in self.pretplate[kategorija]:
                self.pretplate[kategorija].remove(klijent)