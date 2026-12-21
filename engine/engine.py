from collections import deque
import heapq
from transaction import Transaction
import random
from resource import Resource
from chain import EventChains


class Engine:

    def __init__(self,blocks,resources,max_entities):
        self.blocks = blocks
        self.time = 0
        self.cec = deque()
        self.fec = []
        self.resources = {}
        self.max_entities = max_entities

        self.transaction_id = 0
        self.step = 1
        self.drag = 0
        self.termination_counter = max_entities

        self.event_chains = EventChains()

        if(len(blocks[0].params) > 1):
            self.interval,self.drag = blocks[0].params
        else:
            self.interval = blocks[0].params[0]

        for name in resources:
            self.resources[name] = Resource(name)
    
    def get_fec(self):
        rep = "["

        for execution_time, step, event_type, transaction in self.fec:
            rep += (
                f"({event_type}, "
                f"{transaction})"
            )

        rep += "]"
        return rep

    def fec_push(self,transaction,event_type,execution_time):
        self.step += 1
        heapq.heappush(self.fec,(execution_time,self.step,event_type,transaction))
        self.event_chains.addEvent("STEP: "+str(self.step)+", TIME: "+str(self.time)+", CEC: "+str(list(self.cec))+", FEC: "+str(self.get_fec())+", COMMENTS: "+event_type+" of transaction "+str(transaction.getId()))
            

    def schedule_generation(self):

        if self.transaction_id >= self.max_entities:
            return

        minimum = self.interval - self.drag
        maximum = self.interval + self.drag

        if minimum < 1:
            raise ValueError("GENERATE interval must be positive")

        delay = random.randint(minimum, maximum)
        execution_time = self.time + delay

        self.transaction_id += 1

        transaction = Transaction(
            self.transaction_id,
            1,
            2,
            execution_time
        )

        self.fec_push(transaction, "GENERATE", execution_time)

    def execute(self, transaction):

        while True:

            block = self.blocks[transaction.getCurrentBlock()]

            if block.get_operation() == "ADVANCE":
                # Calcular temps de reactivació
                # Afegir transacció a la FEC
                reactivation = self.time + block.get_params()[0]

                transaction.increaseBlock()
                transaction.setTime(reactivation)

                self.fec_push(
                    transaction,
                    "ADVANCE",
                    reactivation
                )

                break

            elif block.get_operation() == "SEIZE":
                # Comprovar disponibilitat del recurs
                # Si està ocupat, bloquejar
                # Si està lliure, continuar
                resource = self.resources[block.get_params()]
                
                if resource.isBusy():
                    resource.addTransaction(transaction)
                    self.event_chains.addEvent(f"Transaction {transaction.getId()} waits for {block.get_params()}")
                    break

                resource.busy = True
                self.event_chains.addEvent(" Transaction: "+str(transaction.getId())+" executes: "+str(block.get_operation())+" "+str(block.get_params()))
                transaction.increaseBlock()

            elif block.get_operation() == "RELEASE":

                resource = self.resources[block.get_params()]

                self.event_chains.addEvent(
                    " Transaction: " + str(transaction.getId()) +
                    " executes: " + str(block.get_operation()) +
                    " " + str(block.get_params())
                )

                waiting = resource.release()

                if waiting is not None:
                    # La transacció ja rep el recurs.
                    waiting.increaseBlock()

                    # Ja pot continuar executant-se.
                    self.cec.append(waiting)

                    self.event_chains.addEvent(
                        f" Transaction {waiting.getId()} "
                        f"gets {block.get_params()}"
                    )

                transaction.increaseBlock()

            elif block.get_operation() == "QUEUE":

                transaction.queue_entry_time = self.time

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"enters queue at time {self.time}"
                )

                transaction.increaseBlock()

            elif block.get_operation() == "DEPART":

                waiting = self.time - transaction.queue_entry_time

                transaction.waiting_time += waiting

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"leaves queue at time {self.time}. Waiting time: {waiting}"
                )

                transaction.queue_entry_time = None

                transaction.increaseBlock()

            elif block.get_operation() == "TERMINATE":
                # Eliminar transacció

                value = block.get_params()[0]
                self.termination_counter -= value

                break

            else:
                # Executar bloc i avançar al següent
                self.event_chains.addEvent(" Transaction: "+str(transaction.getId())+" executes: "+str(block.get_operation())+" "+str(block.get_params()))
                transaction.increaseBlock()


    def run(self):

        self.event_chains.addEvent("**********************************************")
        self.event_chains.addEvent(f"STEP: {self.step}, TIME: {self.time}, CEC: -, FEC: -, COMMENTS: -")

        self.schedule_generation()

        while (self.cec or self.fec) and self.termination_counter > 0:

            if not self.cec:

                time, step, event_type, transaction = heapq.heappop(self.fec)
                self.time = time

                self.step += 1
                self.cec.append(transaction)

                self.event_chains.addEvent(
                        f"STEP: {self.step}, TIME: {self.time}, "
                        f"CEC: {str(list(self.cec))}, FEC: {self.get_fec()}, "
                        f"COMMENTS: transaction {transaction.getId()} moved from FEC to CEC"
                    )

                if event_type == "GENERATE":
                    self.schedule_generation()

            transaction = self.cec.popleft()
            self.execute(transaction)

        self.event_chains.addEvent("**********************************************")



        self.event_chains.outputEvents()
