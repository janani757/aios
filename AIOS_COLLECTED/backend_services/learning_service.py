from backend.services.memory_service import save_memory, get_memory


def learn(goal, result):
    save_memory(goal, result)


def recall():
    return get_memory()