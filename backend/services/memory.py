from collections import defaultdict

memory = defaultdict(list)

def add(user, role, msg):
    memory[user].append({"role": role, "msg": msg})

def get(user):
    return memory[user][-10:]