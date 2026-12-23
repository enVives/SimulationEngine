from block import Block

class GenerateBlock(Block):
    def __init__(self, a=0, b=0, c=0, d=None, e=0, label=None, operation = "GENERATE", name = None):
        super().__init__(label,operation,name)
        self.a = a # temps mitjà de les arribades
        self.b = b # variança respecte del temps mitjà
        self.c = c # temps en que arriba la primera transacció
        self.d = d # Nombre màxim de transaccions que generarà aquest bloc
        self.e = e # prioritat de les transaccions generades
