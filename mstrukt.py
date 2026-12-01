class Sack:
    def __init__(self, eltern=None):
        self.STOP_SYMBOL = ' '
        self.eltern = eltern
        self.inhalt = ''
        self.gefullt_flag = False

    @property
    def ist_gefullt(self):
        return self.gefullt_flag

    def __call__(self, symbol):
        if self.gefullt_flag:
            return             
        self.inhalt += symbol

    def stop_verhalten(self):
        if self.inhalt:
            self.gefullt_flag = True


class Summe:
    def __init__(self, eltern=None):
        self.STOP_SYMBOL = ' '
        self.eltern = eltern
        self.kinder = []
        self.binder = []
        self.gefullt_flag = False
        self.neukind()

    def __call__(self, symbol):
        if self.gefullt_flag:
            return
        if symbol == self.STOP_SYMBOL: self.stop_verhalten()
        elif symbol in '+-': self.ziehen_verhalten(symbol)
        else: self.hunger_verhalten(symbol)

    def stop_verhalten(self):
        self.hungerkind.stop_verhalten()
        if all(kind.ist_gefullt for kind in self.kinder):
            self.gefullt_flag = True

    def ziehen_verhalten(self, symbol):
        if self.hungerkind.inhalt != '':
            self.hungerkind.gefullt_flag = True
            self.neukind()
            self.neubind(symbol)

    def hunger_verhalten(self, symbol):
        self.hungerkind(symbol)

    @property
    def inhalt(self):
        teile = [self.kinder[0].inhalt]
        for i in range(1, len(self.kinder)):
            bind = self.binder[i - 1] if i - 1 < len(self.binder) else ''
            teile.append(f' {bind} ' if bind else ' ')
            teile.append(self.kinder[i].inhalt)
        return ''.join(teile).strip()

    def neukind(self):
        self.kinder.append(Sack(self))
        self.hungerkind = self.kinder[-1]

    def neubind(self, bindsymbol):
        self.binder.append(bindsymbol)


while True:
    try:
        s = input()
    except EOFError:
        break
    ausdruck = Summe()
    for symbol in s:
        ausdruck(symbol)
    print(f'|{ausdruck.inhalt}|',ausdruck.gefullt_flag)
