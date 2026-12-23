from block import Block

class AdvanceBlock(Block):
    def __init__(self, a, b=0, label=None, operation = "ADVANCE", name = None):
        super().__init__(label,operation,name)
        self.a = a
        self.b = b

    def execute(self, engine, transaction):
        delay = engine.calculate_delay(self.a, self.b)
        transaction.increaseBlock()
        engine.schedule(transaction, delay)