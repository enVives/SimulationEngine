import sys
from block import Block
from engine import Engine

EXAMPLE = "example2"
blocks = []
resources = []
# OPERATIONS
# GENERATE : generate new transactions
# QUEUE: introduce a transaction
# DEPART
# SEIZE
# RELEASE
# ADVANCE
# TERMINATE


if __name__ == '__main__':

    with open(f"examples/{EXAMPLE}.gpss", "r", encoding="utf-8") as file:
            i = 0
            for line in file:
                i+= 1

                operation,value = line.strip().split(" ")

                if operation in {"GENERATE","ADVANCE","TERMINATE"}:
                    l = list(map(int,value.split(",")))
                    blocks.append(Block(i,operation,l))
                elif operation == "SEIZE":
                    blocks.append(Block(i,operation, value))
                    resources.append(value)
                else:
                    blocks.append(Block(i,operation,value))

            try:
                start = int(input("START "))
            except ValueError:
                print("Please enter a valid START number.")
            engine = Engine(blocks,resources,start)
            engine.run()
