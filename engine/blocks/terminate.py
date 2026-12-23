from block import Block

class TerminateBlock(Block):
    def __init__(self, n=None, label=None, operation = "TERMINATE", name = None):
        super().__init__(label,operation,name)
        self.n = n

    def getN(self):
        return self.n