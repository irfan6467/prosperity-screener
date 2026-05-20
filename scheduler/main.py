from __future__ import annotations

import asyncio
import signal

from apscheduler.schedulers.blocking import BlockingScheduler

from scheduler.eod_report import run_eod
from scheduler.intraday_loop import run_intraday_scan
from scheduler.premarket import run_premarket


def main():
    scheduler = BlockingScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(run_premarket, "cron", day_of_week="mon-fri", hour=8, minute=30, id="premarket")
    scheduler.add_job(lambda: asyncio.run(run_intraday_scan()), "cron", day_of_week="mon-fri", hour="9-14", minute="*/5", id="intraday_scan")
    scheduler.add_job(run_eod, "cron", day_of_week="mon-fri", hour=15, minute=35, id="eod")

    def shutdown(signum, frame):
        scheduler.shutdown(wait=False)

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    scheduler.start()


if __name__ == "__main__":
    main()
