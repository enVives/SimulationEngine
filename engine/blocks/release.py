from block import Block

class ReleaseBlock(Block):
    def __init__(self, resource, label=None, operation = "RELEASE", name = None):
        super().__init__(label,operation,name)
        self.resource = resource

    def getResource(self):
        return self.resource