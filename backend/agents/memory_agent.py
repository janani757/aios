class MemoryAgent:

    def __init__(self):
        self.memories = []

    def retrieve(self, query):

        query_words = set(query.lower().split())

        matches = []

        for memory in self.memories:

            memory_words = set(
                memory["content"].lower().split()
            )

            if query_words.intersection(memory_words):
                matches.append(memory)

        return matches[-10:]

    def store(self, request, result):

        self.memories.append({
            "content": f"Request: {request} Result: {result}"
        })

    def execute(self, step):

        return {
            "agent": "memory",
            "status": "completed",
            "description": step.get("description")
        }