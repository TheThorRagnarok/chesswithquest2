# Statistika jednoho hráče během partie.
# Po každém tahu dostane seznam událostí (např. ["brani_Kůň_Pěšák", 1])
# a přičte je do počítadel. Kvesty se pak jen ptají:
# "kolik už má hráč v počítadle X?"
# Statistika nezná třídu Tah – dostává jen hotový seznam událostí.


class StatistikaHrace:
    def __init__(self):
        # slovník počítadel, např. {"tahy": 12, "brani": 3, "brani_Pěšák": 2}
        self.pocitadla = {}

    def hodnota(self, klic):
        # Vrátí stav počítadla (0, pokud ještě neexistuje)
        if klic in self.pocitadla:
            return self.pocitadla[klic]
        return 0

    def pricti(self, klic, kolik):
        self.pocitadla[klic] = self.hodnota(klic) + kolik

    def zaznamenej(self, udalosti):
        # udalosti = seznam dvojic [klíč, kolik], které vrátí Tah.udalosti()
        for udalost in udalosti:
            self.pricti(udalost[0], udalost[1])
