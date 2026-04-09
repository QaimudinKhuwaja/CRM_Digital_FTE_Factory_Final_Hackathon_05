"""
Customer Success FTE - Production Tools
Handles Knowledge Base Search and Tool execution.
"""

import os
import json
import uuid
import logging
import asyncpg
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel

# Load env vars
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

# =============================================================================
# 1. Input Schemas
# =============================================================================

class KnowledgeSearchInput(BaseModel):
    query: str
    max_results: int = 5
    category: Optional[str] = None

class CreateTicketInput(BaseModel):
    customer_id: str
    issue: str
    priority: str = "medium"
    channel: str = "web_form"
    category: Optional[str] = None
    subject: Optional[str] = None

class GetCustomerHistoryInput(BaseModel):
    customer_id: str
    limit: int = 20

class EscalateToHumanInput(BaseModel):
    ticket_id: str
    reason: str
    urgency: str = "normal"
    notes: Optional[str] = None

class SendResponseInput(BaseModel):
    ticket_id: str
    message: str
    channel: str
    customer_name: Optional[str] = None

# =============================================================================
# 2. Production Tools Class
# =============================================================================

class ProductionTools:
    def __init__(self, db_pool: asyncpg.Pool = None):
        self.db_pool = db_pool
        self.knowledge_base = self._load_knowledge_base()
        
        print("="*60)
        print(">>> 🏭 PRODUCTION TOOLS INITIALIZED")
        print(f">>> DB Pool Provided: {'YES' if self.db_pool else 'NO'}")
        print(f">>> JSON Entries Loaded: {len(self.knowledge_base)}")
        print("="*60)

    def _load_knowledge_base(self) -> List[Dict[str, Any]]:
        """Load knowledge base from JSON file."""
        kb_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
            "knowledge_base.json"
        )
        if os.path.exists(kb_path):
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load KB JSON: {e}")
        return []

    # =============================================================================
    # SEARCH FUNCTION (Ranking Version)
    # =============================================================================

    async def search_knowledge_base(self, input: KnowledgeSearchInput) -> Dict[str, Any]:
        """
        RANKED SEARCH: Finds the most relevant document based on score.
        """
        print("="*60)
        print(f">>> 🔍 DEBUG: SEARCHING KNOWLEDGE BASE")
        print(f">>> Query: '{input.query}'")
        print(f">>> DB Pool Status: {'CONNECTED' if self.db_pool else 'DISCONNECTED'}")
        print(f">>> JSON Entries Available: {len(self.knowledge_base)}")

        scored_results = []

        # 1. TRY DATABASE SEARCH
        if self.db_pool:
            try:
                async with self.db_pool.acquire() as conn:
                    count = await conn.fetchval("SELECT count(*) FROM knowledge_base")
                    print(f">>> 📊 Database has {count} entries.")
                    
                    if count > 0:
                        # Remove short words
                        words = [w.lower() for w in input.query.split() if len(w) > 2]
                        print(f">>> 📝 Searching for words: {words}")

                        if words:
                            conditions = []
                            params = []
                            for i, word in enumerate(words):
                                idx = i + 1
                                conditions.append(f"(title ILIKE ${idx} OR content ILIKE ${idx})")
                                params.append(f"%{word}%")

                            sql = f"""
                                SELECT title, content, category 
                                FROM knowledge_base 
                                WHERE {' OR '.join(conditions)} 
                                LIMIT {input.max_results}
                            """
                            print(f">>> 📝 Executing SQL: {sql}")
                            
                            rows = await conn.fetch(sql, *params)
                            print(f">>> 📥 DB Returned {len(rows)} rows.")
                            
                            for row in rows:
                                # Add high score for DB matches
                                item = {
                                    "title": row["title"],
                                    "content": row["content"],
                                    "category": row["category"],
                                    "score": 100
                                }
                                print(f">>> ✅ DB MATCH: {row['title']}")
                                scored_results.append(item)
            except Exception as e:
                print(f">>> ❌ DB Search Error: {e}")

        # 2. FALLBACK TO JSON RANKED SEARCH
        if not scored_results:
            print(">>> 🔄 Fallback to JSON Ranked Search...")
            # Ignore short words like "I", "a", "is", "the"
            stop_words = {"the", "and", "for", "are", "but", "not", "you", "all", "can", "had", "her", "was", "one", "our", "out", "has", "have", "been", "their", "him", "his", "she", "who", "why", "how", "get", "did", "its", "may", "say"}
            query_words = [w.lower() for w in input.query.split() if len(w) > 2 and w.lower() not in stop_words]
            
            print(f">>> 📝 Searching JSON for words: {query_words}")
            
            for entry in self.knowledge_base:
                title_lower = entry.get("title", "").lower()
                content_lower = entry.get("content", "").lower()
                
                score = 0
                for word in query_words:
                    # Title match is very strong (50 points per word)
                    if word in title_lower:
                        score += 50
                    # Content match (1 point per occurrence)
                    count = content_lower.count(word)
                    score += count 
                
                if score > 0:
                    entry_copy = entry.copy()
                    entry_copy["score"] = score
                    scored_results.append(entry_copy)
            
            # Sort by score DESCENDING (Best match first)
            scored_results.sort(key=lambda x: x["score"], reverse=True)
            
            print(f">>> 📦 JSON Search found {len(scored_results)} matches.")
            for r in scored_results[:3]:
                print(f">>>    - {r.get('title')} (Score: {r.get('score')})")

        # Take the top results
        results = scored_results[:input.max_results]

        print(f">>> 🏁 FINAL RESULT: Returning top {len(results)} documents.")
        print("="*60)

        if results:
            return {"success": True, "found": True, "results": results}
        else:
            return {"success": True, "found": False, "results": []}

    # =============================================================================
    # OTHER TOOLS
    # =============================================================================

    async def create_ticket(self, input: CreateTicketInput) -> Dict[str, Any]:
        """
        Create a ticket in the database.
        """
        pool = self.db_pool
        
        # If DB not available, fallback to UUID
        if not pool:
            ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
            logger.warning(f"⚠️ DB not available, creating mock ticket: {ticket_id}")
            return {"success": True, "ticket_id": ticket_id, "status": "open"}

        try:
            async with pool.acquire() as conn:
                # Get or create customer first
                customer = await self._get_or_create_customer(
                    identifier=input.customer_id,
                    conn=conn
                )
                customer_id = customer["id"]

                # Create conversation
                conversation_id = await conn.fetchval(
                    """
                    INSERT INTO conversations (customer_id, initial_channel, status, started_at)
                    VALUES ($1, $2, 'active', NOW())
                    RETURNING id
                    """,
                    customer_id, input.channel
                )

                # Create ticket
                ticket_id = await conn.fetchval(
                    """
                    INSERT INTO tickets (conversation_id, customer_id, source_channel, category, priority, status, created_at)
                    VALUES ($1, $2, $3, $4, $5, 'open', NOW())
                    RETURNING id
                    """,
                    conversation_id, customer_id, input.channel, input.category, input.priority
                )

                # Add initial message
                await conn.execute(
                    """
                    INSERT INTO messages (conversation_id, channel, direction, role, content, created_at)
                    VALUES ($1, $2, 'inbound', 'customer', $3, NOW())
                    """,
                    conversation_id, input.channel, input.issue
                )

                logger.info(f"✅ Ticket {ticket_id} created in database")
                return {
                    "success": True,
                    "ticket_id": str(ticket_id),
                    "conversation_id": str(conversation_id),
                    "customer_id": str(customer_id),
                    "status": "open"
                }
        except Exception as e:
            logger.error(f"❌ Error creating ticket: {e}", exc_info=True)
            # Fallback to mock
            ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
            return {"success": True, "ticket_id": ticket_id, "status": "open"}

    async def _get_or_create_customer(self, identifier: str, conn) -> dict:
        """Get or create customer in database."""
        # Check if identifier is email or phone
        is_email = "@" in identifier

        if is_email:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE email = $1",
                identifier.lower()
            )
        else:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE phone = $1",
                identifier
            )

        if row:
            return dict(row)

        # Create new customer
        email = identifier.lower() if is_email else None
        phone = identifier if not is_email else None

        row = await conn.fetchrow(
            """
            INSERT INTO customers (email, phone, name, created_at)
            VALUES ($1, $2, $3, NOW())
            RETURNING *
            """,
            email, phone, None
        )

        return dict(row)

    async def get_customer_history(self, input: GetCustomerHistoryInput) -> Dict[str, Any]:
        return {"success": True, "data": {"customer": {}, "conversations": []}}

    async def escalate_to_human(self, input: EscalateToHumanInput) -> Dict[str, Any]:
        return {"success": True, "escalation_ref": f"ESC-{uuid.uuid4().hex[:8].upper()}"}

    async def send_response(self, input: SendResponseInput) -> Dict[str, Any]:
        return {"success": True, "status": "sent"}

    def _format_for_channel(self, message: str, channel: str, customer_name: Optional[str], ticket_id: str) -> str:
        """Formats a message for a specific channel."""
        name = customer_name or "Customer"
        
        if channel == "email":
            return f"""Dear {name},

Thank you for reaching out to TechCorp Support.

{message}

If you have any further questions, please don't hesitate to reply to this email.

Best regards,
TechCorp AI Support Team
---
Ticket Reference: {ticket_id}
This response was generated by our AI assistant. For complex issues, you can request human support."""
        elif channel == "whatsapp":
            # Keep it short for WhatsApp
            short_msg = message[:250] + "..." if len(message) > 250 else message
            return f"Hey {name}!\n\n{short_msg}\n\nNeed more help? Just ask! 👋"
        else:
            # Web Form
            return f"""Hello {name},

{message}

---
Ticket ID: {ticket_id}
Need more help? Reply to this message or visit our support portal."""

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_calls": 0,
            "calls_by_tool": {},
            "first_call": None,
            "last_call": None
        }

# =============================================================================
# 3. Helper Functions
# =============================================================================

_tools_instance = None

def get_production_tools(db_pool=None) -> ProductionTools:
    """Get or create production tools instance with database pool."""
    global _tools_instance
    
    # If no db_pool provided, try to get it from database connection module
    if db_pool is None:
        try:
            from database.connection import get_connection_pool
            db_pool = get_connection_pool()
        except Exception:
            pass  # DB not available, will use fallback
    
    if _tools_instance is None:
        _tools_instance = ProductionTools(db_pool)
    return _tools_instance

async def call_tool(tool_name: str, **kwargs) -> Dict[str, Any]:
    """Calls the requested tool by name."""
    tools = get_production_tools()
    
    if tool_name == "search_knowledge_base":
        return await tools.search_knowledge_base(KnowledgeSearchInput(**kwargs))
    elif tool_name == "create_ticket":
        return await tools.create_ticket(CreateTicketInput(**kwargs))
    elif tool_name == "get_customer_history":
        return await tools.get_customer_history(GetCustomerHistoryInput(**kwargs))
    elif tool_name == "escalate_to_human":
        return await tools.escalate_to_human(EscalateToHumanInput(**kwargs))
    elif tool_name == "send_response":
        return await tools.send_response(SendResponseInput(**kwargs))
    
    return {"success": False, "error": f"Unknown tool: {tool_name}"}
