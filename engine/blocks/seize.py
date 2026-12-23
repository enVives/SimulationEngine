from block import Block

class SeizeBlock(Block):
    def __init__(self, resource, label=None, operation = "SEIZE", name = None):
        super().__init__(label,operation,name)
        self.resource = resource

    def execute(self, engine, transaction):
        if self.resource.busy:
            self.resource.waiting_queue.append(transaction)
        else:
            self.resource.busy = True
            transaction.increaseBlock()