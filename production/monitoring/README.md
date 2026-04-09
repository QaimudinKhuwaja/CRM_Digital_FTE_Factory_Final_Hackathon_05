# Monitoring Setup Guide

## Quick Start

### 1. Start Monitoring Stack
```bash
cd production
docker-compose -f docker-compose.monitoring.yml up -d
```

### 2. Access Dashboards

- **Grafana**: http://localhost:3001
  - Username: `admin`
  - Password: `admin`

- **Prometheus**: http://localhost:9090
  - Query: `rate(http_requests_total[5m])`

### 3. Verify Prometheus is Scraping

```bash
# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Should show fte-api target as "up"
```

### 4. Check Metrics Endpoint

```bash
# Test FastAPI metrics endpoint
curl http://localhost:8000/metrics

# Should return Prometheus format metrics
```

## Architecture

```
┌─────────────────┐
│   FastAPI :8000 │ ← /metrics endpoint
└────────┬────────┘
         │
         │ scrape every 10s
         ▼
┌─────────────────┐
│  Prometheus :9090│ ← Collects & stores metrics
└────────┬────────┘
         │
         │ query
         ▼
┌─────────────────┐
│   Grafana :3001 │ ← Visualizes metrics
└─────────────────┘
```

## Metrics Tracked

| Metric | Type | Description |
|--------|------|-------------|
| `http_requests_total` | Counter | Total HTTP requests by method, endpoint, status |
| `http_request_duration_seconds` | Histogram | Request latency by method, endpoint |
| `agent_responses_total` | Counter | Agent responses by channel |
| `agent_errors_total` | Counter | Agent errors by type |
| `tickets_total` | Counter | Tickets by status and channel |
| `system_uptime_seconds` | Gauge | System uptime |

## Grafana Dashboard

The dashboard includes:
- **HTTP Requests** - Request rate by endpoint and status
- **Response Time** - Average API response time
- **Total Requests** - Counter stat panel
- **Error Rate** - 5xx errors per second
- **Agent Responses** - Responses by channel (email, whatsapp, web)
- **Tickets** - Tickets by status and channel

## Troubleshooting

### Prometheus Can't Scrape API

**Problem:** Target shows as "down"

**Solution:**
1. Ensure API is running on port 8000
2. Check `host.docker.internal` resolves (Windows/Mac)
3. For Linux, add your host IP to prometheus.yml:
   ```yaml
   static_configs:
     - targets: ['YOUR_IP:8000']
   ```

### Grafana Shows No Data

**Problem:** Dashboard panels are empty

**Solution:**
1. Check Prometheus has data: http://localhost:9090/graph
2. Query: `http_requests_total`
3. If no data, API hasn't received requests yet
4. Make some requests to generate metrics

### Grafana Can't Connect to Prometheus

**Problem:** "No data" or connection error

**Solution:**
1. Check datasource: Configuration → Data Sources → Prometheus
2. URL should be: `http://prometheus:9090`
3. Test connection button should succeed

## Adding Alerts

1. Go to Grafana → Alerting → New Alert Rule
2. Select metric (e.g., `rate(http_requests_total{status=~"5.."}[5m])`)
3. Set threshold (e.g., > 0)
4. Configure notification channel (email, Slack, etc.)

## Production Deployment

For production:
1. Use managed Prometheus (AWS, GCP, Azure)
2. Use managed Grafana or Grafana Cloud
3. Add authentication to metrics endpoint
4. Configure alert routing
5. Set retention policies
