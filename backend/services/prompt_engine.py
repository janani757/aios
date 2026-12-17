def build_prompt(user_input, history):
    chat = ""

    for h in history:
        chat += f"{h['role']}: {h['msg']}\n"

    return f"""
You are a helpful AI assistant.

Chat history:
{chat}

User: {user_input}

Give a clear answer.
"""