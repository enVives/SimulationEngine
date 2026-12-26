from block import Block

class SeizeBlock(Block):
    def __init__(self, resource, label=None, operation = "SEIZE", name = None):
        super().__init__(label,operation,name)
        self.resource = resource

    def getResource(self):
        return self.resource