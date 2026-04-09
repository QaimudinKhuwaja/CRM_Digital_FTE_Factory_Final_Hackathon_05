"""
Kafka Event Bus
Handles all Kafka producer and consumer operations for the Customer Success FTE.
"""

import os
import json
import asyncio
import logging
from typing import Optional, Dict, Any, Callable
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# =============================================================================
# Kafka Configuration
# =============================================================================

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

# Topic Definitions
TOPIC_INCOMING_MESSAGES = "support_messages"        # All incoming customer messages
TOPIC_AGENT_RESPONSES = "agent_responses"           # Agent-generated responses
TOPIC_ESCALATIONS = "agent_escalations"             # Escalation events
TOPIC_METRICS = "agent_metrics"                     # Performance metrics

# =============================================================================
# Kafka Producer (Used by API endpoints to send messages to Kafka)
# =============================================================================

class KafkaEventBus:
    """
    Kafka-based event bus for async message processing.
    
    Flow:
    1. Channel endpoints (Web, Gmail, WhatsApp) publish messages to Kafka
    2. Message processor worker consumes messages from Kafka
    3. Agent processes message and generates response
    4. Response is published back to Kafka
    5. Channel handlers consume responses and send to customers
    """
    
    def __init__(self):
        self.producer: Optional[AIOKafkaProducer] = None
        self._started = False
    
    async def start(self):
        """Start the Kafka producer."""
        if self._started:
            logger.info("Kafka producer already started")
            return
        
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',  # Wait for all replicas to acknowledge
                retries=3,
                max_block_ms=5000
            )
            await self.producer.start()
            self._started = True
            logger.info(f"✅ Kafka producer started ({KAFKA_BOOTSTRAP_SERVERS})")
        except Exception as e:
            logger.warning(f"⚠️ Failed to start Kafka producer: {e}")
            logger.info("🔄 Will fallback to direct processing")
            self.producer = None
    
    async def stop(self):
        """Stop the Kafka producer."""
        if self.producer:
            await self.producer.stop()
            self._started = False
            logger.info("Kafka producer stopped")
    
    async def publish_message(self, message: Dict[str, Any], topic: str = TOPIC_INCOMING_MESSAGES):
        """
        Publish a message to Kafka topic.
        
        Args:
            message: Message dictionary to publish
            topic: Kafka topic name
        
        Returns:
            True if published successfully, False otherwise
        """
        if not self.producer:
            logger.warning("⚠️ Kafka producer not available, message not published")
            return False
        
        try:
            # Use ticket_id or customer_id as key for partitioning
            key = message.get('ticket_id') or message.get('customer_id') or 'default'
            
            await self.producer.send_and_wait(
                topic=topic,
                value=message,
                key=key
            )
            
            logger.info(f"📨 Published message to {topic} (key: {key})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to publish message to Kafka: {e}")
            return False
    
    async def publish_incoming_message(self, message: Dict[str, Any]) -> bool:
        """Publish incoming customer message to processing queue."""
        return await self.publish_message(message, TOPIC_INCOMING_MESSAGES)
    
    async def publish_agent_response(self, message: Dict[str, Any]) -> bool:
        """Publish agent response to response queue."""
        return await self.publish_message(message, TOPIC_AGENT_RESPONSES)
    
    async def publish_escalation(self, message: Dict[str, Any]) -> bool:
        """Publish escalation event."""
        return await self.publish_message(message, TOPIC_ESCALATIONS)
    
    async def publish_metric(self, message: Dict[str, Any]) -> bool:
        """Publish metric event."""
        return await self.publish_message(message, TOPIC_METRICS)


# =============================================================================
# Kafka Consumer (Used by Message Processor Worker)
# =============================================================================

class KafkaMessageProcessor:
    """
    Kafka consumer that processes incoming customer messages.
    
    Flow:
    1. Consumes messages from support_messages topic
    2. Processes message through AI agent
    3. Saves response to database
    4. Updates ticket status
    5. Publishes response to agent_responses topic
    """
    
    def __init__(self, process_message_callback: Callable):
        """
        Initialize message processor.
        
        Args:
            process_message_callback: Async function to process a message.
                Should accept message dict and return response dict.
        """
        self.consumer: Optional[AIOKafkaConsumer] = None
        self.process_callback = process_message_callback
        self._running = False
    
    async def start(self, topics: list = None):
        """
        Start the Kafka consumer.
        
        Args:
            topics: List of topics to consume from (default: support_messages)
        """
        if topics is None:
            topics = [TOPIC_INCOMING_MESSAGES]
        
        try:
            self.consumer = AIOKafkaConsumer(
                *topics,
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
                group_id='customer-success-fte-group',
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                max_poll_records=10,
                max_poll_interval_ms=300000  # 5 minutes
            )
            
            await self.consumer.start()
            self._running = True
            
            logger.info(f"✅ Kafka consumer started (topics: {', '.join(topics)})")
            logger.info(f"   Group ID: customer-success-fte-group")
            
            # Start processing loop
            asyncio.create_task(self._process_loop())
            
        except Exception as e:
            logger.error(f"❌ Failed to start Kafka consumer: {e}")
            raise
    
    async def stop(self):
        """Stop the Kafka consumer."""
        self._running = False
        if self.consumer:
            await self.consumer.stop()
            logger.info("Kafka consumer stopped")
    
    async def _process_loop(self):
        """Main processing loop - consumes and processes messages."""
        logger.info("🔄 Starting message processing loop...")
        
        while self._running:
            try:
                # Wait for messages (poll with timeout)
                messages = await self.consumer.getmany(timeout_ms=1000, max_records=10)
                
                for tp, records in messages.items():
                    for record in records:
                        logger.info(f"📥 Consumed message from {record.topic} "
                                  f"(partition: {record.partition}, offset: {record.offset})")
                        
                        # Process the message
                        await self._handle_message(record.value)
                        
            except asyncio.CancelledError:
                logger.info("Processing loop cancelled")
                break
            except Exception as e:
                logger.error(f"❌ Error in processing loop: {e}", exc_info=True)
                await asyncio.sleep(1)  # Brief pause before retrying
        
        logger.info("🛑 Message processing loop ended")
    
    async def _handle_message(self, message: Dict[str, Any]):
        """
        Handle a single message from Kafka.
        
        Args:
            message: Message dictionary from Kafka
        """
        try:
            logger.info(f"🤖 Processing message through AI agent...")
            logger.info(f"   Channel: {message.get('channel')}")
            logger.info(f"   Customer: {message.get('customer_email') or message.get('customer_phone')}")
            
            # Process through AI agent
            response = await self.process_callback(message)
            
            if response.get('success'):
                logger.info(f"✅ Agent processed successfully")
                logger.info(f"   Ticket ID: {response.get('ticket_id')}")
                logger.info(f"   Should Escalate: {response.get('should_escalate', False)}")
                
                # Publish response to agent_responses topic
                event_bus = get_kafka_event_bus()
                await event_bus.publish_agent_response(response)
            else:
                logger.error(f"❌ Agent processing failed: {response.get('error')}")
                
        except Exception as e:
            logger.error(f"❌ Failed to handle message: {e}", exc_info=True)


# =============================================================================
# Singleton Instance
# =============================================================================

_event_bus_instance: Optional[KafkaEventBus] = None

def get_kafka_event_bus() -> KafkaEventBus:
    """Get or create Kafka event bus instance."""
    global _event_bus_instance
    if _event_bus_instance is None:
        _event_bus_instance = KafkaEventBus()
    return _event_bus_instance


async def publish_to_kafka(message: Dict[str, Any], topic: str = TOPIC_INCOMING_MESSAGES) -> bool:
    """
    Convenience function to publish message to Kafka.
    
    Args:
        message: Message to publish
        topic: Topic name
    
    Returns:
        True if published, False otherwise
    """
    event_bus = get_kafka_event_bus()
    return await event_bus.publish_message(message, topic)


async def init_kafka_producer():
    """Initialize Kafka producer (called by API on startup)."""
    event_bus = get_kafka_event_bus()
    await event_bus.start()
    return event_bus


async def shutdown_kafka_producer():
    """Shutdown Kafka producer (called by API on shutdown)."""
    event_bus = get_kafka_event_bus()
    await event_bus.stop()
