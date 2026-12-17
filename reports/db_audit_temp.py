import sqlite3, json, os, sys

root = os.getcwd()
files = sys.argv[1:]
report = []

for rel in files:
    path = os.path.join(root, rel)
    item = {"database": rel, "exists": os.path.exists(path), "tables": {}}

    if os.path.exists(path):
        try:
            con = sqlite3.connect(path)
            cur = con.cursor()
            tables = cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()

            for (table,) in tables:
                safe = table.replace('"', '""')
                try:
                    count = cur.execute(
                        f'SELECT COUNT(*) FROM "{safe}"'
                    ).fetchone()[0]
                    item["tables"][table] = count
                except Exception as e:
                    item["tables"][table] = str(e)

            con.close()
        except Exception as e:
            item["error"] = str(e)

    report.append(item)

print(json.dumps(report, indent=2))
