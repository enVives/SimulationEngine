import sys
from block import Block
from blocks import *
from resource import Resource
from core import Core


EXAMPLE = "widgetAssembly"
blocks = []
control = []

resources = {}
labels = {}
generate_positions = []
# OPERATIONS
# GENERATE : generate new transactions
# QUEUE: introduce a transaction
# DEPART
# SEIZE
# RELEASE
# ADVANCE
# TERMINATE

#f"validation/{EXAMPLE}.gpss"

if __name__ == '__main__':

    with open(f"validation/{EXAMPLE}.gpss", "r", encoding="utf-8") as file:

        control_blocks = False

        for i, line in enumerate(file, start=1):

            line = line.split(";")[0].strip()
            if not line:
                continue

            label = None

            if ":" in line:
                label, line = line.split(":", maxsplit=1)
                label = label.strip()
                if not control_blocks : labels[label] = len(blocks) # guardam la posició de cada label que correspon dins l'array
                line = line.strip()

            parts = line.split(maxsplit=1)

            block = parts[0]
            params = parts[1] if len(parts) > 1 else ""

            # print(f"{label} : {block} {params}")

            if block == "START" : 
                control_blocks = True
                new_block = StartBlock(n=int(params.strip()))
            elif block == "GENERATE":
                params = params.split(",")
                if not control_blocks: generate_positions.append(len(blocks))
                p = [None] * 5

                for i, value in enumerate(params):
                    if value.strip():
                        p[i] = float(value.strip())

                c = p[2] if p[2] is not None else (
                    p[0] / 2 if p[0] is not None else 0
                )
                            
                new_block = GenerateBlock(
                    a=p[0] if p[0] is not None else 0,
                    b=p[1] if p[1] is not None else 0,
                    c=c,
                    d=p[3],
                    e=p[4] if p[4] is not None else 0,
                    label=label
                )
            elif block == "ADVANCE":
                params = params.split(",")

                p = [None] * 2

                for i, value in enumerate(params):
                    if value.strip():
                        p[i] = float(value.strip())

                new_block = AdvanceBlock(
                    a=p[0] if p[0] is not None else 0,
                    b=p[1] if p[1] is not None else 0,
                    label=label
                )
            elif block == "TERMINATE":
                if params == "" : new_block = TerminateBlock(label=label)
                else : new_block = TerminateBlock(int(params.strip()),label=label)
            elif block == "SEIZE":
                resource_name = params.strip()

                if resource_name not in resources:
                    resources[resource_name] = Resource(resource_name)

                new_block = SeizeBlock(resources[resource_name],label=label)

            elif block == "RELEASE":
                resource_name = params.strip()
                
                if resource_name not in resources:
                    resources[resource_name] = Resource(resource_name)

                new_block = ReleaseBlock(resources[resource_name],label=label)

            elif block == "TRANSFER":

                params = params.split(",")
                p = [None] * 3

                for i, value in enumerate(params):
                    if value.strip():
                        p[i] = value.strip()

                new_block = TransferBlock(
                    a=float(p[0]) if p[0] is not None else 0.0,
                    b=p[1],
                    c=p[2],
                    label=label
                )
            else:
                new_block = Block(operation=block, name=params.strip(),label=label)

            if control_blocks :
                control.append(new_block)
            else:
                blocks.append(new_block)

        # for i, block in enumerate(blocks):
        #     print(f"[{i}] {block!r}")
        # print("BLOCS DE CONTROL")
        # for j, block in enumerate(control):
        #     print(f"[{j}] {block!r}")
        # print("LABEL POSITIONS")
        # print(str(labels))
        # print("GENERATE POSITIONS")
        # print(str(generate_positions))

        core = Core(blocks,control,labels,generate_positions,resources)
        core.run()
            # operation,value = line.strip().split(" ")
            # print(f" {operation} {value}")


                # if operation in {"GENERATE","ADVANCE","TERMINATE"}:
                #     l = list(map(int,value.split(",")))
                #     blocks.append(Block(i,operation,l))
                # elif operation == "SEIZE":
                #     blocks.append(Block(i,operation, value))
                #     resources.append(value)
                # else:
                #     blocks.append(Block(i,operation,value))

            # try:
            #     start = int(input("START "))
            # except ValueError:
            #     print("Please enter a valid START number.")


            # engine = Engine(blocks,resources,start)
            # engine.run()
