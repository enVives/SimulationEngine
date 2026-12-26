from block import Block

class GenerateBlock(Block):
    def __init__(self, a=0, b=0, c=0, d=None, e=0, label=None, operation = "GENERATE", name = None):
        super().__init__(label,operation,name)
        self.a = a # temps mitjà de les arribades
        self.b = b # variança respecte del temps mitjà
        self.c = c # temps en que arriba la primera transacció
        self.d = d # Nombre màxim de transaccions que generarà aquest bloc
        self.e = e # prioritat de les transaccions generades
        self.generated_count = 0

    def getA(self):
        return self.a
    def getB(self):
        return self.b
    def getC(self):
        return self.c
    def getD(self):
        return self.d
    def getE(self):
        return self.e

    def resetCount(self):
        self.generated_count = 0

    def getCount(self):
        return self.generated_count

    def addCount(self):
        self.generated_count += 1

    def __repr__(self):
        return (
            f"GenerateBlock("
            f"A={self.a}, "
            f"B={self.b}, "
            f"C={self.c}, "
            f"D={self.d}, "
            f"E={self.e}, "
            f"count={self.generated_count}"
            f")"
    )
