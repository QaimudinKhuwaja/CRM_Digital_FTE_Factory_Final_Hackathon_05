"""
Customer Success FTE - Metrics Collection System

Collects, stores, and exposes metrics for:
- Response times
- Escalation rates
- Customer sentiment
- Channel performance
- Agent accuracy
"""

import os
import logging
import asyncpg
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# =============================================================================
# Metrics Collector
# =============================================================================

class MetricsCollector:
    """
    Collects and stores metrics in PostgreSQL database.
    Used for monitoring and reporting.
    """
    
    def __init__(self, db_pool: asyncpg.Pool = None):
        self.db_pool = db_pool
    
    async def record_metric(self, 
                           metric_name: str, 
                           metric_value: float, 
                           channel: str = None, 
                           dimensions: Dict[str, Any] = None):
        """
        Record a metric in the database.
        
        Args:
            metric_name: Name of the metric (e.g., 'response_time_ms')
            metric_value: Numeric value
            channel: Optional channel (email, whatsapp, web_form)
            dimensions: Optional metadata (JSON)
        """
        if not self.db_pool:
            logger.debug(f"Metrics DB not available, skipping: {metric_name}")
            return
        
        try:
            async with self.db_pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO agent_metrics (metric_name, metric_value, channel, dimensions, recorded_at)
                    VALUES ($1, $2, $3, $4, NOW())
                    """,
                    metric_name,
                    metric_value,
                    channel,
                    dimensions or {}
                )
        except Exception as e:
            logger.error(f"Failed to record metric '{metric_name}': {e}")
    
    async def record_response_time(self, channel: str, response_time_ms: float, ticket_id: str = None):
        """Record agent response time."""
        await self.record_metric(
            metric_name="response_time_ms",
            metric_value=response_time_ms,
            channel=channel,
            dimensions={"ticket_id": ticket_id} if ticket_id else None
        )
    
    async def record_escalation(self, channel: str, reason: str, ticket_id: str = None):
        """Record an escalation event."""
        await self.record_metric(
            metric_name="escalation",
            metric_value=1.0,
            channel=channel,
            dimensions={"reason": reason, "ticket_id": ticket_id} if ticket_id else {"reason": reason}
        )
    
    async def record_sentiment(self, channel: str, sentiment_score: float, ticket_id: str = None):
        """Record customer sentiment score."""
        await self.record_metric(
            metric_name="sentiment_score",
            metric_value=sentiment_score,
            channel=channel,
            dimensions={"ticket_id": ticket_id} if ticket_id else None
        )
    
    async def record_ticket_created(self, channel: str, ticket_id: str = None):
        """Record ticket creation event."""
        await self.record_metric(
            metric_name="ticket_created",
            metric_value=1.0,
            channel=channel,
            dimensions={"ticket_id": ticket_id} if ticket_id else None
        )
    
    async def record_error(self, channel: str, error_type: str, ticket_id: str = None):
        """Record an error event."""
        await self.record_metric(
            metric_name="error",
            metric_value=1.0,
            channel=channel,
            dimensions={"error_type": error_type, "ticket_id": ticket_id} if ticket_id else {"error_type": error_type}
        )
    
    async def get_metrics_summary(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get summary metrics for the last N hours.
        
        Args:
            hours: Number of hours to look back
        
        Returns:
            Dictionary with aggregated metrics
        """
        if not self.db_pool:
            return {"error": "Database not available"}
        
        try:
            async with self.db_pool.acquire() as conn:
                # Get total tickets
                total_tickets = await conn.fetchval(
                    """
                    SELECT COUNT(*) FROM tickets
                    WHERE created_at > NOW() - INTERVAL '%s hours'
                    """ % hours
                )
                
                # Get resolved tickets
                resolved_tickets = await conn.fetchval(
                    """
                    SELECT COUNT(*) FROM tickets
                    WHERE status = 'resolved'
                    AND created_at > NOW() - INTERVAL '%s hours'
                    """ % hours
                )
                
                # Get escalated tickets
                escalated_tickets = await conn.fetchval(
                    """
                    SELECT COUNT(*) FROM tickets
                    WHERE status = 'escalated'
                    AND created_at > NOW() - INTERVAL '%s hours'
                    """ % hours
                )
                
                # Get average response time
                avg_response_time = await conn.fetchval(
                    """
                    SELECT AVG(metric_value) FROM agent_metrics
                    WHERE metric_name = 'response_time_ms'
                    AND recorded_at > NOW() - INTERVAL '%s hours'
                    """ % hours
                )
                
                # Get average sentiment
                avg_sentiment = await conn.fetchval(
                    """
                    SELECT AVG(sentiment_score) FROM conversations
                    WHERE sentiment_score IS NOT NULL
                    AND started_at > NOW() - INTERVAL '%s hours'
                    """ % hours
                )
                
                # Get tickets by channel
                channel_counts = await conn.fetch(
                    """
                    SELECT source_channel, COUNT(*) as count
                    FROM tickets
                    WHERE created_at > NOW() - INTERVAL '%s hours'
                    GROUP BY source_channel
                    """ % hours
                )
                
                # Get escalation rate
                escalation_rate = (escalated_tickets / total_tickets * 100) if total_tickets > 0 else 0
                
                # Get customer satisfaction (resolved / total)
                satisfaction_rate = (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0
                
                return {
                    "total_tickets": total_tickets or 0,
                    "resolved_tickets": resolved_tickets or 0,
                    "escalated_tickets": escalated_tickets or 0,
                    "escalation_rate": round(escalation_rate, 2),
                    "satisfaction_rate": round(satisfaction_rate, 2),
                    "avg_response_time_ms": round(avg_response_time, 2) if avg_response_time else None,
                    "avg_sentiment": round(avg_sentiment, 3) if avg_sentiment else None,
                    "tickets_by_channel": {
                        row["source_channel"]: row["count"]
                        for row in channel_counts
                    },
                    "period_hours": hours
                }
        except Exception as e:
            logger.error(f"Failed to get metrics summary: {e}")
            return {"error": str(e)}
    
    async def get_channel_performance(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get performance metrics broken down by channel.
        
        Args:
            hours: Number of hours to look back
        
        Returns:
            Dictionary with per-channel metrics
        """
        if not self.db_pool:
            return {"error": "Database not available"}
        
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT
                        t.source_channel as channel,
                        COUNT(*) as total_tickets,
                        COUNT(*) FILTER (WHERE t.status = 'resolved') as resolved,
                        COUNT(*) FILTER (WHERE t.status = 'escalated') as escalated,
                        AVG(EXTRACT(EPOCH FROM (t.resolved_at - t.created_at))) as avg_resolution_seconds,
                        AVG(c.sentiment_score) as avg_sentiment
                    FROM tickets t
                    LEFT JOIN conversations c ON c.id = t.conversation_id
                    WHERE t.created_at > NOW() - INTERVAL '%s hours'
                    GROUP BY t.source_channel
                    """ % hours
                )
                
                result = {}
                for row in rows:
                    result[row["channel"]] = {
                        "total_tickets": row["total_tickets"],
                        "resolved": row["resolved"],
                        "escalated": row["escalated"],
                        "resolution_rate": round((row["resolved"] / row["total_tickets"] * 100), 2) if row["total_tickets"] > 0 else 0,
                        "avg_resolution_seconds": round(row["avg_resolution_seconds"], 2) if row["avg_resolution_seconds"] else None,
                        "avg_sentiment": round(row["avg_sentiment"], 3) if row["avg_sentiment"] else None
                    }
                
                return result
        except Exception as e:
            logger.error(f"Failed to get channel performance: {e}")
            return {"error": str(e)}
    
    async def get_recent_activity(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get recent ticket activity.
        
        Args:
            limit: Number of recent activities to return
        
        Returns:
            List of recent activities
        """
        if not self.db_pool:
            return []
        
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT
                        t.id as ticket_id,
                        t.source_channel,
                        t.status,
                        t.category,
                        t.priority,
                        t.created_at,
                        c.sentiment_score,
                        cust.email
                    FROM tickets t
                    LEFT JOIN conversations c ON c.id = t.conversation_id
                    LEFT JOIN customers cust ON cust.id = t.customer_id
                    ORDER BY t.created_at DESC
                    LIMIT $1
                    """,
                    limit
                )
                
                return [
                    {
                        "ticket_id": str(row["ticket_id"]),
                        "channel": row["source_channel"],
                        "status": row["status"],
                        "category": row["category"],
                        "priority": row["priority"],
                        "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                        "sentiment_score": float(row["sentiment_score"]) if row["sentiment_score"] else None,
                        "customer_email": row["email"]
                    }
                    for row in rows
                ]
        except Exception as e:
            logger.error(f"Failed to get recent activity: {e}")
            return []


# =============================================================================
# Singleton Instance
# =============================================================================

_metrics_collector_instance = None

def get_metrics_collector(db_pool=None) -> MetricsCollector:
    """Get or create metrics collector instance."""
    global _metrics_collector_instance
    
    if _metrics_collector_instance is None:
        _metrics_collector_instance = MetricsCollector(db_pool)
    elif db_pool and _metrics_collector_instance.db_pool is None:
        _metrics_collector_instance.db_pool = db_pool
    
    return _metrics_collector_instance


async def record_metric(metric_name: str, metric_value: float, channel: str = None, dimensions: Dict = None):
    """Convenience function to record a metric."""
    collector = get_metrics_collector()
    await collector.record_metric(metric_name, metric_value, channel, dimensions)
