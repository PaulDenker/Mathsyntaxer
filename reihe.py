from mstrukt import Stamm
from alphabet import Alphabet


class Reihe:
    def __init__(self):
        self.roh = ''
        self.lesbar = ''
        self.ergebnis = ''
        self.flach_ergebnis = ''
        self.abc = Alphabet()
        self.stamm = Stamm()


    def __call__(self, symbol):
        roh_ch = self.abc(symbol)
        if roh_ch:
            self.stamm(roh_ch)
            lesbar_ch = self.abc.lesbar(roh_ch)
            self.roh += roh_ch
            self.lesbar += lesbar_ch
            self.mach_ergebnis()

    def zuruckschlag(self):
        self.roh = self.roh[:-1]
        self.lesbar = self.lesbar[:-1]
        self.stamm = Stamm()
        for ch in self.roh:
            self.stamm(ch)
        self.mach_ergebnis()

    def mach_ergebnis(self):
        self.ergebnis = self.stamm.kinder.inhalt()
        self.flach_ergebnis = self.abc.flachung(self.ergebnis)


