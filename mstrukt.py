class Stamm:
    def __init__(self):
        self.kinder = Sack(self)

    def __call__(self, symbol):
        self.kinder(symbol)

    def austausch_kind(self, kind, ansteller_obj):
        self.kinder = ansteller_obj

class Sack:
    def __init__(self, eltern=None):
        self.STOP_SYMBOL = ' '
        self.eltern = eltern
        self.symbol = None
        self.sgn = '+'
        self.inhalt = ''
        self.ist_gefullt = False

    def __call__(self, symbol):
        self.symbol = symbol
        if self.ist_gefullt: return
        if symbol == self.STOP_SYMBOL:
            if self.inhalt:
                self.ist_gefullt = True
                return
            else:
                return
        if not self.inhalt and symbol == '-':
            self.sgn = '-'
            return
        if not self.inhalt and symbol == '+':
            return
        self.inhalt += symbol
        self.reflex()


    def reflex(self):
        if self.inhalt == 'sum':
            ansteller = Summe(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)
        elif self.inhalt == 'prod':
            ansteller = Prod(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)
        elif self.inhalt == '(':
            ansteller = Klammern(self.eltern, self.sgn)
            self.eltern.austausch_kind(self, ansteller)


class Summe:
    def __init__(self, eltern=None, sgn = '+'):
        self.STOP_SYMBOL = ' '
        self.eltern = eltern
        self.sgn = sgn
        self.ist_gefullt = False
        self.kinder = []
        self.neukind()

    def __call__(self, symbol):
        if self.ist_gefullt:
            return
        self.gefullt_prufung()
        if not self.hungerkind:
            if symbol == self.STOP_SYMBOL:
                self.ist_gefullt = True
                return
            else: self.neukind()
        self.hungerkind(symbol)
    
    def gefullt_prufung(self):
        if all(kind.ist_gefullt for kind in self.kinder):
            self.hungerkind = None

    @property
    def inhalt(self):
        erste, *rest = self.kinder
        z1 = erste.sgn if erste.sgn == '-' else ''
        teile = [f'{z1}{erste.inhalt}', *(f' {k.sgn} {k.inhalt}' for k in rest)]
        return ''.join(teile)

    def neukind(self):
        kind = Sack(self)
        self.kinder.append(kind)
        self.hungerkind = self.kinder[-1]

    def austausch_kind(self, kind, obj):
        i = self.kinder.index(kind)
        self.kinder[i] = obj
        if self.hungerkind is kind:
            self.hungerkind = self.kinder[i]

class Prod(Summe):
    @property
    def inhalt(self):
        teile = []
        for kind in self.kinder:
            if kind.sgn == '-': teile.append(f'({kind.sgn}{kind.inhalt})')
            else: teile.append(kind.inhalt)
        return '*'.join(teile)

class Klammern:
    def __init__(self, eltern = None, sgn = '+'):
        self.STOP_SYMBOL = ')'
        self.eltern = eltern
        self.sgn = sgn
        self.ist_gefullt = False
        self.kinder = Sack(self)

    def __call__(self, symbol):
        if self.ist_gefullt:
            return
        if self.kinder.ist_gefullt:
            if symbol == self.STOP_SYMBOL:
                self.ist_gefullt = True
                return
        self.kinder(symbol)

    @property
    def inhalt(self):
        return f'({self.kinder.inhalt})'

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
    print(ausdruck.kinder.inhalt)
