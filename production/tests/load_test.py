# Load Testing Setup for Customer Success FTE

## Locust Load Test Configuration

```python
# tests/load_test.py
from locust import HttpUser, task, between, events
import random
import json

class WebFormUser(HttpUser):
    """Simulate users submitting support forms."""
    wait_time = between(2, 10)
    weight = 3  # Web form is most common
    
    @task(3)
    def submit_support_form(self):
        categories = ['technical', 'account', 'billing', 'general', 'bug_report']
        
        self.client.post("/support/submit", json={
            "name": f"Load Test User {random.randint(1, 10000)}",
            "email": f"loadtest{random.randint(1, 10000)}@example.com",
            "subject": f"Load Test Query {random.randint(1, 100)}",
            "category": random.choice(categories),
            "message": "This is a load test message to verify system performance under stress.",
            "priority": random.choice(['low', 'medium', 'high'])
        })
    
    @task(1)
    def check_ticket_status(self):
        # Check status of a random ticket
        ticket_id = f"TKT-{random.randint(1000, 9999)}"
        self.client.get(f"/support/ticket/{ticket_id}", name="/support/ticket/[id]")

class HealthCheckUser(HttpUser):
    """Monitor system health during load test."""
    wait_time = between(5, 15)
    weight = 1
    
    @task(2)
    def check_health(self):
        self.client.get("/health")
    
    @task(1)
    def check_metrics(self):
        self.client.get("/metrics/channels")

class WhatsAppUser(HttpUser):
    """Simulate WhatsApp message traffic."""
    wait_time = between(5, 20)
    weight = 1
    
    @task
    def send_whatsapp_message(self):
        self.client.post(
            "/webhooks/whatsapp",
            data={
                "MessageSid": f"SM{random.randint(100000, 999999)}",
                "From": f"whatsapp:+1{random.randint(2000000000, 9999999999)}",
                "Body": f"WhatsApp load test message {random.randint(1, 1000)}",
                "ProfileName": "Load Tester"
            },
            name="/webhooks/whatsapp"
        )

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    print("🚀 Load test starting...")

@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    print("✅ Load test completed")
    stats = environment.stats
    print(f"\n📊 Results:")
    print(f"  Total requests: {stats.total.num_requests}")
    print(f"  Failures: {stats.total.num_failures}")
    print(f"  Avg response time: {stats.total.avg_response_time:.0f}ms")
    print(f"  Median response time: {stats.total.median_response_time:.0f}ms")
    print(f"  95th percentile: {stats.total.get_response_time_percentile(0.95):.0f}ms")
    print(f"  99th percentile: {stats.total.get_response_time_percentile(0.99):.0f}ms")
```

## Running Load Tests

### 1. Install Locust
```bash
pip install locust
```

### 2. Start Backend
```bash
cd production
py -m uvicorn api.main:app --reload --port 8000
```

### 3. Run Load Test (Web UI)
```bash
cd production
locust -f tests/load_test.py --host=http://localhost:8000
```

Open: http://localhost:8089

### 4. Run Load Test (Headless)
```bash
locust -f tests/load_test.py \
  --host=http://localhost:8000 \
  --users 50 \
  --spawn-rate 5 \
  --run-time 5m \
  --headless \
  --csv=results/load_test
```

## Load Test Scenarios

### Scenario 1: Normal Load (24/7 Operation)
- Users: 10-20 concurrent
- Duration: 24 hours
- Expected: < 3s response time, 0% errors

### Scenario 2: Spike Load (Peak Hours)
- Users: 50-100 concurrent
- Duration: 30 minutes
- Expected: < 5s response time, < 1% errors

### Scenario 3: Stress Test (Breaking Point)
- Users: 200+ concurrent
- Duration: 10 minutes
- Expected: System handles gracefully or scales

## Success Criteria

| Metric | Target | Actual |
|--------|--------|--------|
| P95 Response Time | < 3000ms | TBD |
| P99 Response Time | < 5000ms | TBD |
| Error Rate | < 1% | TBD |
| Throughput | 100 req/min | TBD |
| Concurrent Users | 50 | TBD |
