class Stamm:
    def __init__(self):
        self.kinder = Sack(self)

    def __call__(self, symbol):
        self.kinder(symbol)

    def austausch_kind(self, kind, ansteller_obj):
        self.kinder = ansteller_obj

class PreSack:
    def __init__(self, eltern = None):
        self.eltern = eltern
        self.symbol = ''
        self.sgn = '+'
        self._inhalt = ''
        self.ist_gefullt = False

    def summand_inhalt(self, position):
        if position == 0:
            return self.inhalt()
        else:
            return f' {self.sgn} {self._inhalt}'

    def faktor_inhalt(self):
        if self.sgn == '-': return f'(-{self._inhalt})'
        else: return self._inhalt

    def inhalt(self):
        if self.sgn == '-': return f'-{self._inhalt}'
        else: return f'{self._inhalt}'

class Sack(PreSack):
    STOP_SYMBOL = ' '
    def __init__(self, eltern=None):
        super().__init__(eltern)

    def __call__(self, symbol):
        self.symbol = symbol
        if self.ist_gefullt: return
        if symbol == self.STOP_SYMBOL:
            if self._inhalt:
                self.ist_gefullt = True
                return
            else:
                return
        if not self._inhalt and symbol == '-':
            self.sgn = '-'
            return
        if not self._inhalt and symbol == '+':
            return
        self._inhalt += symbol
        self.reflex()


    def reflex(self):
        if self._inhalt == 'sm':
            ansteller = Summe(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)
        elif self._inhalt == 'pr':
            ansteller = Produkt(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)
        elif self._inhalt == '(':
            ansteller = Klammern(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)
        elif self._inhalt == 'esm':
            if isinstance(self.eltern,Summe):
                self.eltern.abzien()
                self.eltern('esm')
        elif self._inhalt == 'epr':
            if isinstance(self.eltern,Produkt):
                self.eltern.abzien()
                self.eltern('epr')



class Summe(PreSack):
    STOP_SYMBOL = 'esm'
    def __init__(self, eltern=None, sgn = '+'):
        super().__init__(eltern)
        self.sgn = sgn
        self.kinder = []
        self.neukind()

    def __call__(self, symbol):
        self.symbol = symbol
        if self.ist_gefullt:
            return
        self.gefullt_prufung()
        if not self.hungerkind:
            if symbol == self.STOP_SYMBOL:
                self.ist_gefullt = True
                return
            else: self.neukind()
        self.hungerkind(symbol)
        self.mach_inhalt()
    
    def gefullt_prufung(self):
        if self.symbol == self.STOP_SYMBOL:
            self.hungerkind.ist_gefullt = True
            self.hungerkind = None
        if all(kind.ist_gefullt for kind in self.kinder):
            self.hungerkind = None

    def mach_inhalt(self):
        teile = []
        for i in range(len(self.kinder)):
            teile.append(self.kinder[i].summand_inhalt(i))
        self._inhalt = ''.join(teile)

    def neukind(self):
        kind = Sack(self)
        self.kinder.append(kind)
        self.hungerkind = self.kinder[-1]

    def austausch_kind(self, kind, obj):
        i = self.kinder.index(kind)
        self.kinder[i] = obj
        if self.hungerkind is kind:
            self.hungerkind = self.kinder[i]

    def abzien(self):
        self.kinder.pop()

class Produkt(Summe):
    STOP_SYMBOL = 'epr'
    def __init__(self, eltern=None, sgn='+'):
        super().__init__(eltern, sgn)

    def mach_inhalt(self):
        teile = [kind.faktor_inhalt() for kind in self.kinder]
        self._inhalt = '*'.join(teile)

class Klammern(PreSack):
    STOP_SYMBOL = ')'
    def __init__(self, eltern = None, sgn = '+'):
        super().__init__(eltern)
        self.sgn = sgn
        self.kinder = Sack(self)

    def __call__(self, symbol):
        if self.ist_gefullt:
            return
        if symbol == self.STOP_SYMBOL:
            self.kinder.ist_gefullt = True
            self.ist_gefullt = True
            return
        self.kinder(symbol)
        self.mach_inhalt()

    def mach_inhalt(self):
        self._inhalt = f'({self.kinder.inhalt()})'

    def austausch_kind(self, kind, ansteller_obj):
        self.kinder = ansteller_obj


        
while True:
    try:
        s = input()
    except EOFError:
        break
    ausdruck = Stamm()
    for symbol in s:
        ausdruck(symbol)
    print(ausdruck.kinder.inhalt())
