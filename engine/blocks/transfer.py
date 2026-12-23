from block import Block
import random

class TransferBlock(Block):
    def __init__(self, a=0, b=None, c=None, label=None, operation = "TRANSFER", name=None):
        super().__init__(label, operation , name)
        self.a = a
        self.b = b
        self.c = c

    def getDestination(self):
        if self.a == 0:
            return self.b

        if random.random() < self.a:
            return self.b if self.b is not None else "NEXT"

        return self.c if self.c is not None else "NEXT"
