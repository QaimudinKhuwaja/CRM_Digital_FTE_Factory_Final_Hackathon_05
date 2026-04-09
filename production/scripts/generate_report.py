"""
Daily Report Generator
Generates a summary of FTE performance metrics (Sentiment, Volume, Resolution).
"""

import os
import asyncpg
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

async def generate_daily_report():
    """Connects to DB, gathers metrics, and returns an HTML report."""
    
    # 1. Database Connection
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        user = os.getenv("POSTGRES_USER", "fte_user")
        password = os.environ.get("POSTGRES_PASSWORD")
        if not password:
            raise ValueError("POSTGRES_PASSWORD environment variable must be set")
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = os.getenv("POSTGRES_PORT", "5432")
        database = os.getenv("POSTGRES_DB", "fte_db")
        db_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"

    try:
        conn = await asyncpg.connect(db_url)
    except Exception as e:
        logger.error(f"❌ DB Connection Error: {e}")
        return None

    try:
        # 2. Run Metrics Queries
        
        # Total Tickets
        total_tickets = await conn.fetchval("SELECT count(*) FROM tickets")
        
        # Resolved vs Escalated
        resolved = await conn.fetchval("SELECT count(*) FROM tickets WHERE status = 'resolved'")
        escalated = await conn.fetchval("SELECT count(*) FROM tickets WHERE status = 'escalated'")
        
        # Average Sentiment (Scale -1.0 to 1.0)
        avg_sentiment = await conn.fetchval(
            "SELECT avg(sentiment_score) FROM messages WHERE role = 'customer'"
        )
        avg_sentiment = round(avg_sentiment, 2) if avg_sentiment else "N/A"

        # Channel Distribution
        channels = await conn.fetch(
            "SELECT source_channel, count(*) FROM tickets GROUP BY source_channel"
        )
        
        # Top Categories
        categories = await conn.fetch(
            "SELECT category, count(*) FROM tickets GROUP BY category ORDER BY count DESC LIMIT 3"
        )

        # 3. Format Report
        report_html = f"""
        <html>
        <body style="font-family: sans-serif; padding: 20px;">
            <h1 style="color: #2563eb;">📊 Daily Customer Success Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
            
            <div style="background: #f3f4f6; padding: 15px; border-radius: 8px;">
                <h2>Key Metrics</h2>
                <ul>
                    <li><strong>Total Tickets:</strong> {total_tickets}</li>
                    <li><strong>Resolution Rate:</strong> {round((resolved/total_tickets)*100, 1)}%</li>
                    <li><strong>Escalation Rate:</strong> {round((escalated/total_tickets)*100, 1)}%</li>
                    <li><strong>Avg Sentiment:</strong> {avg_sentiment}</li>
                </ul>
            </div>

            <h3>Channel Distribution</h3>
            <ul>
                {"".join(f'<li>{r["source_channel"]}: {r["count"]}</li>' for r in channels)}
            </ul>

            <h3>Top Categories</h3>
            <ul>
                {"".join(f'<li>{r["category"]}: {r["count"]}</li>' for r in categories)}
            </ul>
        </body>
        </html>
        """
        
        logger.info("✅ Report generated successfully.")
        return report_html

    except Exception as e:
        logger.error(f"❌ Report Generation Error: {e}")
        return None
    finally:
        await conn.close()

if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    html = asyncio.run(generate_daily_report())
    if html:
        print("Report generated. Saving to daily_report.html...")
        with open("daily_report.html", "w") as f:
            f.write(html)
