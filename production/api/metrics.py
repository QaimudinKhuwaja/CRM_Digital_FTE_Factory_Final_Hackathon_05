"""
Customer Success FTE - Prometheus Metrics Middleware

Automatically tracks all HTTP requests and exposes /metrics endpoint.
"""

import time
from fastapi import Request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

# =============================================================================
# Prometheus Metrics
# =============================================================================

HTTP_REQUESTS = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

HTTP_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

AGENT_RESPONSES = Counter(
    'agent_responses_total',
    'Total agent responses',
    ['channel']
)

AGENT_ERRORS = Counter(
    'agent_errors_total',
    'Total agent errors',
    ['error_type']
)

TICKETS = Counter(
    'tickets_total',
    'Total tickets',
    ['status', 'channel']
)

SYSTEM_UPTIME = Gauge(
    'system_uptime_seconds',
    'System uptime in seconds'
)

# Track start time
START_TIME = time.time()


# =============================================================================
# Middleware
# =============================================================================

class MetricsMiddleware(BaseHTTPMiddleware):
    """Track all HTTP requests with Prometheus."""
    
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        
        try:
            response = await call_next(request)
            duration = time.time() - start
            
            # Skip metrics endpoint
            if request.url.path != '/metrics':
                HTTP_REQUESTS.labels(
                    method=request.method,
                    endpoint=request.url.path,
                    status=response.status_code
                ).inc()
                
                HTTP_DURATION.labels(
                    method=request.method,
                    endpoint=request.url.path
                ).observe(duration)
                
                # Update uptime
                SYSTEM_UPTIME.set(time.time() - START_TIME)
            
            return response
            
        except Exception as e:
            duration = time.time() - start
            
            HTTP_REQUESTS.labels(
                method=request.method,
                endpoint=request.url.path,
                status='500'
            ).inc()
            
            HTTP_DURATION.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            raise
