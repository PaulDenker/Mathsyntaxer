import re


class Lexer:
    def __init__(self, eltern, schlussel):
        self.eltern = eltern
        self.schlaf = False
        self.schlussel = schlussel

    def reflex(self):
        trio = self.greifer()
        if not trio: return
        if trio and trio[2].ist_start:
            zahl = trio[0]
            if trio[2].ist_ziehbar:
                ansteller = trio[2].cls(self.eltern.eltern, self.eltern.sgn)
                if zahl is not None:
                    ansteller.arnitat = zahl
                self.eltern.eltern.austausch_kind(self.eltern, ansteller)
            if not trio[2].ist_ziehbar:
                ansteller = trio[2].cls(self.eltern.eltern, self.eltern.sgn)
                self.eltern.eltern.austausch_kind(self.eltern, ansteller)
        if trio and not trio[2].ist_start:
            if isinstance(self.eltern.eltern, trio[2].cls):
                self.eltern.eltern.abzien()
                self.eltern.eltern(trio[1])
    
    def greifer(self):
        for sch in self.schlussel.dct:
            escaped = re.escape(sch)
            pattern = re.compile(rf'^[1-9]\d*{escaped}$')
            if pattern.fullmatch(self.eltern._inhalt) is not None:
                zahl = int(self.eltern._inhalt.replace(sch,''))
                return zahl, sch, self.schlussel.dct[sch]
            if sch == self.eltern._inhalt:
                return None, sch, self.schlussel.dct[sch]
        return None
