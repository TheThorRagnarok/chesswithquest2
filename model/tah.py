from model.kral import Kral
from model.pesak import Pesak
from model.dama import Dama

# Hodnota figurek v bodech (klasické šachové hodnocení)
HODNOTY_FIGUREK = {
    "Pěšák": 1,
    "Kůň": 3,
    "Střelec": 3,
    "Věž": 5,
    "Dáma": 9,
    "Král": 0,
}

# Čtyři středová pole d5, e5, d4, e4 jako [radek, sloupec]
STREDOVA_POLE = [[3, 3], [3, 4], [4, 3], [4, 4]]

class Tah:
    def __init__(self, vychozi_pozice, cilova_pozice, figurka, typ_tahu):
        self.vychozi_pozice = vychozi_pozice
        self.cilova_pozice = cilova_pozice
        self.figurka = figurka
        self.typ_tahu = typ_tahu          # "normalni", "brani", "rosada"
        self.vyhozena_figurka = None      # figurka, kterou tah sebral
        self.promena = False              # True, pokud se pěšák proměnil v dámu

    def over_platnost(self):
        # Kontroluje jen to, že obě pozice leží na desce.
        # Pravidla šachu kontroluje RevizorTahu.
        for pozice in [self.vychozi_pozice, self.cilova_pozice]:
            for souradnice in pozice:
                if not (0 <= souradnice < 8):
                    return False
        return True

    def proved_tah(self, herni_plocha):
        # Provede tah na herní ploše (tah už musí být ověřený RevizoremTahu)
        cil = herni_plocha.vrat_obsah(self.cilova_pozice)

        # 1) braní – sebranou figurku dáme mezi vyhozené
        if cil is not None:
            self.vyhozena_figurka = cil
            self.typ_tahu = "brani"
            if cil.barva == 0:
                herni_plocha.vyhozene_figurky_b.append(cil)
            else:
                herni_plocha.vyhozene_figurky_c.append(cil)

        # 2) přesun figurky
        herni_plocha.odeber_figurku(self.vychozi_pozice)
        herni_plocha.poloz_figurku(self.figurka, self.cilova_pozice)
        self.figurka.pocet_tahu += 1

        # 3) rošáda – král jde o 2 pole do strany, věž přeskočí přes něj
        posun_sloupcu = self.cilova_pozice[1] - self.vychozi_pozice[1]
        if isinstance(self.figurka, Kral) and (posun_sloupcu == 2 or posun_sloupcu == -2):
            self.typ_tahu = "rosada"
            radek = self.vychozi_pozice[0]
            if posun_sloupcu == 2:
                # krátká rošáda: věž z h na f
                vez = herni_plocha.odeber_figurku([radek, 7])
                herni_plocha.poloz_figurku(vez, [radek, 5])
            else:
                # dlouhá rošáda: věž z a na d
                vez = herni_plocha.odeber_figurku([radek, 0])
                herni_plocha.poloz_figurku(vez, [radek, 3])
            vez.pocet_tahu += 1

        # 4) proměna pěšáka – na poslední řadě se z něj stane dáma
        if isinstance(self.figurka, Pesak):
            if self.cilova_pozice[0] == 0 or self.cilova_pozice[0] == 7:
                dama = Dama(self.figurka.barva)
                dama.pocet_tahu = self.figurka.pocet_tahu
                herni_plocha.poloz_figurku(dama, self.cilova_pozice)
                self.promena = True

        print(f"Tah proveden: {self.vychozi_pozice} -> {self.cilova_pozice}")

    def pole_na_text(self, souradnice):
        # [6, 4] -> "e2"
        pismena = "abcdefgh"
        return pismena[souradnice[1]] + str(8 - souradnice[0])

    def na_notaci(self):
        # Vrátí tah v dlouhé algebraické notaci, např. "e2-e4", "Ng1-f3", "e4xd5", "O-O"
        if self.typ_tahu == "rosada":
            if self.cilova_pozice[1] == 6:
                return "O-O"
            return "O-O-O"

        text = self.figurka.znacka + self.pole_na_text(self.vychozi_pozice)
        if self.vyhozena_figurka is not None:
            text = text + "x"
        else:
            text = text + "-"
        text = text + self.pole_na_text(self.cilova_pozice)
        if self.promena:
            text = text + "=Q"
        return text

    def udalosti(self):
        # Vrátí seznam událostí provedeného tahu jako dvojice [klíč, kolik],
        # např. [["tahy", 1], ["brani_Kůň_Pěšák", 1], ["hodnota", 1]].
        # Tah sám ví nejlíp, co se v něm stalo, takže ostatní třídy
        # (statistika, kvesty) nemusí znát jeho vnitřní atributy.
        vysledek = []
        nazev = self.figurka.nazev

        # každý tah a tahy jednotlivými figurkami
        vysledek.append(["tahy", 1])
        vysledek.append(["tah_" + nazev, 1])

        # braní
        if self.vyhozena_figurka is not None:
            obet = self.vyhozena_figurka.nazev
            vysledek.append(["brani", 1])                          # sebral cokoliv
            vysledek.append(["brani_" + obet, 1])                  # sebral např. pěšce
            vysledek.append(["brani_figurkou_" + nazev, 1])        # bral např. koněm
            vysledek.append(["brani_" + nazev + "_" + obet, 1])    # kůň sebral pěšce
            vysledek.append(["hodnota", HODNOTY_FIGUREK[obet]])    # body za sebranou figurku

        # speciální tahy
        if self.promena:
            vysledek.append(["promena", 1])
        if self.typ_tahu == "rosada":
            vysledek.append(["rosada", 1])

        # pěšák: dvojkrok a průnik na předposlední řadu
        if nazev == "Pěšák":
            posun = self.cilova_pozice[0] - self.vychozi_pozice[0]
            if posun == 2 or posun == -2:
                vysledek.append(["dvojkrok", 1])
            if self.figurka.barva == 0:
                predposledni_rada = 1       # bílý jde nahoru (k řádku 0)
            else:
                predposledni_rada = 6       # černý jde dolů (k řádku 7)
            if self.cilova_pozice[0] == predposledni_rada:
                vysledek.append(["predposledni", 1])

        # tah do středu šachovnice
        if self.cilova_pozice in STREDOVA_POLE:
            vysledek.append(["stred", 1])

        return vysledek

    def __str__(self):
        barva_text = "bílý" if self.figurka.barva == 0 else "černý"
        return f"{barva_text}: {self.na_notaci()} ({self.figurka.nazev})"
