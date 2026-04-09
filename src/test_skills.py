"""
Agent Skills Test Script

Tests all 5 agent skills:
1. Knowledge Retrieval
2. Sentiment Analysis
3. Escalation Decision
4. Channel Adaptation
5. Customer Identification

Also tests skill compositions (workflows).
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from agent.skills import (
    SkillsRegistry, SkillCompositions,
    KnowledgeRetrievalSkill, SentimentAnalysisSkill,
    EscalationDecisionSkill, ChannelAdaptationSkill,
    CustomerIdentificationSkill,
    get_skills_registry, execute_skill, get_all_skill_definitions,
    SkillCategory, SkillTrigger
)
from agent.memory import reset_memory_manager


def test_skill_definitions():
    """Test that all skill definitions are properly formatted."""
    print("\n" + "="*60)
    print("Test: Skill Definitions")
    print("="*60)
    
    registry = SkillsRegistry()
    definitions = registry.get_skill_definitions()
    
    print(f"Number of skills defined: {len(definitions)}")
    
    # Check all expected skills are present
    expected_skills = [
        "knowledge_retrieval",
        "sentiment_analysis",
        "escalation_decision",
        "channel_adaptation",
        "customer_identification"
    ]
    
    defined_names = [s["name"] for s in definitions]
    
    for skill_name in expected_skills:
        assert skill_name in defined_names, f"Missing skill: {skill_name}"
        print(f"  ✓ {skill_name}")
    
    # Check each skill has required fields
    for skill in definitions:
        assert "name" in skill
        assert "description" in skill
        assert "category" in skill
        assert "trigger" in skill
        assert "inputs" in skill
        assert "outputs" in skill
        assert "usage_guidelines" in skill
    
    print("\n✓ PASS: All skill definitions are properly formatted")
    return True


def test_knowledge_retrieval_skill():
    """Test the Knowledge Retrieval skill."""
    print("\n" + "="*60)
    print("Test: Knowledge Retrieval Skill")
    print("="*60)
    
    skill = KnowledgeRetrievalSkill()
    
    # Test 1: Search for existing topic
    print("\n1. Searching for 'API key'...")
    result = skill.execute(query="How do I get an API key?")
    
    assert result.skill_name == "knowledge_retrieval"
    assert result.success == True
    print(f"   Success: {result.success}")
    print(f"   Confidence: {result.confidence}")
    print(f"   Execution time: {result.execution_time_ms:.2f}ms")
    
    if result.output.get("found"):
        print(f"   Results found: {len(result.output['results'])}")
        if result.output["results"]:
            print(f"   First result: {result.output['results'][0]['title']}")
    
    # Test 2: Search for nonexistent topic
    print("\n2. Searching for nonexistent topic...")
    result = skill.execute(query="xyznonexistent123abc")
    
    assert result.success == True
    assert result.output.get("found") == False
    print(f"   Found: {result.output['found']}")
    
    # Test 3: Search with category filter
    print("\n3. Searching with category filter...")
    result = skill.execute(query="timeout", category="testing")
    
    print(f"   Success: {result.success}")
    if result.output.get("found"):
        print(f"   Results: {len(result.output['results'])}")
    
    print("\n✓ PASS: Knowledge Retrieval skill works correctly")
    return True


def test_sentiment_analysis_skill():
    """Test the Sentiment Analysis skill."""
    print("\n" + "="*60)
    print("Test: Sentiment Analysis Skill")
    print("="*60)
    
    skill = SentimentAnalysisSkill()
    
    # Test 1: Positive message
    print("\n1. Analyzing positive message...")
    result = skill.execute(message="Your product is amazing! Saved us so much time!")
    
    assert result.success == True
    assert result.output["label"] in ["positive", "very_positive"]
    print(f"   Score: {result.output['score']}")
    print(f"   Label: {result.output['label']}")
    print(f"   Confidence: {result.output['confidence']}")
    
    # Test 2: Negative message
    print("\n2. Analyzing negative message...")
    result = skill.execute(message="This is RIDICULOUS! Your API is broken!")
    
    assert result.success == True
    assert result.output["label"] in ["negative", "very_negative"]
    print(f"   Score: {result.output['score']}")
    print(f"   Label: {result.output['label']}")
    print(f"   Needs escalation: {result.output['needs_escalation']}")
    
    # Test 3: Neutral message
    print("\n3. Analyzing neutral message...")
    result = skill.execute(message="How do I reset my password?")
    
    assert result.success == True
    print(f"   Score: {result.output['score']}")
    print(f"   Label: {result.output['label']}")
    
    # Test 4: Angry message with escalation
    print("\n4. Analyzing angry message...")
    result = skill.execute(message="I want a refund NOW! This is a scam!")
    
    assert result.success == True
    print(f"   Score: {result.output['score']}")
    print(f"   Needs escalation: {result.output['needs_escalation']}")
    
    print("\n✓ PASS: Sentiment Analysis skill works correctly")
    return True


def test_escalation_decision_skill():
    """Test the Escalation Decision skill."""
    print("\n" + "="*60)
    print("Test: Escalation Decision Skill")
    print("="*60)
    
    skill = EscalationDecisionSkill()
    
    # Test 1: Pricing inquiry (must escalate)
    print("\n1. Testing pricing inquiry...")
    result = skill.execute(
        content="How much does the enterprise plan cost?",
        category="pricing"
    )
    
    assert result.success == True
    assert result.output["should_escalate"] == True
    print(f"   Should escalate: {result.output['should_escalate']}")
    print(f"   Reason: {result.output['reason']}")
    
    # Test 2: Technical question (no escalation)
    print("\n2. Testing technical question...")
    result = skill.execute(
        content="How do I configure timeout settings?",
        category="technical"
    )
    
    assert result.success == True
    print(f"   Should escalate: {result.output['should_escalate']}")
    
    # Test 3: Angry customer (must escalate)
    print("\n3. Testing angry customer...")
    result = skill.execute(
        content="This is the worst service ever! I'm losing money!",
        sentiment_score=-0.8
    )
    
    assert result.success == True
    assert result.output["should_escalate"] == True
    print(f"   Should escalate: {result.output['should_escalate']}")
    print(f"   Reason: {result.output['reason']}")
    
    # Test 4: Human request (must escalate)
    print("\n4. Testing human agent request...")
    result = skill.execute(
        content="I want to talk to a human agent please"
    )
    
    assert result.success == True
    assert result.output["should_escalate"] == True
    print(f"   Should escalate: {result.output['should_escalate']}")
    
    # Test 5: Failed knowledge base (must escalate after 2 attempts)
    print("\n5. Testing failed knowledge base search...")
    result = skill.execute(
        content="Some obscure question",
        search_attempts=2
    )
    
    assert result.success == True
    assert result.output["should_escalate"] == True
    print(f"   Should escalate: {result.output['should_escalate']}")
    print(f"   Reason: {result.output['reason']}")
    
    print("\n✓ PASS: Escalation Decision skill works correctly")
    return True


def test_channel_adaptation_skill():
    """Test the Channel Adaptation skill."""
    print("\n" + "="*60)
    print("Test: Channel Adaptation Skill")
    print("="*60)
    
    skill = ChannelAdaptationSkill()
    
    message = "To get your API key, go to Settings → API Keys → Generate New Key. Copy and store it securely."
    
    # Test 1: Email format
    print("\n1. Formatting for Email...")
    result = skill.execute(
        message=message,
        channel="email",
        customer_name="John"
    )
    
    assert result.success == True
    assert result.output["includes_greeting"] == True
    assert result.output["includes_signature"] == True
    print(f"   Character count: {result.output['character_count']}")
    print(f"   Includes greeting: {result.output['includes_greeting']}")
    print(f"   Includes signature: {result.output['includes_signature']}")
    
    # Test 2: WhatsApp format
    print("\n2. Formatting for WhatsApp...")
    result = skill.execute(
        message=message,
        channel="whatsapp",
        customer_name="John"
    )
    
    assert result.success == True
    assert result.output["character_count"] < 500  # Should be short
    print(f"   Character count: {result.output['character_count']}")
    print(f"   Includes greeting: {result.output['includes_greeting']}")
    
    # Test 3: Web Form format
    print("\n3. Formatting for Web Form...")
    result = skill.execute(
        message=message,
        channel="web_form",
        customer_name="Web User"
    )
    
    assert result.success == True
    print(f"   Character count: {result.output['character_count']}")
    print(f"   Includes greeting: {result.output['includes_greeting']}")
    
    # Test 4: Long message truncation for WhatsApp
    print("\n4. Testing long message truncation...")
    long_message = "A" * 500  # Very long message
    result = skill.execute(
        message=long_message,
        channel="whatsapp"
    )
    
    assert result.output["character_count"] < 400  # Should be truncated
    print(f"   Original: 500 chars")
    print(f"   Formatted: {result.output['character_count']} chars")
    
    print("\n✓ PASS: Channel Adaptation skill works correctly")
    return True


def test_customer_identification_skill():
    """Test the Customer Identification skill."""
    print("\n" + "="*60)
    print("Test: Customer Identification Skill")
    print("="*60)
    
    # Reset memory for clean test
    reset_memory_manager()
    skill = CustomerIdentificationSkill()
    
    # Test 1: Create new customer with email
    print("\n1. Creating new customer with email...")
    result = skill.execute(email="john@example.com", name="John Doe")
    
    assert result.success == True
    assert result.output["is_new_customer"] == True
    assert result.output["customer_id"] is not None
    print(f"   Customer ID: {result.output['customer_id']}")
    print(f"   Is new: {result.output['is_new_customer']}")
    
    # Test 2: Resolve existing customer by email
    print("\n2. Resolving existing customer by email...")
    result = skill.execute(email="john@example.com")
    
    assert result.success == True
    assert result.output["is_new_customer"] == False
    print(f"   Customer ID: {result.output['customer_id']}")
    print(f"   Is new: {result.output['is_new_customer']}")
    
    # Test 3: Create customer with phone
    print("\n3. Creating customer with phone...")
    result = skill.execute(phone="+14155551234", name="Jane Smith")
    
    assert result.success == True
    assert result.output["is_new_customer"] == True
    print(f"   Customer ID: {result.output['customer_id']}")
    
    # Test 4: Cross-channel resolution (same customer, different identifier)
    print("\n4. Testing cross-channel resolution...")
    result = skill.execute(email="multi@example.com", name="Multi User")
    first_id = result.output["customer_id"]
    
    # Add phone to same customer
    result = skill.execute(phone="+14155559999", email="multi@example.com")
    print(f"   First ID: {first_id}")
    print(f"   Identifiers: {len(result.output['identifiers'])}")
    
    # Test 5: No identifier provided (should fail)
    print("\n5. Testing with no identifier...")
    result = skill.execute()
    
    assert result.success == False
    print(f"   Correctly failed with no identifier")
    
    print("\n✓ PASS: Customer Identification skill works correctly")
    return True


def test_skill_composition():
    """Test skill composition (complete workflow)."""
    print("\n" + "="*60)
    print("Test: Skill Composition (Complete Workflow)")
    print("="*60)
    
    # Reset memory for clean test
    reset_memory_manager()
    
    registry = SkillsRegistry()
    composition = SkillCompositions(registry)
    
    # Test 1: Technical question (should respond)
    print("\n1. Processing technical question...")
    result = composition.process_incoming_message(
        message="How do I get an API key?",
        channel="email",
        email="test@example.com",
        name="Test User"
    )
    
    print(f"   Workflow: {result['workflow']}")
    print(f"   Steps executed: {len(result['steps'])}")
    print(f"   Final decision: {result['final_decision']['action']}")
    
    if result["final_decision"]["action"] == "respond":
        print(f"   Response length: {len(result['final_decision']['response'])} chars")
    
    # Test 2: Pricing inquiry (should escalate)
    print("\n2. Processing pricing inquiry...")
    result = composition.process_incoming_message(
        message="How much does enterprise cost?",
        channel="email",
        email="pricing@example.com"
    )
    
    assert result["final_decision"]["action"] == "escalate"
    print(f"   Final decision: {result['final_decision']['action']}")
    print(f"   Reason: {result['final_decision']['reason']}")
    
    # Test 3: Angry customer (should escalate)
    print("\n3. Processing angry customer...")
    result = composition.process_incoming_message(
        message="This is RIDICULOUS! I want a refund!",
        channel="whatsapp",
        phone="+14155551234"
    )
    
    assert result["final_decision"]["action"] == "escalate"
    print(f"   Final decision: {result['final_decision']['action']}")
    print(f"   Reason: {result['final_decision']['reason']}")
    
    # Test 4: WhatsApp technical question (should respond)
    print("\n4. Processing WhatsApp technical question...")
    result = composition.process_incoming_message(
        message="hey how do i increase timeout?",
        channel="whatsapp",
        phone="+14155559876"
    )
    
    print(f"   Final decision: {result['final_decision']['action']}")
    if result["final_decision"]["action"] == "respond":
        response = result["final_decision"]["response"]
        print(f"   Response length: {len(response)} chars")
        print(f"   Channel: {result['final_decision']['channel']}")
    
    print("\n✓ PASS: Skill composition works correctly")
    return True


def test_convenience_functions():
    """Test convenience functions."""
    print("\n" + "="*60)
    print("Test: Convenience Functions")
    print("="*60)
    
    # Test get_all_skill_definitions
    print("\n1. Getting all skill definitions...")
    definitions = get_all_skill_definitions()
    
    assert len(definitions) == 5
    print(f"   Skills defined: {len(definitions)}")
    
    # Test execute_skill
    print("\n2. Executing skill via convenience function...")
    result = execute_skill("sentiment_analysis", message="Great product!")
    
    assert result.skill_name == "sentiment_analysis"
    assert result.success == True
    print(f"   Skill: {result.skill_name}")
    print(f"   Success: {result.success}")
    
    print("\n✓ PASS: Convenience functions work correctly")
    return True


def test_skills_registry_stats():
    """Test skills registry statistics."""
    print("\n" + "="*60)
    print("Test: Skills Registry Statistics")
    print("="*60)
    
    registry = SkillsRegistry()
    
    # Execute some skills
    registry.execute_skill("sentiment_analysis", message="Test")
    registry.execute_skill("knowledge_retrieval", query="Test")
    
    # Get stats
    stats = registry.get_stats()
    
    print(f"   Total skills: {stats['total_skills']}")
    print(f"   Skill names: {', '.join(stats['skill_names'])}")
    print(f"   Total executions: {stats['total_executions']}")
    
    assert stats["total_skills"] == 5
    assert stats["total_executions"] >= 2
    
    # Get execution history
    history = registry.get_execution_history(limit=10)
    print(f"   Execution history entries: {len(history)}")
    
    print("\n✓ PASS: Skills registry statistics work correctly")
    return True


def run_all_tests():
    """Run all agent skills tests."""
    print("="*60)
    print("Agent Skills - Test Suite")
    print("="*60)
    
    tests = [
        ("Skill Definitions", test_skill_definitions),
        ("Knowledge Retrieval", test_knowledge_retrieval_skill),
        ("Sentiment Analysis", test_sentiment_analysis_skill),
        ("Escalation Decision", test_escalation_decision_skill),
        ("Channel Adaptation", test_channel_adaptation_skill),
        ("Customer Identification", test_customer_identification_skill),
        ("Skill Composition", test_skill_composition),
        ("Convenience Functions", test_convenience_functions),
        ("Registry Statistics", test_skills_registry_stats),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except AssertionError as e:
            print(f"\n✗ FAIL: {name}")
            print(f"  Error: {e}")
            failed += 1
        except Exception as e:
            print(f"\n✗ ERROR: {name}")
            print(f"  Exception: {e}")
            failed += 1
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(tests))*100:.1f}%")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    
    if success:
        print("\n" + "="*60)
        print("All agent skills tests passed!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Some tests failed!")
        print("="*60)
    
    sys.exit(0 if success else 1)
