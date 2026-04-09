"""
Report Scheduler Worker
Runs the daily report generation job automatically every 24 hours.
"""

import os
import asyncio
import time
import logging
from scripts.generate_report import generate_daily_report
from channels.email_sender import get_gmail_sender

logger = logging.getLogger(__name__)

async def run_report_job():
    """Execute the report generation and distribution."""
    logger.info("🕒 Running Daily Report Job...")
    
    # 1. Generate Report
    report_html = await generate_daily_report()
    
    if report_html:
        # 2. Save locally
        try:
            with open("daily_report.html", "w") as f:
                f.write(report_html)
            logger.info("💾 Report saved to daily_report.html")
        except Exception as e:
            logger.error(f"❌ Failed to save report file: {e}")
        
        # 3. Try to email (Optional - if email setup is available)
        admin_email = os.getenv("ADMIN_EMAIL")
        if admin_email:
            try:
                from channels.email_sender import get_gmail_sender
                sender = get_gmail_sender()
                sender.send_email(
                    to_email=admin_email,
                    subject="🤖 Daily FTE Performance Report",
                    body=report_html
                )
                logger.info(f"📧 Report emailed to {admin_email}")
            except Exception as e:
                logger.warning(f"⚠️ Could not email report (check Gmail creds): {e}")
    else:
        logger.error("❌ Report generation failed.")

async def main():
    logger.info("⏰ Report Scheduler Started.")
    
    # Run immediately on start
    await run_report_job()
    
    # Run every 24 hours (86400 seconds)
    while True:
        logger.info("⏳ Sleeping for 24 hours...")
        await asyncio.sleep(86400)
        await run_report_job()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
