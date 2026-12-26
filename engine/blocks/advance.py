from block import Block

class AdvanceBlock(Block):
    def __init__(self, a, b=0, label=None, operation = "ADVANCE", name = None):
        super().__init__(label,operation,name)
        self.a = a
        self.b = b

    def getA(self):
        return self.a

    def getB(self):
        return self.b