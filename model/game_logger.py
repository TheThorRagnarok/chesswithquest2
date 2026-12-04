class GameLogger:
    def __init__(self, soubor):
        self.soubor = soubor

    def uloz_text(self, text):
        # Připíše text na konec souboru (jeden tah, splněný kvest
        # nebo celý PGN zápis na konci partie). Logger nezná třídu Tah.
        with open(self.soubor, "a", encoding="utf-8") as f:
            f.write(text + "\n")

    def vytvor_soubor(self, nazev):
        self.soubor = nazev
        with open(self.soubor, "w", encoding="utf-8") as f:
            f.write("")
        print(f"Soubor {self.soubor} vytvořen.")
