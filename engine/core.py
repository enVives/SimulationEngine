from collections import deque
import heapq
from transaction import Transaction
import random
from resource import Resource
from chain import EventChains
from queue import Queue
from blocks import *
from random_generator import RandomStreams

class Core:

    def __init__(self,blocks,control,labels,generate,resources,random_streams=None):
        self.blocks = blocks
        self.control = control
        self.labels = labels #positions of the labels
        self.resources = resources

        self.random_streams = (
            random_streams
            if random_streams is not None
            else RandomStreams(seed=12345)
        )
        
        self.generate_positions = generate #position of the generators

        self.time = 0
        self.cec = []
        self.cec_step = 0
        self.fec = []

        self.termination_counter = 0
        self.clock = 0
        self.step = 0

        self.queues = {}

        self.event_chains = EventChains()

        for i in self.generate_positions:
            print(self.blocks[i].__repr__())

        self.transaction_id = 1

    def clear(self):
        # Buidar les cadenes d'esdeveniments
        self.cec = []
        self.fec = []

        # Reinicialitzar el rellotge i els comptadors
        self.time = 0.0
        self.clock = 0
        self.step = 0
        self.cec_step = 0

        self.termination_counter = 0
        self.transaction_id = 1

        self.random_streams.reset()

        # Reinicialitzar els recursos
        for resource in self.resources.values():
            resource.busy = False
            resource.waiting_queue.clear()
            resource.entries = 0
            resource.total_busy_time = 0.0
            resource.busy_since = None

        # Reinicialitzar les cues
        for queue in self.queues.values():
            queue.content = 0
            queue.max_content = 0
            queue.total_entries = 0
            queue.zero_entries = 0
            queue.total_waiting_time = 0.0
            queue.nonzero_waiting_time = 0.0
            queue.area = 0.0
            queue.last_update = 0.0

        # Reinicialitzar els comptadors dels GENERATE
        for position in self.generate_positions:
            self.blocks[position].resetCount()

        self.event_chains.clear()


    def fec_push(self,transaction,event_type,execution_time):
            self.step += 1
            heapq.heappush(self.fec,(execution_time,self.step,event_type,transaction))
            # self.event_chains.addEvent("STEP: "+str(self.step)+", TIME: "+str(self.time)+", CEC: "+str(list(self.cec))+", "
            #     "FEC: "+str(self.get_fec())+", COMMENTS: "+event_type+" of transaction "+str(transaction.getId()))
    
    def cec_push(self, transaction):

        self.cec_step += 1

        heapq.heappush(
            self.cec,
            (
                transaction.priority,
                self.cec_step,
                transaction
            )
        )


    def cec_pop(self):
        priority, step, transaction = heapq.heappop(self.cec)

        return transaction
    
    def schedule_generation(self, generator_position):
        generator = self.blocks[generator_position]

        if generator.getD() is not None:
            if generator.getCount() >= generator.getD():
                return

        if generator.getCount() == 0:
            execution_time = generator.getC()

            # Si C no està definit, utilitzem A
            if execution_time is None:
                execution_time = generator.getA()

            # Si tampoc hi ha A, utilitzem 0
            if execution_time is None:
                execution_time = 0

        else:
            a = generator.getA() if generator.getA() is not None else 0
            b = generator.getB() if generator.getB() is not None else 0

            delay = self.random_streams.uniform(a - b, a + b)
            execution_time = self.time + delay

        transaction = Transaction(
            self.transaction_id,
            generator_position,
            generator_position + 1,
            execution_time,
            generator.getE(),
            generator_position
        )

        generator.addCount()
        self.transaction_id += 1
        self.fec_push(transaction, "GENERATE", execution_time)

    def run_transaction(self, transaction):

        while True:

            # Comprovem que la transacció no hagi arribat al final del model
            position = transaction.getCurrentBlock()

            if position >= len(self.blocks):
                raise IndexError(
                    f" Transaction {transaction.getId()} has reached "
                    f"the end of the model without TERMINATE"
                )

            block = self.blocks[position]
            operation = block.getOperation()

            # ADVANCE
            if operation == "ADVANCE":
                
                delay = self.random_streams.uniform(block.getA()-block.getB(), block.getA()+block.getB(), stream=1)

                reactivation = self.time + delay

                transaction.increaseBlock()
                transaction.setTime(reactivation)

                self.fec_push(
                    transaction,
                    "ADVANCE",
                    reactivation
                )

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"executes ADVANCE. Reactivation at {reactivation}"
                )

                break

            # SEIZE
            elif operation == "SEIZE":

                resource = block.getResource()

                if resource.isBusy():

                    resource.addTransaction(transaction)

                    self.event_chains.addEvent(
                        f" Transaction {transaction.getId()} "
                        f"waits for {resource.getName()}"
                    )

                    break

                resource.seize(self.time)

                transaction.increaseBlock()

            # RELEASE
            elif operation == "RELEASE":

                resource = block.getResource()

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"executes RELEASE {resource.getName()}"
                )

                waiting = resource.release(self.time)

                if waiting is not None:

                    # La transacció rep directament el recurs
                    waiting.increaseBlock()

                    self.cec_push(waiting)

                    self.event_chains.addEvent(
                        f" Transaction {waiting.getId()} "
                        f"gets {resource.getName()}"
                    )

                transaction.increaseBlock()

            # QUEUE
            elif operation == "QUEUE":

                queue_name = block.getName()

                if queue_name not in self.queues:
                    self.queues[queue_name] = Queue(queue_name)

                queue = self.queues[queue_name]

                was_nonzero = queue.content > 0

                queue.enter(self.time)

                transaction.queue_entry_times[queue_name] = (
                    self.time,
                    was_nonzero
                )

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"enters queue {queue_name} at time {self.time}"
                )

                transaction.increaseBlock()

            # DEPART
            elif operation == "DEPART":

                queue_name = block.getName()

                if queue_name not in transaction.queue_entry_times:
                    raise ValueError(
                        f" Transaction {transaction.getId()} "
                        f"tries to leave queue {queue_name} "
                        f"without having entered it"
                    )

                queue = self.queues[queue_name]

                entry_time, was_nonzero = transaction.queue_entry_times[queue_name]

                waiting = queue.depart(
                    self.time,
                    entry_time,
                    was_nonzero
                )

                transaction.waiting_time += waiting

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"leaves queue {queue_name} at time {self.time}. "
                    f"Waiting time: {waiting}"
                )

                del transaction.queue_entry_times[queue_name]

                transaction.increaseBlock()

            # TERMINATE
            elif operation == "TERMINATE":

                value = block.getN()

                if value is not None:
                    self.termination_counter -= value

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} terminates"
                )

                break
            elif operation == "TRANSFER": #no usa probabilitat ara mateix

                destination = block.getDestination()

                if destination == "NEXT":
                    transaction.increaseBlock()

                else:
                    if destination not in self.labels:
                        raise ValueError(
                            f"Unknown TRANSFER destination: {destination}"
                        )

                    new_position = self.labels[destination]

                    transaction.setCurrentBlock(new_position)
                    transaction.setNextBlock(new_position + 1)

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"executes TRANSFER to {destination}"
                )
            # ALTRES BLOCS
            else:

                self.event_chains.addEvent(
                    f" Transaction {transaction.getId()} "
                    f"executes {operation}"
                )

                transaction.increaseBlock()
        

    def initialize_generators(self):
        for position in self.generate_positions:
            self.schedule_generation(position)


    def print_statistics(self):
        results = {
            "facilities": {},
            "queues": {}
        }

        print("\nFACILITIES")
        for resource in self.resources.values():
            stats = resource.get_statistics(self.time)

            results["facilities"][resource.name] = stats

            print(f"\n{resource.name}:")
            print(f"  Avg. utilization: {stats['utilization']:.2f}%")
            print(f"  Entries: {stats['entries']}")
            print(f"  Avg. time/Trans.: {stats['avg_time']:.3f}")
            print(f"  Available: {'yes' if stats['available'] else 'no'}")

        print("\nQUEUES")
        for queue in self.queues.values():
            stats = queue.get_statistics(self.time)

            results["queues"][queue.name] = stats

            print(f"\n{queue.name}:")
            print(f"  Maximum content: {stats['max_content']}")
            print(f"  Average content: {stats['average_content']:.3f}")
            print(f"  Total entries: {stats['total_entries']}")
            print(f"  Zero entries: {stats['zero_entries']}")
            print(f"  Percent zeros: {stats['percent_zeros']:.2f}%")
            print(f"  Avg. time/Trans.: {stats['avg_time']:.3f}")
            print(f"  $ Avg. time/Trans.: {stats['avg_nonzero_time']:.3f}")
            print(f"  Current content: {stats['current_content']}")

        return results


    def execute(self):

        self.event_chains.addEvent("**********************************************")

        while (self.cec or self.fec) and self.termination_counter > 0:

            # Si la CEC està buida, avancem el rellotge
            # fins al següent esdeveniment de la FEC.
            if not self.cec:
                self.time = self.fec[0][0]

            # Incorporem a la CEC tots els esdeveniments
            # que tenen un temps igual o anterior al temps actual.
            while self.fec and self.fec[0][0] <= self.time:

                event_time, step, event_type, transaction = heapq.heappop(
                    self.fec
                )

                self.cec_push(transaction)

                self.event_chains.addEvent(
                    f"Transaction {transaction.getId()} "
                    f"moved from FEC to CEC at time {self.time}"
                )

                # Si és una generació, programem la següent.
                if event_type == "GENERATE":

                    self.schedule_generation(
                        transaction.getGenerator()
                    )

            # Executem la transacció amb més prioritat.
            if self.cec:

                transaction = self.cec_pop()

                self.event_chains.addEvent(
                    f"Executing transaction {transaction.getId()} "
                    f"with priority {transaction.priority}"
                )

                self.run_transaction(transaction)

        self.event_chains.addEvent("**********************************************")

        self.event_chains.outputEvents()
        return self.print_statistics()
        
    
    def run(self):
        all_results = []
        for i in self.control:
            if isinstance(i,StartBlock):
                self.termination_counter = i.getRuns()
                self.initialize_generators()
                results = self.execute()
                all_results.append(results)
            elif i.getLabel() is not None: #si te una etiqueta, esteim a un cas de redefinició
                block_position = self.labels[i.getLabel()]
                self.blocks[block_position] = i # redefinició de block
            elif i.getOperation() == "CLEAR":
                self.clear()
            elif i.getOperation() == "END":
                return all_results
        return all_results

