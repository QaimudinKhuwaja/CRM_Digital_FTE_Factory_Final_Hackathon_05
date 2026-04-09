"""
FastAPI Prometheus Metrics Middleware

Exports metrics in Prometheus format for scraping.
"""

import time
import os
from typing import Callable
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse

# =============================================================================
# Prometheus Metrics
# =============================================================================

# HTTP metrics
HTTP_REQUESTS_TOTAL = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

HTTP_REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

HTTP_REQUESTS_IN_PROGRESS = Gauge(
    'http_requests_in_progress',
    'Number of HTTP requests currently being processed',
    ['method', 'endpoint']
)

# Agent metrics
AGENT_RESPONSES_TOTAL = Counter(
    'agent_responses_total',
    'Total agent responses generated',
    ['channel']
)

AGENT_ERRORS_TOTAL = Counter(
    'agent_errors_total',
    'Total agent errors',
    ['channel', 'error_type']
)

AGENT_ESCALATIONS_TOTAL = Counter(
    'agent_escalations_total',
    'Total escalations',
    ['channel', 'reason']
)

AGENT_RESPONSE_TIME = Histogram(
    'agent_response_time_seconds',
    'Agent response time in seconds',
    ['channel']
)

# Ticket metrics
TICKETS_CREATED_TOTAL = Counter(
    'tickets_created_total',
    'Total tickets created',
    ['channel']
)

TICKETS_RESOLVED_TOTAL = Counter(
    'tickets_resolved_total',
    'Total tickets resolved',
    ['channel']
)

TICKETS_ESCALATED_TOTAL = Counter(
    'tickets_escalated_total',
    'Total tickets escalated',
    ['channel']
)

# Database metrics
DB_CONNECTIONS = Gauge(
    'db_connections_active',
    'Active database connections'
)

DB_QUERY_DURATION = Histogram(
    'db_query_duration_seconds',
    'Database query duration in seconds'
)

# Kafka metrics
KAFKA_MESSAGES_PUBLISHED = Counter(
    'kafka_messages_published_total',
    'Total messages published to Kafka',
    ['topic']
)

KAFKA_MESSAGES_CONSUMED = Counter(
    'kafka_messages_consumed_total',
    'Total messages consumed from Kafka',
    ['topic']
)

KAFKA_ERRORS_TOTAL = Counter(
    'kafka_errors_total',
    'Total Kafka errors',
    ['topic']
)

# Channel metrics
CHANNEL_ACTIVE_CONVERSATIONS = Gauge(
    'channel_active_conversations',
    'Active conversations by channel',
    ['channel']
)

CHANNEL_AVG_SENTIMENT = Gauge(
    'channel_avg_sentiment',
    'Average sentiment score by channel',
    ['channel']
)

# System metrics
SYSTEM_UPTIME = Gauge(
    'system_uptime_seconds',
    'System uptime in seconds'
)


class PrometheusMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware that exposes Prometheus metrics.
    Automatically tracks HTTP requests, duration, and errors.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Track each HTTP request."""
        start_time = time.time()
        
        # Track requests in progress
        endpoint = request.url.path
        method = request.method
        HTTP_REQUESTS_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate duration
            duration = time.time() - start_time
            
            # Record metrics
            status = str(response.status_code)
            HTTP_REQUESTS_TOTAL.labels(
                method=method,
                endpoint=endpoint,
                status=status
            ).inc()
            
            HTTP_REQUEST_DURATION.labels(
                method=method,
                endpoint=endpoint
            ).observe(duration)
            
            # Update uptime
            SYSTEM_UPTIME.set(time.time() - START_TIME)
            
            return response
            
        except Exception as e:
            # Record error
            duration = time.time() - start_time
            HTTP_REQUESTS_TOTAL.labels(
                method=method,
                endpoint=endpoint,
                status="500"
            ).inc()
            
            HTTP_REQUEST_DURATION.labels(
                method=method,
                endpoint=endpoint
            ).observe(duration)
            
            raise

# Application start time
START_TIME = time.time()


def get_metrics_endpoint():
    """
    Returns Prometheus metrics in text format.
    This endpoint should be scraped by Prometheus.
    """
    return StarletteResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
