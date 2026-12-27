class EventChains:
    def __init__(self, filename="eventChains.txt"):
        self.filename = filename
        self.events = []

        with open(self.filename, "w", encoding="utf-8") as file:
            file.write("EVENT CHAIN\n")

    def addEvent(self, event):
        self.events.append(event)

        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(str(event) + "\n")

    def outputEvents(self):
        with open(self.filename, "r", encoding="utf-8") as file:
            return file.read()

    def clear(self):
        self.events = []
