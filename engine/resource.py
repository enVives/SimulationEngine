
from collections import deque

class Resource:

    def __init__(self, name):
        self.name = name
        self.busy = False
        self.waiting_queue = deque()

        # Estadístiques
        self.entries = 0
        self.total_busy_time = 0.0
        self.busy_since = None

    def getName(self):
        return self.name

    def isBusy(self):
        return self.busy

    def addTransaction(self, transaction):
        self.waiting_queue.append(transaction)

    def removeTransaction(self):
        if self.waiting_queue:
            return self.waiting_queue.popleft()
        return None

    def seize(self, current_time):
        if self.busy:
            return False

        self.busy = True
        self.busy_since = current_time
        self.entries += 1

        return True

    def release(self, current_time):
        self.total_busy_time += current_time - self.busy_since

        if self.waiting_queue:
            self.busy_since = current_time
            self.entries += 1
            return self.removeTransaction()

        self.busy = False
        self.busy_since = None
        return None

    def get_statistics(self, simulation_time):
        busy_time = self.total_busy_time

        if self.busy:
            busy_time += simulation_time - self.busy_since

        utilization = (
            busy_time / simulation_time * 100
            if simulation_time > 0 else 0
        )

        avg_time = (
            busy_time / self.entries
            if self.entries > 0 else 0
        )

        return {
            "utilization": utilization,
            "entries": self.entries,
            "avg_time": avg_time,
            "available": not self.busy
        }