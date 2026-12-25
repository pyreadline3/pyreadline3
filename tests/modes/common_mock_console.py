"""A stand-in for the console which a mode writes to."""


class MockConsole:
    def __init__(self):
        self.bell_count = 0
        self.text = ""

    def size(self):
        return (1, 1)

    def cursor(self, visible=None, size=None):
        pass

    def bell(self):
        self.bell_count += 1

    def write(self, text):
        self.text += text
