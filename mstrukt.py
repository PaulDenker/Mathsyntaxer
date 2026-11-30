

'''
Задача этого модуля в том чтобы перехватывая символы формировать из них разметку latex.
Так, чтобы это было возможно быстрее.

Мне нравится немецкий, а ещё есть желание сопротивляться экспансии английского языка.
Обозначение переменных будет компромиссном между желанием и здравым смыслом.
'''

class Dummsack:

    def __init__(self, eltern = None):
        self.eltern  = eltern
        self.inhalt = str()
        self.gefullt_flag = False

    @property
    def ist_gefullt(self):
        return self.gefullt_flag

    def __call__(self, symbol):
        if not self.ist_gefullt:
            if symbol == ' ':
                if self.inhalt != '':
                    self.gefullt_flag = True
                    return
            else:
                self.inhalt += symbol
                return


class Klugsack(Dummsack):

    def __call__(self, symbol):
        #Кушаем символы и реагируем на стоп-символы.
        if not self.ist_gefullt:
            if symbol == ' ':
                if self.inhalt != '':
                    self.gefullt_flag = True
                    return
            if symbol in '+-':
                if self.inhalt != '':
                    self.gefullt_flag = True
                    self.eltern.neukind()
                    self.eltern.neubind(symbol)
                    return
            else:
                self.inhalt += symbol
                return

class Sum:
    def __init__(self, eltern = None):
        self.eltern = eltern
        self.kinder = [Klugsack(self)]
        self.binder = list()
        self.hungerkind = self.kinder[0]#голодная ветка
        self.gefullt_flag = False

    def __call__(self, symbol):
        
        self.hungerkind(symbol)

    @property
    def inhalt(self):
        inhalt_list = []
        for kind, bind in zip(self.kinder, self.binder):
            inhalt_list.append(kind.inhalt)
            inhalt_list.append(bind)
        inhalt_list.append(self.kinder[-1].inhalt)
        return ' '.join(inhalt_list)
        

    def neukind(self):
        self.kinder.append(Klugsack(self))
        self.hungerkind = self.kinder[-1]

    def neubind(self, bindsymbol):
        self.binder.append(bindsymbol)
        

    def kindidx(self, kind):
        return next((i for i, c in enumerate(self.kinder) if c is kind), None)



    
sum = Sum()
while True:
    x = input()
    sum(x)
    print(sum.inhalt)



