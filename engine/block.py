class Block:
    def __init__(self, label=None, operation = None, name = None):
        self.label = label #label to use as pointer
        self.name = name
        self.operation = operation

    def execute(self, engine, transaction):
        raise NotImplementedError

    def getOperation(self):
        return self.operation

    def __repr__(self):
        return (
            f"{self.__class__.__name__}("
            f"label={self.label!r}, "
            f"operation={self.operation!r}, "
            f"name={self.name!r})"
        )

    def getLabel(self):
        return self.label

    def getName(self):
        return self.name

# class Block:

#     def __init__(self, block_id, operation, params):
#         self.id = block_id
#         self.operation = operation
#         self.params = params

#     def __repr__(self):
#         return (
#             f"Block({self.id}, "
#             f"{self.operation}, {self.params})"
#         )

#     def get_params(self):
#         return self.params

#     def get_operation(self):
#         return self.operation