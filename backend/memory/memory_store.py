class MemoryStore:
    def __init__(self):
        self.data = []

    def save(self, goal, result):
        self.data.append({"goal": goal, "result": result})

    def get_all(self):
        return self.data

memory = MemoryStore()