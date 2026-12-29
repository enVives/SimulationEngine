import sys
from block import Block
from blocks import *
from resource import Resource
from core import Core

from random_generator import RandomStreams
from random_tests import chi_square_uniform
from scipy.stats import chi2

from copy import deepcopy

EXAMPLE = "barberShop"
blocks = []
control = []

resources = {}
labels = {}
generate_positions = []

REPLICATION = 0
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

        model = (
        blocks,
        control,
        labels,
        generate_positions,
        resources
        )

        model_copy = deepcopy(model)

        blocks_copy, control_copy, labels_copy, generate_positions_copy, resources_copy = model_copy

        random_streams = RandomStreams(seed=12345)
        core = Core(blocks,control,labels,generate_positions,resources,random_streams)
        results = core.run() # conte els resultats de la simulació per a cada rèplica

        
        # ----------------------------------
        # PROVA CHI-SQUARE DEL GENERADOR
        # ----------------------------------

        print("\n========== RANDOM GENERATOR TEST ==========")

        for stream_id in [0, 1]:

            # Reinicialitzam els streams
            core.random_streams.reset()

            # Generam una mostra de 10.000 nombres
            numbers = []

            for i in range(10000):
                number = core.random_streams.random(stream=stream_id)
                numbers.append(number)

            # Aplicam la prova Chi-square
            result = chi_square_uniform(numbers, bins=10)

            # Calculam el p-value
            p_value = chi2.sf(
                result["chi_square"],
                result["degrees_of_freedom"]
            )

            print(f"\nSTREAM {stream_id}")
            print("Observed frequencies:", result["observed"])
            print("Expected frequency:", result["expected"])
            print("Chi-square:", result["chi_square"])
            print("Degrees of freedom:", result["degrees_of_freedom"])
            print("P-value:", p_value)

            if p_value < 0.05:
                print("Result: REJECT H0")
            else:
                print("Result: DO NOT REJECT H0")

        print("\n===========================================")

        # RÈPLIQUES PER A LA EXPERIMENTACIÓ DE LA SIMULACIÓ

        for replication in range(REPLICATION):

            seed = 12345 + replication

            model_copy = deepcopy(model)

            blocks_copy, control_copy, labels_copy, generate_positions_copy, resources_copy = model_copy

            random_streams = RandomStreams(seed=seed)

            core = Core(
                blocks_copy,
                control_copy,
                labels_copy,
                generate_positions_copy,
                resources_copy,
                random_streams
            )

            core.run()