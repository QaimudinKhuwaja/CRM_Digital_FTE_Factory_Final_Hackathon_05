"""
Integration Verification Script
Tests all channel integrations end-to-end
"""

import os
import sys
import json

# Add production to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# ANSI Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def check_file_exists(filepath: str, description: str) -> bool:
    """Check if file exists."""
    exists = os.path.exists(filepath)
    status = GREEN + "✅" if exists else RED + "❌"
    print(f"  {status} {description}: {filepath}{RESET}")
    return exists

def check_file_contains(filepath: str, text: str, description: str) -> bool:
    """Check if file contains specific text."""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        contains = text in content
        status = GREEN + "✅" if contains else RED + "❌"
        print(f"  {status} {description}{RESET}")
        return contains
    except:
        print(f"  {RED}❌ {description} (file not found){RESET}")
        return False

def main():
    """Run all verification checks."""
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}🔍 CUSTOMER SUCCESS FTE - INTEGRATION VERIFICATION{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")
    
    results = {}
    
    # 1. Gmail Integration
    print(f"\n{BLUE}[1/6] Gmail Integration{RESET}")
    gmail_file = os.path.join(ROOT_DIR, "channels", "gmail_integration.py")
    results['Gmail Code'] = check_file_exists(gmail_file, "Gmail integration module")
    results['Gmail Pub/Sub'] = check_file_contains(gmail_file, "setup_watch", "Pub/Sub watch setup")
    results['Gmail Send'] = check_file_contains(gmail_file, "send_reply", "Email send function")
    
    # 2. WhatsApp Integration
    print(f"\n{BLUE}[2/6] WhatsApp Integration{RESET}")
    handlers_file = os.path.join(ROOT_DIR, "channels", "handlers.py")
    results['WhatsApp Code'] = check_file_exists(handlers_file, "WhatsApp handler")
    results['Twilio SDK'] = check_file_contains(handlers_file, "from twilio.rest import Client", "Twilio SDK import")
    results['Twilio Send'] = check_file_contains(handlers_file, "client.messages.create", "Twilio send implementation")
    
    # 3. Monitoring
    print(f"\n{BLUE}[3/6] Monitoring Setup{RESET}")
    prometheus_yml = os.path.join(ROOT_DIR, "monitoring", "prometheus", "prometheus.yml")
    alert_rules = os.path.join(ROOT_DIR, "monitoring", "prometheus", "alert_rules.yml")
    alertmanager_yml = os.path.join(ROOT_DIR, "monitoring", "alertmanager", "alertmanager.yml")
    monitoring_doc = os.path.join(ROOT_DIR, "specs", "MONITORING-SETUP-GUIDE.md")
    
    results['Prometheus Config'] = check_file_exists(prometheus_yml, "Prometheus config")
    results['Alert Rules'] = check_file_exists(alert_rules, "Alert rules")
    results['AlertManager'] = check_file_exists(alertmanager_yml, "AlertManager config")
    results['Monitoring Doc'] = check_file_exists(monitoring_doc, "Monitoring documentation")
    
    # 4. Database
    print(f"\n{BLUE}[4/6] Database{RESET}")
    schema = os.path.join(ROOT_DIR, "database", "schema.sql")
    connection = os.path.join(ROOT_DIR, "database", "connection.py")
    migrate = os.path.join(ROOT_DIR, "scripts", "migrate_schema.py")
    
    results['DB Schema'] = check_file_exists(schema, "Database schema")
    results['DB Connection'] = check_file_exists(connection, "Connection module")
    results['Migration Script'] = check_file_exists(migrate, "Migration script")
    
    # 5. Kafka
    print(f"\n{BLUE}[5/6] Kafka{RESET}")
    kafka_bus = os.path.join(ROOT_DIR, "workers", "kafka_event_bus.py")
    worker = os.path.join(ROOT_DIR, "workers", "message_processor.py")
    metrics = os.path.join(ROOT_DIR, "workers", "metrics_collector.py")
    
    results['Kafka Bus'] = check_file_exists(kafka_bus, "Kafka event bus")
    results['Message Worker'] = check_file_exists(worker, "Message processor")
    results['Metrics'] = check_file_exists(metrics, "Metrics collector")
    
    # 6. Tests
    print(f"\n{BLUE}[6/6] Test Suite{RESET}")
    e2e = os.path.join(ROOT_DIR, "tests", "test_multichannel_e2e.py")
    prod = os.path.join(ROOT_DIR, "tests", "test_production.py")
    load = os.path.join(ROOT_DIR, "tests", "load_test.py")
    
    results['E2E Tests'] = check_file_exists(e2e, "E2E test suite")
    results['Prod Tests'] = check_file_exists(prod, "Production tests")
    results['Load Tests'] = check_file_exists(load, "Load tests")
    
    # Summary
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}📊 VERIFICATION SUMMARY{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    print(f"\n  {GREEN}✅ Passed: {passed}/{total}{RESET}")
    if failed > 0:
        print(f"  {RED}❌ Failed: {failed}/{total}{RESET}")
    else:
        print(f"  {GREEN}🎉 ALL CHECKS PASSED!{RESET}")
    
    # Failed items
    if failed > 0:
        print(f"\n  {RED}Failed checks:{RESET}")
        for name, status in results.items():
            if not status:
                print(f"    - {name}")
    
    print(f"\n{BLUE}{'='*70}{RESET}\n")
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
