class Queue:
    def __init__(self, name):
        self.name = name

        self.content = 0
        self.max_content = 0

        self.total_entries = 0
        self.zero_entries = 0

        self.total_waiting_time = 0.0
        self.nonzero_waiting_time = 0.0

        # Àrea sota la corba Q(t)
        self.area = 0.0
        self.last_update = 0.0

    def update_area(self, current_time):
        elapsed = current_time - self.last_update

        self.area += self.content * elapsed
        self.last_update = current_time

    def enter(self, current_time):
        self.update_area(current_time)

        self.total_entries += 1

        # Comprovar el contingut abans d'afegir la transacció
        if self.content == 0:
            self.zero_entries += 1

        self.content += 1
        self.max_content = max(self.max_content, self.content)

    def depart(self, current_time, entry_time, was_nonzero=False):
        self.update_area(current_time)

        self.content -= 1

        waiting_time = current_time - entry_time
        self.total_waiting_time += waiting_time

        if was_nonzero:
            self.nonzero_waiting_time += waiting_time

        return waiting_time

    def get_statistics(self, simulation_time):
        self.update_area(simulation_time)

        average_content = (
            self.area / simulation_time
            if simulation_time > 0 else 0
        )

        average_wait = (
            self.total_waiting_time / self.total_entries
            if self.total_entries > 0 else 0
        )

        nonzero_entries = self.total_entries - self.zero_entries

        average_nonzero_wait = (
            self.nonzero_waiting_time / nonzero_entries
            if nonzero_entries > 0 else 0
        )

        percent_zeros = (
            self.zero_entries / self.total_entries * 100
            if self.total_entries > 0 else 0
        )

        return {
            "max_content": self.max_content,
            "average_content": average_content,
            "total_entries": self.total_entries,
            "zero_entries": self.zero_entries,
            "percent_zeros": percent_zeros,
            "avg_time": average_wait,
            "avg_nonzero_time": average_nonzero_wait,
            "current_content": self.content
        }
