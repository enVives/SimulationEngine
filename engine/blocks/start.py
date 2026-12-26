from block import Block
import random

class StartBlock(Block):
    def __init__(self, n=1, label=None, operation = "START", name=None):
        super().__init__(label, operation,name)
        self.n = n

    def getRuns(self):
        return self.n
