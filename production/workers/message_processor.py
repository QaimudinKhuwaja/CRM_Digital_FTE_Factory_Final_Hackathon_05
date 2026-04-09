"""
Customer Success FTE - Message Processor Worker

Kafka consumer that processes incoming customer messages.
This is the main worker that:
1. Consumes messages from Kafka topic (support_messages)
2. Processes message through AI agent
3. Saves response to database
4. Updates ticket status
5. Publishes response to agent_responses topic
"""

import os
import sys
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any

# Add production folder to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from dotenv import load_dotenv
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =============================================================================
# Import Database and Agent
# =============================================================================

try:
    from database.connection import (
        create_connection_pool,
        close_connection_pool,
        get_connection_pool,
        get_or_create_customer,
        create_conversation,
        init_database_schema,
        load_knowledge_base_entries
    )
    DB_AVAILABLE = True
    logger.info("✅ Database module loaded")
except Exception as e:
    logger.error(f"❌ Database module not available: {e}")
    DB_AVAILABLE = False

try:
    from agent.customer_success_agent import process_customer_message
    AGENT_AVAILABLE = True
    logger.info("✅ AI Agent loaded")
except Exception as e:
    logger.error(f"❌ AI Agent not available: {e}")
    AGENT_AVAILABLE = False

try:
    from workers.kafka_event_bus import (
        KafkaMessageProcessor,
        get_kafka_event_bus,
        init_kafka_producer,
        shutdown_kafka_producer,
        TOPIC_INCOMING_MESSAGES
    )
    KAFKA_AVAILABLE = True
    logger.info("✅ Kafka modules loaded")
except Exception as e:
    logger.error(f"❌ Kafka modules not available: {e}")
    KAFKA_AVAILABLE = False

# =============================================================================
# Database Helper Functions
# =============================================================================

async def save_message_to_db(
    conversation_id: str,
    channel: str,
    direction: str,
    role: str,
    content: str,
    channel_message_id: str = None,
    sentiment_score: float = None
) -> str:
    """Save message to PostgreSQL database."""
    pool = get_connection_pool()
    if not pool:
        logger.warning("⚠️ Database pool not available")
        return None
    
    async with pool.acquire() as conn:
        message_id = await conn.fetchval(
            """
            INSERT INTO messages (conversation_id, channel, direction, role, content, created_at, channel_message_id, sentiment_score)
            VALUES ($1, $2, $3, $4, $5, NOW(), $6, $7)
            RETURNING id
            """,
            conversation_id, channel, direction, role, content, channel_message_id, sentiment_score
        )
        return str(message_id)


async def update_ticket_status(ticket_id: str, status: str, resolution_notes: str = None) -> bool:
    """Update ticket status in database."""
    pool = get_connection_pool()
    if not pool:
        return False
    
    async with pool.acquire() as conn:
        if status == "resolved":
            await conn.execute(
                """
                UPDATE tickets
                SET status = $1, resolved_at = NOW(), resolution_notes = $2
                WHERE id = $3
                """,
                status, resolution_notes, ticket_id
            )
        else:
            await conn.execute(
                """
                UPDATE tickets
                SET status = $1, escalation_reason = $2
                WHERE id = $3
                """,
                status, resolution_notes, ticket_id
            )
        return True


async def update_conversation_status(conversation_id: str, status: str, sentiment_score: float = None) -> bool:
    """Update conversation status in database."""
    pool = get_connection_pool()
    if not pool:
        return False
    
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE conversations
            SET status = $1, sentiment_score = $2
            WHERE id = $3
            """,
            status, sentiment_score, conversation_id
        )
        return True


# =============================================================================
# Message Processing Callback
# =============================================================================

async def process_message_callback(message: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process a message from Kafka through the AI agent.
    This is the callback used by KafkaMessageProcessor.
    """
    try:
        logger.info("="*60)
        logger.info("🤖 Processing message from Kafka...")
        logger.info(f"   Channel: {message.get('channel')}")
        logger.info(f"   Customer: {message.get('customer_email') or message.get('customer_phone')}")
        logger.info(f"   Ticket ID: {message.get('ticket_id')}")
        logger.info(f"   Conversation ID: {message.get('conversation_id')}")
        
        # Process through AI Agent
        agent_result = await process_customer_message(message)
        
        if not agent_result.get('success'):
            logger.error(f"❌ Agent processing failed: {agent_result.get('error')}")
            return agent_result
        
        # Extract results
        ticket_id = agent_result.get('ticket_id')
        response = agent_result.get('response')
        should_escalate = agent_result.get('should_escalate', False)
        sentiment = agent_result.get('sentiment')
        conversation_id = message.get('conversation_id')
        channel = message.get('channel', 'web_form')
        
        logger.info(f"✅ Agent generated response")
        logger.info(f"   Response length: {len(response) if response else 0} chars")
        logger.info(f"   Should escalate: {should_escalate}")
        
        # Save agent response to database
        if conversation_id:
            await save_message_to_db(
                conversation_id=conversation_id,
                channel=channel,
                direction='outbound',
                role='agent',
                content=response,
                sentiment_score=sentiment.get('score') if sentiment else None
            )
            logger.info(f"💾 Agent response saved to database")
        
        # Update ticket status
        if ticket_id:
            if should_escalate:
                await update_ticket_status(
                    ticket_id=ticket_id,
                    status='escalated',
                    resolution_notes=agent_result.get('escalation_reason')
                )
                if conversation_id:
                    await update_conversation_status(
                        conversation_id=conversation_id,
                        status='escalated',
                        sentiment_score=sentiment.get('score') if sentiment else None
                    )
            else:
                await update_ticket_status(
                    ticket_id=ticket_id,
                    status='resolved',
                    resolution_notes='Resolved by AI agent'
                )
                if conversation_id:
                    await update_conversation_status(
                        conversation_id=conversation_id,
                        status='resolved',
                        sentiment_score=sentiment.get('score') if sentiment else None
                    )
            
            logger.info(f"🎫 Ticket {ticket_id} status updated to {'escalated' if should_escalate else 'resolved'}")
        
        logger.info("="*60)
        return agent_result
        
    except Exception as e:
        logger.error(f"❌ Error in message processing callback: {e}", exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }


# =============================================================================
# Main Worker
# =============================================================================

async def run_kafka_worker():
    """
    Run the Kafka message processor worker.
    This connects to Kafka and processes messages continuously.
    """
    logger.info("="*60)
    logger.info("🚀 Customer Success FTE - Message Processor Worker")
    logger.info("="*60)
    
    # 1. Initialize database
    if DB_AVAILABLE:
        try:
            logger.info("🔌 Connecting to database...")
            await create_connection_pool()
            pool = get_connection_pool()
            if pool:
                logger.info("✅ Database connected")
            else:
                logger.error("❌ Failed to connect to database")
        except Exception as e:
            logger.error(f"❌ Database connection error: {e}")
    else:
        logger.error("❌ Database module not available")
        return
    
    # 2. Initialize Kafka
    if KAFKA_AVAILABLE:
        try:
            logger.info("🔌 Connecting to Kafka...")
            await init_kafka_producer()
            
            # Create message processor
            processor = KafkaMessageProcessor(
                process_message_callback=process_message_callback
            )
            
            # Start consumer
            await processor.start([TOPIC_INCOMING_MESSAGES])
            
            logger.info("✅ Kafka worker started successfully")
            logger.info("   Waiting for messages...")
            
            # Keep running until cancelled
            try:
                while True:
                    await asyncio.sleep(1)
            except asyncio.CancelledError:
                logger.info("🛑 Worker cancelled")
                await processor.stop()
                
        except Exception as e:
            logger.error(f"❌ Failed to start Kafka worker: {e}")
            logger.info("⚠️ Worker will exit - check Kafka connection")
            raise
    else:
        logger.error("❌ Kafka modules not available")
        return
    
    # Cleanup on shutdown
    logger.info("🔌 Shutting down...")
    await shutdown_kafka_producer()
    if DB_AVAILABLE:
        await close_connection_pool()
    logger.info("✅ Worker shutdown complete")


async def main():
    """Main entry point for the worker."""
    try:
        await run_kafka_worker()
    except KeyboardInterrupt:
        logger.info("🛑 Worker interrupted by user")
    except Exception as e:
        logger.error(f"❌ Worker failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
