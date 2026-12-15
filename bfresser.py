import sys, tty, termios, time, select, os, atexit

from mstrukt import Stamm

class TerminalKeyTrigger:

    def __init__(self, stream=sys.stdin, timeout=0.05):
        self.stream = stream
        self.fd = stream.fileno()
        self.timeout = timeout
        self._saved = None

    def init(self):
        """Отключает эхо и канонический режим. Повторный вызов безопасен."""
        if self._saved is None:
            self._saved = termios.tcgetattr(self.fd)
            new = list(self._saved)
            # ECHO — не печатать символы, ICANON — читать клавиши без Enter.
            # ISIG не трогаем, поэтому Ctrl+C продолжает работать.
            new[3] &= ~(termios.ECHO | termios.ICANON)
            termios.tcsetattr(self.fd, termios.TCSADRAIN, new)
            atexit.register(self.restore)

    def restore(self):
        """Возвращает настройки терминала. Повторный вызов безопасен."""
        if self._saved is not None:
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self._saved)
            self._saved = None

    def trig(self):
        """Неблокирующая проверка: True, если нажата любая клавиша."""
        r, _, _ = select.select([self.stream], [], [], self.timeout)
        if r:
            os.read(self.fd, 1)  # «съедаем» байт, чтобы не мешал дальше
            return True
        return False

    @staticmethod
    def clear():
        """Стирает экран и ставит курсор в левый верхний угол."""
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()



class Buchstaber:

    ENTER = '\r'
    BACKSPACE = '\x7f'
    ESC = '\x1b'
    TAB = '\t'
    RAMA = 50

    def __init__(self, name=''):
        self.name = name
        self.mode = 'tiping'
        self.loop_flag = True
        self.roh = str()
        self.printable = str()
        self.markiert = str()
        #self.process()

    @staticmethod
    def tiping_algoritm(text):
        stamm = Stamm()
        for bst in text:
            stamm(bst)
        return stamm.kinder.inhalt()


    def get_aktuell(self):
        text = self.markiert.replace(r' \n ','\n')
        text = self.markiert.replace(r' \n','\n')
        text = self.markiert.replace(r'\n ','\n')
        text = self.markiert.replace(r'\n','\n')
        text = text.replace('\\end','')
        return text

    @staticmethod
    def _read_char(fd):
        b = os.read(fd, 1)
        if not b:
            return b
        lead = b[0]
        if lead >= 0xF0:
            n = 3
        elif lead >= 0xE0:
            n = 2
        elif lead >= 0xC0:
            n = 1
        else:
            n = 0
        return b + os.read(fd, n)


    def get_key(self, timeout=0.05):
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            #ch = os.read(fd, 1)
            # читаем через os.read, не через sys.stdin
            ch = self._read_char(fd)
            if ch != b'\x1b':
                return ch.decode('utf-8', errors='replace')
            rest = b''
            while select.select([sys.stdin], [], [], timeout)[0]:
                rest += os.read(fd, 1)
                if len(rest) >= 5:
                    break
            return (b'\x1b' + rest).decode('utf-8', errors='replace')
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    def pause(self, seconds=4):
        """Пауза: нажатия во время неё «съедаются», можно выйти раньше."""
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        end = time.monotonic() + seconds
        try:
            tty.setraw(fd)
            while True:
                rest = end - time.monotonic()
                if rest <= 0:
                    break
                r, _, _ = select.select([fd], [], [], rest)
                if r:
                    self._read_char(fd)  # забираем клавишу (и ESC-последовательность целиком)
                    break  # уберите break, если хотите, чтобы пауза всегда длилась 4 секунды
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


    def ramer(self, text):
        result = text
        if len(text) > self.RAMA: result = self.name+text[-self.RAMA+len(self.name):]
        return result

    def reprint(self):
        text = self.roh
        self.printable = ''.join(c if c.isprintable() else ascii(c)[1:-1] for c in text)
        self.printable = self.printable.replace(r'\n', ' ')
        self.markiert = ''.join(c if c.isprintable() else ascii(c)[1:-1] for c in self.markiert)

    def redraw(self):
        self.markiert = self.tiping_algoritm(self.roh)
        self.reprint()
        sys.stdout.write("\r\033[2K")
        sys.stdout.write(f"{self.ramer(self.printable)}\r\n")
        sys.stdout.write("\033[2K")
        sys.stdout.write(f"{self.ramer(self.markiert)}\033[1A\r")
        sys.stdout.write(f"{self.name}{self.ramer(self.printable)}\r")

        
        sys.stdout.write(f"\033[{len(self.name)+len(self.ramer(self.printable))}C")
        sys.stdout.flush()

    def tiping_processor(self, char):
        if char == self.BACKSPACE:
            self.roh = self.roh[:-1]
        elif char == self.ESC:
            print("\033[2J\033[H")
            print('1 - show\n2 - send\ne - exit')
            self.mode = 'set'
            return
        elif char == self.ENTER:
            self.roh += '\n'
        else:
            self.roh += char
        self.redraw()


    def modes_processor(self, char):
        if char == '1':
            print("\033[2J\033[H")
            aktuell = self.get_aktuell()
            print(aktuell)
            self.pause(20)
            print("\033[2J\033[H")
            self.mode = 'tiping'
            self.redraw()
        elif char == '2':
            print("\033[2J\033[H")
            self.loop_flag = False
        elif char == 'e':
            self.markiert = ''
            self.loop_flag = False




    def process(self):
        self.redraw()
        while self.loop_flag:
            ch = self.get_key()
            if self.mode == 'tiping': self.tiping_processor(ch)
            if self.mode == 'set': self.modes_processor(ch)
            if '\\end' in self.roh:
                print("\033[2J\033[H")
                self.loop_flag = False
        return self.get_aktuell()

    def __call__(self):
        self.process()
        return self.get_aktuell()

bsch = Buchstaber()
bsch.process()