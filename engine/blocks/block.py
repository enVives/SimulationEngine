class Block:
    def __init__(self, label=None):
        self.label = label

    def execute(self, engine, transaction):
        raise NotImplementedError