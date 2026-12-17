import sqlite3

DATABASE = "enterprise_aios.db"


def get_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


def initialize():

    conn = get_connection()

    cursor = conn.cursor()

    # Existing Fraud Logs
    cursor.execute("""

    CREATE TABLE IF NOT EXISTS fraud_logs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        district TEXT,

        transactions INTEGER,

        frauds INTEGER,

        risk INTEGER,

        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    # Dashboard Cache
    cursor.execute("""

    CREATE TABLE IF NOT EXISTS dashboard_cache(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        total_transactions INTEGER,

        total_frauds INTEGER,

        risk_score REAL,

        revenue_saved REAL,

        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    # Notifications
    cursor.execute("""

    CREATE TABLE IF NOT EXISTS notifications(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        title TEXT,

        message TEXT,

        severity TEXT,

        status TEXT DEFAULT 'Unread',

        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    # Analytics History
    cursor.execute("""

    CREATE TABLE IF NOT EXISTS analytics(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        district TEXT,

        transactions INTEGER,

        frauds INTEGER,

        risk_score REAL,

        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    conn.commit()

    conn.close()


def execute(query, params=()):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(query, params)

    conn.commit()

    conn.close()


def fetch_all(query, params=()):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(query, params)

    rows = cursor.fetchall()

    conn.close()

    return rows


def fetch_one(query, params=()):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(query, params)

    row = cursor.fetchone()

    conn.close()

    return row