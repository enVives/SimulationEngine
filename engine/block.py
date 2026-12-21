class Block:

    def __init__(self, block_id, operation, params):
        self.id = block_id
        self.operation = operation
        self.params = params

    def __repr__(self):
        return (
            f"Block({self.id}, "
            f"{self.operation}, {self.params})"
        )

    def get_params(self):
        return self.params

    def get_operation(self):
        return self.operation