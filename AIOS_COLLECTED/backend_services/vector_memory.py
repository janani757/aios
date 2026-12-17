from typing import List

class VectorMemory:
    def __init__(self):
        self.store = []

    def add(self, text: str):
        self.store.append(text)

    def search(self, query: str) -> List[str]:
        return [x for x in self.store if query.lower() in x.lower()]

memory = VectorMemory()