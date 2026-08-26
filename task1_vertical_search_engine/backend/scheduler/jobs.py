from apscheduler.schedulers.background import BackgroundScheduler
import os
from crawler.spider import PurePortalCrawler
from datetime import datetime

def run_crawler_job():
    print(f"[{datetime.now()}] Triggering scheduled crawler run...")
    crawler = PurePortalCrawler()
    crawler.start_crawl()

def init_scheduler():
    scheduler = BackgroundScheduler()
    
    # Requirements specify exactly 3 months schedule
    # MONGODB_URI/CRAWL_INTERVAL_MONTHS can be obtained from env
    interval_months = int(os.getenv("CRAWL_INTERVAL_MONTHS", "3"))
    
    # APScheduler supports 'interval' triggers with weeks or days, 
    # but for exact months, we can use a cron trigger running every Nth month,
    # or just use an interval of days = interval_months * 30 as a safe approximation,
    # but CRON is more precise for 'every 3 months'
    
    # E.g. "0 0 1 */3 *" means at 00:00 on day 1 every 3rd month
    cron_month_expression = f"*/{interval_months}"
    
    scheduler.add_job(
        func=run_crawler_job,
        trigger="cron",
        month=cron_month_expression,
        day=1,
        hour=0,
        minute=0,
        id="monthly_crawler_job",
        replace_existing=True
    )
    
    scheduler.start()
    print(f"Scheduler started. Crawler will run every {interval_months} months.")
