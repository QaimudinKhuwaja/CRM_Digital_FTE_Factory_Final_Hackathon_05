"""
Performance Baseline Tests

Measures performance metrics for the Customer Success FTE prototype.
Establishes baseline for comparison with production implementation.

Metrics Tracked:
- Response time (processing)
- Response time (delivery)
- Accuracy on test set
- Escalation rate
- Cross-channel identification accuracy
- Sentiment detection accuracy
"""

import sys
import time
from pathlib import Path
from datetime import datetime

# Add src to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from agent.skills import SkillsRegistry, SkillCompositions, execute_skill
from agent.memory import reset_memory_manager
from agent.normalizer import MessageNormalizer


# Test dataset (sample from 55 tickets)
TEST_TICKETS = [
    {
        "id": 1,
        "channel": "email",
        "customer_email": "john@example.com",
        "content": "Hi, I just signed up and I'm trying to make my first API call. Where do I find my API key?",
        "expected_escalation": False,
        "category": "technical"
    },
    {
        "id": 2,
        "channel": "whatsapp",
        "customer_phone": "+14155551234",
        "content": "hey my tests are timing out. how do i increase timeout?",
        "expected_escalation": False,
        "category": "technical"
    },
    {
        "id": 4,
        "channel": "email",
        "customer_email": "pricing@bigcorp.com",
        "content": "We are a Fortune 500 company. What are your enterprise pricing options?",
        "expected_escalation": True,
        "category": "pricing"
    },
    {
        "id": 5,
        "channel": "whatsapp",
        "customer_phone": "+14155559876",
        "content": "This is ridiculous! Your API has been down for 2 hours! I want a refund NOW!",
        "expected_escalation": True,
        "category": "complaint"
    },
    {
        "id": 11,
        "channel": "whatsapp",
        "customer_phone": "+14155553456",
        "content": "human agent please. this is urgent.",
        "expected_escalation": True,
        "category": "escalation_request"
    },
    {
        "id": 19,
        "channel": "email",
        "customer_email": "developer@newcustomer.com",
        "content": "Hello! I'm new to API testing. Is there a tutorial or getting started guide?",
        "expected_escalation": False,
        "category": "general"
    },
    {
        "id": 20,
        "channel": "whatsapp",
        "customer_phone": "+14155556789",
        "content": "forgot my password. how to reset?",
        "expected_escalation": False,
        "category": "account"
    },
    {
        "id": 38,
        "channel": "whatsapp",
        "customer_phone": "+14155552345",
        "content": "your product is amazing! saved us so much time. thanks team!",
        "expected_escalation": False,
        "category": "feedback"
    },
    {
        "id": 47,
        "channel": "whatsapp",
        "customer_phone": "+14155555678",
        "content": "getting 401 on all api calls even with valid key. urgent!",
        "expected_escalation": False,
        "category": "technical"
    },
    {
        "id": 52,
        "channel": "email",
        "customer_email": "urgent@customer.com",
        "content": "URGENT: Production API down! We're losing thousands per minute!",
        "expected_escalation": True,
        "category": "urgent"
    }
]


def measure_processing_time():
    """Measure average processing time per message."""
    print("\n" + "="*60)
    print("Performance Test: Processing Time")
    print("="*60)
    
    reset_memory_manager()
    registry = SkillsRegistry()
    composition = SkillCompositions(registry)
    
    processing_times = []
    
    for ticket in TEST_TICKETS:
        start_time = time.time()
        
        # Process message
        result = composition.process_incoming_message(
            message=ticket["content"],
            channel=ticket["channel"],
            email=ticket.get("customer_email"),
            phone=ticket.get("customer_phone")
        )
        
        end_time = time.time()
        processing_time_ms = (end_time - start_time) * 1000
        processing_times.append(processing_time_ms)
    
    # Calculate statistics
    avg_time = sum(processing_times) / len(processing_times)
    max_time = max(processing_times)
    min_time = min(processing_times)
    p95_time = sorted(processing_times)[int(len(processing_times) * 0.95)]
    
    print(f"\nProcessing Time Statistics:")
    print(f"  Average: {avg_time:.2f}ms")
    print(f"  Min: {min_time:.2f}ms")
    print(f"  Max: {max_time:.2f}ms")
    print(f"  P95: {p95_time:.2f}ms")
    
    # Check against target (< 3 seconds = 3000ms)
    target = 3000  # 3 seconds
    pass_rate = avg_time < target
    
    print(f"\n  Target: < {target}ms")
    print(f"  Status: {'✅ PASS' if pass_rate else '❌ FAIL'}")
    
    return {
        "metric": "processing_time",
        "average_ms": avg_time,
        "min_ms": min_time,
        "max_ms": max_time,
        "p95_ms": p95_time,
        "target_ms": target,
        "passed": pass_rate
    }


def measure_escalation_accuracy():
    """Measure accuracy of escalation decisions."""
    print("\n" + "="*60)
    print("Performance Test: Escalation Accuracy")
    print("="*60)
    
    reset_memory_manager()
    registry = SkillsRegistry()
    composition = SkillCompositions(registry)
    
    correct = 0
    total = len(TEST_TICKETS)
    
    for ticket in TEST_TICKETS:
        result = composition.process_incoming_message(
            message=ticket["content"],
            channel=ticket["channel"],
            email=ticket.get("customer_email"),
            phone=ticket.get("customer_phone")
        )
        
        actual_escalation = result["final_decision"]["action"] == "escalate"
        expected_escalation = ticket["expected_escalation"]
        
        if actual_escalation == expected_escalation:
            correct += 1
    
    accuracy = (correct / total) * 100
    
    print(f"\nEscalation Accuracy:")
    print(f"  Correct: {correct}/{total}")
    print(f"  Accuracy: {accuracy:.1f}%")
    
    # Check against target (> 85%)
    target = 85
    pass_rate = accuracy >= target
    
    print(f"  Target: > {target}%")
    print(f"  Status: {'✅ PASS' if pass_rate else '❌ FAIL'}")
    
    return {
        "metric": "escalation_accuracy",
        "correct": correct,
        "total": total,
        "accuracy_percent": accuracy,
        "target_percent": target,
        "passed": pass_rate
    }


def measure_cross_channel_identification():
    """Measure accuracy of cross-channel customer identification."""
    print("\n" + "="*60)
    print("Performance Test: Cross-Channel Identification")
    print("="*60)
    
    reset_memory_manager()
    registry = SkillsRegistry()
    
    # Test: Same customer contacts via different channels
    test_cases = [
        {
            "name": "Email then WhatsApp",
            "first": {"email": "multi@example.com"},
            "second": {"phone": "+14155559999", "email": "multi@example.com"}
        },
        {
            "name": "Phone then Email",
            "first": {"phone": "+14155551111"},
            "second": {"email": "phone_first@example.com", "phone": "+14155551111"}
        },
        {
            "name": "Name Variation",
            "first": {"email": "name@example.com", "name": "John"},
            "second": {"email": "name@example.com", "name": "Johnny"}
        }
    ]
    
    correct = 0
    total = len(test_cases)
    
    for case in test_cases:
        # First contact
        result1 = registry.execute_skill(
            "customer_identification",
            **case["first"]
        )
        
        # Second contact
        result2 = registry.execute_skill(
            "customer_identification",
            **case["second"]
        )
        
        # Should be same customer
        if result1.output["customer_id"] == result2.output["customer_id"]:
            correct += 1
            print(f"  ✓ {case['name']}: Same customer identified")
        else:
            print(f"  ✗ {case['name']}: Different customers (FAIL)")
    
    accuracy = (correct / total) * 100
    
    print(f"\nCross-Channel Identification:")
    print(f"  Correct: {correct}/{total}")
    print(f"  Accuracy: {accuracy:.1f}%")
    
    # Check against target (> 95%)
    target = 95
    pass_rate = accuracy >= target
    
    print(f"  Target: > {target}%")
    print(f"  Status: {'✅ PASS' if pass_rate else '❌ FAIL'}")
    
    return {
        "metric": "cross_channel_identification",
        "correct": correct,
        "total": total,
        "accuracy_percent": accuracy,
        "target_percent": target,
        "passed": pass_rate
    }


def measure_sentiment_accuracy():
    """Measure accuracy of sentiment detection."""
    print("\n" + "="*60)
    print("Performance Test: Sentiment Accuracy")
    print("="*60)
    
    test_cases = [
        {
            "message": "Your product is amazing! Best ever!",
            "expected_label": ["positive", "very_positive"]
        },
        {
            "message": "This is ridiculous! I want a refund!",
            "expected_label": ["negative", "very_negative"]
        },
        {
            "message": "How do I reset my password?",
            "expected_label": ["neutral"]
        },
        {
            "message": "I'm frustrated but the product works",
            "expected_label": ["negative", "neutral"]
        },
        {
            "message": "Thanks for the help!",
            "expected_label": ["positive"]
        }
    ]
    
    correct = 0
    total = len(test_cases)
    
    for case in test_cases:
        result = execute_skill("sentiment_analysis", message=case["message"])
        
        if result.output["label"] in case["expected_label"]:
            correct += 1
            print(f"  ✓ '{case['message'][:40]}...' → {result.output['label']}")
        else:
            print(f"  ✗ '{case['message'][:40]}...' → {result.output['label']} (expected: {case['expected_label']})")
    
    accuracy = (correct / total) * 100
    
    print(f"\nSentiment Detection:")
    print(f"  Correct: {correct}/{total}")
    print(f"  Accuracy: {accuracy:.1f}%")
    
    # Check against target (> 90%)
    target = 90
    pass_rate = accuracy >= target
    
    print(f"  Target: > {target}%")
    print(f"  Status: {'✅ PASS' if pass_rate else '❌ FAIL'}")
    
    return {
        "metric": "sentiment_accuracy",
        "correct": correct,
        "total": total,
        "accuracy_percent": accuracy,
        "target_percent": target,
        "passed": pass_rate
    }


def run_full_performance_baseline():
    """Run complete performance baseline test suite."""
    print("="*60)
    print("Customer Success FTE - Performance Baseline")
    print("="*60)
    print(f"Test Date: {datetime.utcnow().isoformat()}")
    print(f"Test Dataset: {len(TEST_TICKETS)} sample tickets")
    
    results = []
    
    # Run all performance tests
    results.append(measure_processing_time())
    results.append(measure_escalation_accuracy())
    results.append(measure_cross_channel_identification())
    results.append(measure_sentiment_accuracy())
    
    # Summary
    print("\n" + "="*60)
    print("Performance Baseline Summary")
    print("="*60)
    
    all_passed = True
    for result in results:
        status = "✅ PASS" if result["passed"] else "❌ FAIL"
        print(f"\n{result['metric'].replace('_', ' ').title()}:")
        print(f"  Result: {result.get('average_ms', result.get('accuracy_percent', 'N/A'))}")
        print(f"  Target: {result.get('target_ms', result.get('target_percent', 'N/A'))}")
        print(f"  Status: {status}")
        
        if not result["passed"]:
            all_passed = False
    
    print("\n" + "="*60)
    print(f"Overall Status: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    print("="*60)
    
    return {
        "test_date": datetime.utcnow().isoformat(),
        "results": results,
        "all_passed": all_passed
    }


if __name__ == "__main__":
    results = run_full_performance_baseline()
    
    # Save results for reference
    import json
    output_file = src_path.parent / "specs" / "performance-baseline-results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: {output_file}")
    
    sys.exit(0 if results["all_passed"] else 1)
