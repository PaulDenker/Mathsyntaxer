class Alphabet:
    def __init__(self):

        self.abc = (
            '0123456789'
            'abcdefghijklmnopqrstuvwxyz?-.,;:" '
            'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
            'абвгдеёжзийклмнопрстуфхцчшщэюяыъь'
            'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЭЮЯЫЪЬ'
            '_-+*()&^%$#@!~<>|/[]'
            '{}'
            '\\'
            '\t\n\r'
        )

    def __call__(self,symbol):
        if symbol in self.abc: return symbol
        else: return ''

    def lesbar(self, symbol):
        if symbol in '\n\t\r': return ' '
        else: return symbol

    def flachung(self, text):
        flach_text = ''
        for ch in text:
            if ch == '\n':
                flach_text += r'\n'
            else:
                flach_text += ch
        return flach_text
