class EventChains:
    def __init__(self, filename="eventChains.txt"):
        self.filename = filename
        self.events = []

        # Crear o buidar el fitxer en iniciar una simulació
        with open(self.filename, "w", encoding="utf-8") as file:
            file.write("EVENT CHAIN\n")

    def addEvent(self, event):
        self.events.append(event)

        # Escriure l'esdeveniment al fitxer
        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(str(event) + "\n")

    def outputEvents(self):
        with open(self.filename, "r", encoding="utf-8") as file:
            return file.read()