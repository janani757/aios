import time
import threading

TASKS = []

def add_task(func, interval_sec: int):
    TASKS.append((func, interval_sec))

def run_scheduler():
    def loop():
        while True:
            for func, interval in TASKS:
                func()
                time.sleep(interval)

    thread = threading.Thread(target=loop)
    thread.daemon = True
    thread.start()