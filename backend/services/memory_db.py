import psycopg2

# PostgreSQL connection
conn = psycopg2.connect(
    dbname="aios",
    user="postgres",
    password="admin",
    host="localhost",
    port="5432"
)


def save_memory(goal, result):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO memory(goal, result) VALUES (%s, %s)",
        (goal, result)
    )
    conn.commit()


def get_memory():
    cur = conn.cursor()
    cur.execute("SELECT * FROM memory ORDER BY id DESC LIMIT 50")
    return cur.fetchall()