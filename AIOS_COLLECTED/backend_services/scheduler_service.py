from apscheduler.schedulers.background import BackgroundScheduler
from backend.services.workflow import run_workflow

scheduler = BackgroundScheduler()


def daily_ai_job():
    result = run_workflow("Generate Tamil Nadu market intelligence report")
    print("📊 DAILY AI REPORT:", result)


def start_scheduler():
    scheduler.add_job(daily_ai_job, "interval", hours=24)
    scheduler.start()