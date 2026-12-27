class Transaction:
    def __init__(self, tid, cb, nb, exec, priority, generator_position):
        self.id = tid
        self.current_block = cb
        self.next_block = nb
        self.exec = exec
        self.priority = priority

        self.queue_entry_times = {}  # Informació d'entrada a cada cua
        self.waiting_time = 0

        self.generator_position = generator_position

    def getGenerator(self):
        return self.generator_position

    def getCurrentBlock(self):
        return self.current_block

    def getNextBlock(self):
        return self.next_block

    def setCurrentBlock(self, n):
        self.current_block = n

    def setNextBlock(self, n):
        self.next_block = n

    def increaseBlock(self):
        self.current_block += 1
        self.next_block += 1

    def getId(self):
        return self.id

    def getTime(self):
        return self.exec

    def setTime(self, time):
        self.exec = time

    def __repr__(self):
        return f"('{self.id}','{self.current_block}','{self.next_block}','{self.exec}')"