class Stamm:
    def __init__(self, start_cls=None):
        if not start_cls:
            self.kinder = Absatz(self)
        else:
            self.kinder = start_cls(self)

    def __call__(self, symbol):
        self.kinder(symbol)

    def austausch_kind(self, kind, ansteller_obj):
        self.kinder = ansteller_obj

class Absatz:
    STOP_SYMBOL = '\n'
    def __init__(self, eltern=None):
        self.eltern = eltern
        self.symbol = ''
        self._inhalt = ''
        self.ist_gefullt = False
        self.introstamm = None
        self.roh_inhalt = ''
        self.erstarrter_inhalt = ''

    def inhalt(self):
        return self._inhalt

    def __call__(self, symbol):
        self.symbol = symbol
        self.roh_inhalt += symbol
        if self.ist_gefullt: return
        if self.stop_dienst(): return
        self.introspektion()

    def stop_dienst(self):
        if self.symbol == self.STOP_SYMBOL:
            if self._inhalt:
                self.ist_gefullt = True
                self.reflex()
                return True
            else:
                return True
        return False

    def reflex(self):
        if self._inhalt[:3] == 'tx':
            ansteller = Text(self.eltern)
            self.eltern.austausch_kind(self, ansteller)
        if self._inhalt[:3] == 'etx':
            if isinstance(self.eltern,Text):
                self.eltern.abzien()
                self.eltern('etx')

    def introspektion(self):
        if self.symbol == '$' and not self.introstamm:
            self.introstamm = Stamm(Sack)
            self.erstarrter_inhalt = self._inhalt
            return
            
        A = (self.roh_inhalt.count('$')%2 == 0)
        if self.symbol == '$' and A:
            self.introstamm = None
            self.erstarrter_inhalt = ''
            return
    
        if self.introstamm:
            self.introstamm(self.symbol)
            self._inhalt = self.erstarrter_inhalt + f'${self.introstamm.kinder.inhalt()}$'
        else:
            self._inhalt += self.symbol
        


class Text(Absatz):
    STOP_SYMBOL = 'etx'
    def __init__(self, eltern=None):
        super().__init__(eltern)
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
                else:
                    self.neukind()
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
            teile.append(self.kinder[i].inhalt())
        self._inhalt = r'\n'.join(teile)
    
    def neukind(self):
        kind = Absatz(self)
        self.kinder.append(kind)
        self.hungerkind = self.kinder[-1]
    
    def austausch_kind(self, kind, obj):
        i = self.kinder.index(kind)
        self.kinder[i] = obj
        if self.hungerkind is kind:
            self.hungerkind = self.kinder[i]
    
    def abzien(self):
        self.kinder.pop()

class PreSack(Absatz):
    STOP_SYMBOL = None
    def __init__(self, eltern=None):
        super().__init__(eltern)
        self.sgn = '+'

    def summand_inhalt(self, position):
        if position == 0:
            return self.inhalt()
        else:
            return f' {self.sgn} {self._inhalt}'

    def faktor_inhalt(self):
        if self.sgn == '-': return f'-{self._inhalt}'
        else: return self._inhalt

    def inhalt(self):
        if self.sgn == '-': return f'-{self._inhalt}'
        else: return self._inhalt

class Sack(PreSack):
    STOP_SYMBOL = ' '
    def __init__(self, eltern=None):
        super().__init__(eltern)

    def __call__(self, symbol):
        self.symbol = symbol
        self.roh_inhalt += symbol
        if self.ist_gefullt: return
        if self.stop_dienst(): return
        if self.sgn_dienst(): return
        self.introspektion()
    
    def stop_dienst(self):
        if self.introstamm: return False
        if self.symbol == self.STOP_SYMBOL:
            if self._inhalt:
                self.ist_gefullt = True
                self.reflex()
                return True
            else:
                return True
        return False

    def sgn_dienst(self):
        if not self._inhalt and self.symbol == '-':
            self.sgn = '-'
            return True
        if not self._inhalt and self.symbol == '+':
            return True
        return False

    def introspektion(self):
        if self.symbol == '{' and not self.introstamm:
            self.introstamm = Stamm(Sack)
            self.erstarrter_inhalt = self._inhalt
            return
        
        A = (self.roh_inhalt.count('{') == self.roh_inhalt.count('}'))
        if self.symbol == '}' and A:
            self.introstamm = None
            self.erstarrter_inhalt = ''
            return

        if self.introstamm:
            self.introstamm(self.symbol)
            self._inhalt = self.erstarrter_inhalt + self.introstamm.kinder.inhalt()
        else:
            self._inhalt += self.symbol



    def reflex(self):
        kommand_dct = {
            'kpr': KurzProdukt,
            'gl':Gleiheit,
            'sm': Summe,
            'pr': Produkt,
            'fr': Fraction,
            '(': Klammern
        }
        for kommand_name in list(kommand_dct.keys()):
            if self._inhalt[:len(kommand_name)] == kommand_name:
                cls = kommand_dct[kommand_name]
                if self._inhalt.replace(kommand_name,'').isdigit():
                    ansteller = cls(self.eltern, self.sgn)
                    ansteller.arnitat = int(self._inhalt.replace(kommand_name,''))
                    self.eltern.austausch_kind(self, ansteller)
                else:
                    ansteller = cls(self.eltern, self.sgn)
                    self.eltern.austausch_kind(self, ansteller)
        if self._inhalt == 'esm':
            if isinstance(self.eltern,Summe):
                self.eltern.abzien()
                self.eltern('esm')
        elif self._inhalt == 'epr':
            if isinstance(self.eltern,Produkt) or isinstance(self.eltern,KurzProdukt):
                self.eltern.abzien()
                self.eltern('epr')



class Summe(PreSack):
    STOP_SYMBOL = 'esm'
    def __init__(self, eltern=None, sgn = '+'):
        super().__init__(eltern)
        self.sgn = sgn
        self.arnitat = 20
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
            elif len(self.kinder) == self.arnitat:
                self.ist_gefullt = True
                self.eltern(symbol)
                return
            else:
                self.neukind()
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

class Gleiheit(Summe):
    STOP_SYMBOL = 'egl'
    def __init__(self, eltern=None, sgn='+'):
        super().__init__(eltern, sgn)

    def mach_inhalt(self):
        teile = []
        for i in range(len(self.kinder)):
            teile.append(self.kinder[i].inhalt())
        self._inhalt = ' = '.join(teile)
    

class Fraction(Summe):
    STOP_SYMBOL = 'efr'
    def __init__(self, eltern=None, sgn='+'):
        super().__init__(eltern, sgn)
        self.arnitat = 2

    def mach_inhalt(self):
        zahler = self.kinder[0].inhalt()
        nenner = ''
        if len(self.kinder) > 1 and self.kinder[1]:
            nenner = self.kinder[1].inhalt()
        self._inhalt = ' \\frac{'+zahler+'}{'+nenner+'} '


class Produkt(Summe):
    STOP_SYMBOL = 'epr'
    def __init__(self, eltern=None, sgn='+'):
        super().__init__(eltern, sgn)

    def mach_inhalt(self):
        teile = [kind.inhalt() for kind in self.kinder]
        self._inhalt = ' \\cdot '.join(teile)

class KurzProdukt(Produkt):
    STOP_SYMBOL = 'epr'
    def __init__(self, eltern=None, sgn='+'):
        super().__init__(eltern, sgn)

    def mach_inhalt(self):
        teile = [kind.inhalt() for kind in self.kinder]
        self._inhalt = ''.join(teile)

class Klammern(PreSack):
    def __init__(self, eltern = None, sgn = '+'):
        super().__init__(eltern)
        self.sgn = sgn
        self.kinder = Sack(self)

    def __call__(self, symbol):
        if self.ist_gefullt:
            return
        if self.kinder.ist_gefullt:
            self.ist_gefullt = True
            self.eltern(symbol)
            return
        self.kinder(symbol)
        self.mach_inhalt()

    def mach_inhalt(self):
        self._inhalt = f'({self.kinder.inhalt()})'

    def austausch_kind(self, kind, ansteller_obj):
        self.kinder = ansteller_obj


'''      
while True:
    try:
        s = input()
    except EOFError:
        break
    ausdruck = Stamm()
    for symbol in s:
        ausdruck(symbol)
    print(ausdruck.kinder.inhalt())
'''