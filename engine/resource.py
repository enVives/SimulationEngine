from collections import deque

class Resource:

    def __init__(self, name):
        self.name = name
        self.busy = False
        self.waiting_queue = deque()

    def isBusy(self):
        return self.busy

    def addTransaction(self, transaction):
        self.waiting_queue.append(transaction)

    def removeTransaction(self):
        if self.waiting_queue:
            return self.waiting_queue.popleft()
        return None

    def seize(self):
        if self.busy:
            return False

        self.busy = True
        return True

    def release(self):
        if self.waiting_queue:
            return self.removeTransaction()

        self.busy = False
        return None