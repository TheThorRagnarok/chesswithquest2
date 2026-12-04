from model.tah import Tah


class GameManager:
    # GameManager je jediný "vlastník" tahu: jen on vytváří objekt Tah
    # a pracuje s ním. Ostatní třídy dostávají jen to, co opravdu
    # potřebují (souřadnice, text zápisu, seznam událostí).

    def __init__(self, plocha, hrac1, hrac2, game_logger, revizor_tahu, casovac,
                 kwest_manager, zapis):
        self.plocha = plocha
        self.aktivni_hrac = 0            # 0 = bílý, 1 = černý
        self.hraci = [hrac1, hrac2]      # hraci[0] je bílý, hraci[1] černý
        self.casovac = casovac
        self.game_logger = game_logger
        self.revizor_tahu = revizor_tahu
        self.kwest_manager = kwest_manager
        self.zapis = zapis               # ChessNotationWriter (zápis partie)
        self.cislo_tahu = 1              # číslo tahu v zápisu (1. e2-e4 e7-e5  2. ...)
        self.nove_kvesty = []            # kvesty splněné posledním tahem

    def proved_tah(self, vychozi, cilova):
        # Celé provedení tahu na jednom místě. Vrátí True/False.
        # 1) táhnout smí jen hráč, který je na tahu, a jen svou figurkou
        figurka = self.plocha.vrat_obsah(vychozi)
        if figurka is None or figurka.barva != self.aktivni_hrac:
            return False

        # 2) rozhodčí ověří, že tah je podle pravidel
        if not self.revizor_tahu.over_tah(vychozi, cilova):
            return False

        # 3) vytvoříme tah a ten se sám provede na desce
        tah = Tah(vychozi, cilova, figurka, "normalni")
        tah.proved_tah(self.plocha)

        # 4) logger a zápis partie dostanou jen hotový text, ne celý tah
        self.game_logger.uloz_text(str(tah))
        self.zapis.pridej_tah(tah.na_notaci(), self.cislo_tahu, figurka.barva)
        if figurka.barva == 1:
            self.cislo_tahu = self.cislo_tahu + 1   # po tahu černého začíná další číslo tahu

        # 5) statistika a kvesty dostanou jen seznam událostí tahu
        self.nove_kvesty = self.zpracuj_kvesty(tah)
        return True

    def zpracuj_kvesty(self, tah):
        # Zapíše do statistiky hráče, co se v tahu stalo,
        # a vrátí seznam kvestů, které tím hráč právě splnil.
        hrac = self.hraci[tah.figurka.barva]
        souper = 1 - tah.figurka.barva
        udalosti = tah.udalosti()

        # šach pozná jen rozhodčí, proto události o šachu přidá GameManager
        if self.revizor_tahu.check_sach(souper, self.plocha):
            udalosti.append(["sach", 1])
            # figurka, která teď stojí na cílovém poli (po proměně je to dáma)
            figurka = self.plocha.vrat_obsah(tah.cilova_pozice)
            if self.revizor_tahu.dava_sach(figurka, self.plocha):
                udalosti.append(["sach_" + figurka.nazev, 1])

        hrac.statistika.zaznamenej(udalosti)
        nove_splnene = self.kwest_manager.zkontroluj_kvesty(hrac)
        for kwest in nove_splnene:
            self.game_logger.uloz_text(f"  -> {hrac.uzivatel.jmeno} splnil kvest: {kwest.nazev}")
        return nove_splnene

    def zacni_tah(self, figurka):
        # Vrátí seznam polí, kam může figurka táhnout
        mozne = []
        if self.revizor_tahu:
            mozne = self.revizor_tahu.simuluj_move(figurka, self.plocha)
        return mozne

    def prepni_hrace(self):
        # Na tahu je druhý hráč, čas teď běží jemu
        self.aktivni_hrac = 1 - self.aktivni_hrac
        if self.casovac is not None:
            self.casovac.prepni_hrace(self.aktivni_hrac)

    def get_aktivni_hrac(self):
        return self.hraci[self.aktivni_hrac]

    def get_souper(self):
        return self.hraci[1 - self.aktivni_hrac]

    def uloz_log(self, text):
        # Uloží celý zápis partie na konec souboru
        self.game_logger.uloz_text(text)
        print("Log hry uložen.")

    def get_stav(self):
        # 0 = hra běží, 1 = šach, 2 = mat, 3 = pat (pro hráče na tahu)
        barva = self.aktivni_hrac
        if self.revizor_tahu.check_mat(barva, self.plocha):
            return 2
        if self.revizor_tahu.check_pat(barva, self.plocha):
            return 3
        if self.revizor_tahu.check_sach(barva, self.plocha):
            return 1
        return 0

    def najdi_uzivatele(self, uzivatelske_jmeno):
        for hrac in self.hraci:
            if hrac.uzivatel.uzivatelske_jmeno == uzivatelske_jmeno:
                return hrac.uzivatel
        return None

    def __str__(self):
        return f"GameManager – aktivní hráč: {self.aktivni_hrac}"
