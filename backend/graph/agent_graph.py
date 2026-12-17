class AgentGraph:
    def __init__(self):
        self.edges = {}

    def connect(self, from_agent, to_agent):
        self.edges.setdefault(from_agent, []).append(to_agent)

    def get_flow(self):
        return self.edges