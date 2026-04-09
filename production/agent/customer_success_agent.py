"""
Customer Success FTE - Production Agent
Handles customer messages, searches knowledge base, and generates responses using Gemini LLM.
"""

import os
import logging
import json
from typing import Optional, Dict, Any, List
from datetime import datetime

# Import tools
from .tools import call_tool, get_production_tools

# Import Gemini Agent
try:
    from .gemini_agent import create_gemini_agent
    GEMINI_AVAILABLE = True
except Exception as e:
    GEMINI_AVAILABLE = False

logger = logging.getLogger(__name__)

# =============================================================================
# Agent Class
# =============================================================================

class CustomerSuccessAgent:
    def __init__(self):
        # Get the tools instance
        self.tools = get_production_tools()
        
        # Initialize Gemini agent if available
        self.gemini_agent = None
        if GEMINI_AVAILABLE:
            try:
                self.gemini_agent = create_gemini_agent()
                logger.info("✅ Gemini LLM agent initialized")
            except Exception as e:
                logger.warning(f"⚠️ Gemini agent failed to initialize: {e}")
                self.gemini_agent = None
        
        # Statistics
        self.stats = {
            "messages_processed": 0,
            "escalations": 0,
            "responses_sent": 0,
            "errors": 0,
            "gemini_responses": 0,
            "fallback_responses": 0,
            "tool_usage": {
                "total_calls": 0,
                "calls_by_tool": {},
                "first_call": None,
                "last_call": None
            }
        }

    async def process_message(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for processing a customer message.
        Now integrates with PostgreSQL for persistence and Gemini LLM for responses.
        """
        start_time = datetime.utcnow()
        try:
            # 1. Extract Data
            channel = message_data.get("channel", "web_form")
            customer_id = message_data.get("customer_email") or message_data.get("customer_phone", "unknown")
            customer_name = message_data.get("customer_name", "Customer")
            content = message_data.get("content", "")
            subject = message_data.get("subject", "Support Request")
            priority = message_data.get("priority", "medium")
            category = message_data.get("category", "general")
            conversation_id = message_data.get("conversation_id")
            ticket_id = message_data.get("ticket_id")

            # If ticket_id not provided, create ticket
            if not ticket_id:
                ticket_result = await call_tool(
                    "create_ticket",
                    customer_id=customer_id,
                    issue=f"{subject}: {content}",
                    priority=priority,
                    channel=channel,
                    category=category
                )

                if not ticket_result.get("success"):
                    return {"success": False, "error": "Failed to create ticket"}

                # Get ticket ID from result
                ticket_data = ticket_result.get("data", ticket_result)
                ticket_id = ticket_data.get("ticket_id")

            print(f">>> 🎫 Ticket ID: {ticket_id}")

            # 2. Check for escalation triggers FIRST
            should_escalate, escalation_reason = self._check_escalation(content)
            
            if should_escalate:
                print(f">>> 🚨 Escalation triggered: {escalation_reason}")
                response = await self._generate_escalation_response(
                    escalation_reason=escalation_reason,
                    channel=channel,
                    customer_name=customer_name,
                    ticket_id=ticket_id
                )
                await call_tool("escalate_to_human", ticket_id=ticket_id, reason=escalation_reason)
                
                self.stats["messages_processed"] += 1
                self.stats["escalations"] += 1
                
                return {
                    "success": True,
                    "ticket_id": ticket_id,
                    "response": response,
                    "should_escalate": True,
                    "escalation_reason": escalation_reason,
                    "processing_time_ms": (datetime.utcnow() - start_time).total_seconds() * 1000
                }

            # 3. Search Knowledge Base for context
            kb_result = await call_tool(
                "search_knowledge_base",
                query=content,
                max_results=3  # Get multiple results for better context
            )
            
            # Extract data safely
            kb_data = kb_result.get("data", kb_result)
            kb_found = kb_data.get("found", False)
            kb_results = kb_data.get("results", [])

            print(f">>> 🧠 Agent Logic: KB Found={kb_found}, Count={len(kb_results)}")

            # 4. Generate Response using Gemini LLM (with fallback)
            if self.gemini_agent:
                print(">>> 🤖 Using Gemini LLM for response generation")
                
                # Build context from KB results
                kb_context = ""
                if kb_found and len(kb_results) > 0:
                    kb_context = "\n\nRelevant Documentation:\n"
                    for i, result in enumerate(kb_results[:3], 1):
                        kb_context += f"\n{i}. {result.get('title', 'Info')}:\n{result.get('content', '')[:500]}\n"
                
                # Get conversation history if available
                conversation_history = []
                if conversation_id:
                    conversation_history = await self._get_conversation_history(conversation_id)
                
                # Generate response with Gemini
                gemini_result = self.gemini_agent.generate_response(
                    customer_message=content,
                    channel=channel,
                    customer_name=customer_name,
                    conversation_history=conversation_history,
                    kb_context=kb_context
                )
                
                if gemini_result.get("success"):
                    response = gemini_result.get("response", "")
                    self.stats["gemini_responses"] += 1
                    print(f">>> ✅ Gemini response generated ({len(response)} chars)")
                else:
                    # Fallback to KB-based response
                    print(f">>> ⚠️ Gemini failed, using fallback: {gemini_result.get('error')}")
                    response = await self._generate_response_from_kb(
                        knowledge=kb_results[0].get("content", "") if kb_results else "",
                        question=content,
                        channel=channel,
                        customer_name=customer_name,
                        ticket_id=ticket_id
                    )
                    self.stats["fallback_responses"] += 1
            else:
                # No Gemini - use KB-based response
                print(">>> ⚠️ Gemini not available, using KB-based response")
                if kb_found and len(kb_results) > 0:
                    best_match = kb_results[0]
                    kb_content = best_match.get("content", "Information found but content is empty.")
                    response = await self._generate_response_from_kb(
                        knowledge=kb_content,
                        question=content,
                        channel=channel,
                        customer_name=customer_name,
                        ticket_id=ticket_id
                    )
                else:
                    response = await self._generate_escalation_response(
                        escalation_reason="no_knowledge_base_match",
                        channel=channel,
                        customer_name=customer_name,
                        ticket_id=ticket_id
                    )
                    should_escalate = True
                    await call_tool("escalate_to_human", ticket_id=ticket_id, reason="no_knowledge_base_match")
                
                self.stats["fallback_responses"] += 1

            # 5. Send Response (Save to DB/Ticket Store)
            await call_tool(
                "send_response",
                ticket_id=ticket_id,
                message=response,
                channel=channel,
                customer_name=customer_name
            )

            self.stats["messages_processed"] += 1
            self.stats["responses_sent"] += 1
            if should_escalate: self.stats["escalations"] += 1

            return {
                "success": True,
                "ticket_id": ticket_id,
                "response": response,
                "should_escalate": should_escalate,
                "escalation_reason": escalation_reason if should_escalate else None,
                "processing_time_ms": (datetime.utcnow() - start_time).total_seconds() * 1000
            }

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            self.stats["errors"] += 1
            return {"success": False, "error": str(e)}

    def _check_escalation(self, message: str) -> tuple[bool, Optional[str]]:
        """Check if message requires escalation before LLM processing."""
        message_lower = message.lower()

        # Pricing inquiries
        pricing_keywords = ["pricing", "price", "cost", "how much", "discount", "coupon", "enterprise plan", "plan cost"]
        if any(keyword in message_lower for keyword in pricing_keywords):
            return True, "pricing_inquiry"

        # Legal threats
        legal_keywords = ["lawyer", "attorney", "legal", "sue", "lawsuit"]
        if any(keyword in message_lower for keyword in legal_keywords):
            return True, "legal_threat"

        # Billing/refunds
        billing_keywords = ["refund", "chargeback", "duplicate charge", "billing dispute"]
        if any(keyword in message_lower for keyword in billing_keywords):
            return True, "billing_dispute"

        # Human request
        human_keywords = ["human", "agent", "representative", "real person", "live support"]
        if any(keyword in message_lower for keyword in human_keywords):
            return True, "customer_requested_human"

        # Competitor mentions
        competitor_keywords = ["postman", "insomnia", "swaggerhub"]
        if any(keyword in message_lower for keyword in competitor_keywords):
            return True, "competitor_comparison"

        # Check for aggressive language (simple heuristic)
        aggressive_keywords = ["ridiculous", "broken", "terrible", "awful", "worst", "hate", "stupid", "useless"]
        if any(keyword in message_lower for keyword in aggressive_keywords):
            return True, "angry_customer"

        return False, None

    async def _get_conversation_history(self, conversation_id: str) -> List[Dict[str, str]]:
        """Retrieve conversation history from database."""
        pool = self.tools.db_pool
        if not pool:
            return []
        
        try:
            async with pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT role, content, created_at
                    FROM messages
                    WHERE conversation_id = $1
                    ORDER BY created_at DESC
                    LIMIT 10
                    """,
                    conversation_id
                )
                
                return [
                    {"role": row["role"], "content": row["content"]}
                    for row in rows
                ]
        except Exception as e:
            logger.error(f"Error fetching conversation history: {e}")
            return []

    async def _generate_response_from_kb(self, knowledge: str, question: str,
                                         channel: str, customer_name: Optional[str],
                                         ticket_id: str) -> str:
        """
        Generate a helpful response directly from the found documentation.
        Fallback method when Gemini is unavailable.
        """
        # 1. Clean up the knowledge content (remove markdown artifacts if needed)
        clean_content = knowledge.replace("###", "").replace("**", "").strip()
        
        # 2. Construct the response
        response = f"Here is the information regarding '{question}':\n\n{clean_content}"
        
        # 3. Format for channel (Email/WhatsApp)
        # We access the tool's formatting function
        tools = get_production_tools()
        return tools._format_for_channel(
            message=response,
            channel=channel,
            customer_name=customer_name,
            ticket_id=ticket_id
        )

    async def _generate_escalation_response(self, escalation_reason: str, channel: str,
                                           customer_name: Optional[str], ticket_id: str) -> str:
        """Generate an escalation acknowledgment response."""
        reason_templates = {
            "no_knowledge_base_match": "I'm unable to find specific information about your question in our documentation.",
            "pricing_inquiry": "I understand you have questions about pricing.",
            "angry_customer": "I sincerely apologize for the frustration you're experiencing.",
            "technical_issue": "This seems to be a complex technical issue.",
            "legal_threat": "I understand you have a legal concern.",
            "billing_dispute": "I understand you have a billing concern.",
            "customer_requested_human": "I understand you'd like to speak with a human representative.",
            "competitor_comparison": "I understand you're comparing solutions."
        }
        
        base_message = reason_templates.get(escalation_reason, "I'm escalating this to our specialist team.")
        
        full_message = f"{base_message} Our technical specialists will assist you. A representative will contact you within 24 hours. Your ticket reference is {ticket_id}."
        
        # Format for channel
        tools = get_production_tools()
        return tools._format_for_channel(
            message=full_message,
            channel=channel,
            customer_name=customer_name,
            ticket_id=ticket_id
        )

    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics."""
        return {
            "messages_processed": self.stats["messages_processed"],
            "escalations": self.stats["escalations"],
            "responses_sent": self.stats["responses_sent"],
            "errors": self.stats["errors"],
            "gemini_responses": self.stats["gemini_responses"],
            "fallback_responses": self.stats["fallback_responses"],
            "tool_usage": self.stats["tool_usage"]
        }

# =============================================================================
# Singleton Instance
# =============================================================================

_agent_instance: Optional[CustomerSuccessAgent] = None

def get_customer_success_agent() -> CustomerSuccessAgent:
    """Get or create agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = CustomerSuccessAgent()
    return _agent_instance

async def process_customer_message(message_data: Dict[str, Any]) -> Dict[str, Any]:
    """Process a customer message using the agent."""
    agent = get_customer_success_agent()
    return await agent.process_message(message_data)
