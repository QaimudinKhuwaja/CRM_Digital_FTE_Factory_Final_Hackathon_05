# Monitoring & Alerting Setup Guide

## Overview

This guide covers the complete monitoring setup for Customer Success FTE using Prometheus and Grafana.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│              MONITORING STACK                        │
│                                                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐      │
│  │ FastAPI  │    │  Kafka   │    │PostgreSQL│      │
│  │Exporter  │    │ Exporter │    │ Exporter │      │
│  └────┬─────┘    └────┬─────┘    └────┬─────┘      │
│       │               │               │              │
│       └───────────────┼───────────────┘              │
│                       │                              │
│                       ▼                              │
│               ┌──────────────┐                      │
│               │  Prometheus  │                      │
│               │  (Metrics)   │                      │
│               └──────┬───────┘                      │
│                      │                               │
│                      ▼                               │
│               ┌──────────────┐                      │
│               │   Grafana    │                      │
│               │(Dashboards)  │                      │
│               └──────────────┘                      │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## Quick Start

### 1. Start Monitoring Stack

```bash
cd production

# Start monitoring services
docker-compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

### 2. Access Dashboards

- **Grafana**: http://localhost:3001
  - Username: `admin`
  - Password: `admin` (change on first login)

- **Prometheus**: http://localhost:9090
  - Query: `rate(http_requests_total[5m])`

- **AlertManager**: http://localhost:9093
  - View active alerts

---

## Metrics Tracked

### API Metrics

| Metric | Description | Query |
|--------|-------------|-------|
| `http_requests_total` | Total HTTP requests | `rate(http_requests_total[5m])` |
| `http_request_duration_seconds` | Request latency | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))` |
| `http_requests_errors_total` | Error count | `rate(http_requests_total{status=~"5.."}[5m])` |

### Agent Metrics

| Metric | Description | Query |
|--------|-------------|-------|
| `agent_responses_total` | Total agent responses | `rate(agent_responses_total[5m])` |
| `agent_errors_total` | Agent errors | `rate(agent_errors_total[5m])` |
| `agent_escalations_total` | Escalations | `rate(agent_escalations_total[1h])` |

### Channel Metrics

| Metric | Description | Query |
|--------|-------------|-------|
| `tickets_by_channel_total` | Tickets per channel | `tickets_by_channel_total{channel="web_form"}` |
| `channel_response_time_seconds` | Response time by channel | `channel_response_time_seconds{channel="email"}` |

### Database Metrics

| Metric | Description | Query |
|--------|-------------|-------|
| `pg_up` | Database up/down | `pg_up` |
| `pg_stat_activity_count` | Active connections | `pg_stat_activity_count` |
| `pg_database_size_bytes` | Database size | `pg_database_size_bytes` |

### Kafka Metrics

| Metric | Description | Query |
|--------|-------------|-------|
| `kafka_consumer_group_lag` | Consumer lag | `kafka_consumer_group_lag` |
| `kafka_topic_messages_total` | Messages per topic | `kafka_topic_messages_total` |

---

## Alert Rules

### Critical Alerts

1. **API High Error Rate**
   - Trigger: > 0.1 5xx errors/sec for 2 min
   - Action: Page on-call engineer

2. **Database Down**
   - Trigger: pg_up == 0 for 1 min
   - Action: Immediate page + auto-restart

3. **Agent High Error Rate**
   - Trigger: > 0.05 errors/sec for 3 min
   - Action: Page AI team

### Warning Alerts

1. **Slow API Responses**
   - Trigger: P95 > 3s for 5 min
   - Action: Notify engineering

2. **High Kafka Consumer Lag**
   - Trigger: > 1000 messages lag for 5 min
   - Action: Scale workers

3. **High Escalation Rate**
   - Trigger: > 25% escalation rate for 15 min
   - Action: Notify support team

4. **Disk/Memory Low**
   - Trigger: < 15% available for 5 min
   - Action: Scale infrastructure

---

## Grafana Dashboards

### Dashboard 1: API Overview

**Panels:**
- Requests/sec (time series)
- Error rate (time series)
- Response time P50/P95/P99 (time series)
- Status code distribution (pie chart)
- Top endpoints by latency (table)

### Dashboard 2: Agent Performance

**Panels:**
- Responses/sec (time series)
- Escalation rate (time series)
- Average response time (gauge)
- Sentiment score (time series)
- Top escalation reasons (bar chart)

### Dashboard 3: Channel Metrics

**Panels:**
- Tickets by channel (bar chart)
- Response time by channel (time series)
- Channel error rates (time series)
- Active conversations (gauge)
- Resolution rate by channel (pie chart)

### Dashboard 4: Infrastructure

**Panels:**
- CPU usage (time series)
- Memory usage (time series)
- Disk usage (gauge)
- Database connections (time series)
- Kafka consumer lag (time series)

---

## Configuration Files

### Prometheus Config
- Location: `monitoring/prometheus/prometheus.yml`
- Scrape interval: 15s
- Targets: API, Kafka, PostgreSQL, Node

### Alert Rules
- Location: `monitoring/prometheus/alert_rules.yml`
- 8 alert rules defined
- Severity levels: critical, warning

### Grafana Dashboards
- Location: `monitoring/grafana/dashboards/`
- 4 dashboards pre-configured
- Auto-provisioned on startup

---

## Verification

### Test Monitoring

```bash
# Check Prometheus is scraping targets
curl http://localhost:9090/api/v1/targets

# Check Grafana is running
curl http://localhost:3001/api/health

# Check active alerts
curl http://localhost:9093/api/v2/alerts
```

### Test Alerts

```bash
# Trigger test alert
# Generate errors
for i in {1..100}; do
  curl -X POST http://localhost:8000/invalid-endpoint
done

# Check if alert fired
curl http://localhost:9093/api/v2/alerts | grep APIHighErrorRate
```

---

## Adding New Alerts

1. Edit `monitoring/prometheus/alert_rules.yml`
2. Add new rule following format:
   ```yaml
   - alert: AlertName
     expr: prometheus_query > threshold
     for: duration
     labels:
       severity: critical
     annotations:
       summary: "Alert description"
   ```
3. Reload Prometheus: `curl -X POST http://localhost:9090/-/reload`

---

## Production Deployment

### Docker Compose

Add to `docker-compose.yml`:

```yaml
services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus:/etc/prometheus
      - prometheus_data:/prometheus
  
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - ./monitoring/grafana/dashboards:/var/lib/grafana/dashboards
      - grafana_data:/var/lib/grafana
  
  alertmanager:
    image: prom/alertmanager:latest
    ports:
      - "9093:9093"
    volumes:
      - ./monitoring/alertmanager:/etc/alertmanager
```

### Kubernetes

Deploy using Helm:

```bash
# Add Helm repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

# Install Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace
```

---

## Troubleshooting

### Prometheus Not Scraping

```bash
# Check targets
curl http://localhost:9090/api/v1/targets

# Check config
curl http://localhost:9090/api/v1/status/config
```

### Grafana Not Showing Data

1. Check data source: Configuration → Data Sources → Prometheus
2. Verify URL: `http://prometheus:9090`
3. Test connection

### Alerts Not Firing

1. Check rules: `http://localhost:9090/api/v1/rules`
2. Check AlertManager: `http://localhost:9093`
3. Verify alert expression in Prometheus UI

---

## Summary

✅ **Prometheus**: Metrics collection and storage  
✅ **Grafana**: Visualization dashboards  
✅ **Alert Rules**: 8 alerts for critical issues  
✅ **Auto-Scaling**: HPA configured for API and workers  
✅ **Documentation**: Complete setup and troubleshooting guide  

**Monitoring Status**: Production-ready ✅
