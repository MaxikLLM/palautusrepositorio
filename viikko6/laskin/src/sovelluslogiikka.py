class Sovelluslogiikka:
    def __init__(self, arvo=0):
        self._arvo = arvo
        self._ed_arvo = []

    def miinus(self, operandi):
        self._ed_arvo.append(self._arvo)
        self._arvo = self._arvo - operandi

    def plus(self, operandi):
        self._ed_arvo.append(self._arvo)
        self._arvo = self._arvo + operandi

    def nollaa(self):
        self._ed_arvo.append(self._arvo)
        self._arvo = 0

    def kumoa(self):
        if len(self._ed_arvo) > 0:
            self._arvo = self._ed_arvo.pop()

    def aseta_arvo(self, arvo):
        self._arvo = arvo

    def arvo(self):
        return self._arvo

