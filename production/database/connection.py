"""
Customer Success FTE - Database Connection Module

Async PostgreSQL connection pool management.
"""

import os
import asyncpg
import logging
from typing import Optional
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

# Global connection pool
_db_pool: Optional[asyncpg.Pool] = None


async def create_connection_pool() -> asyncpg.Pool:
    """
    Create async PostgreSQL connection pool.
    
    Returns:
        asyncpg.Pool: Connection pool instance
    """
    global _db_pool
    
    if _db_pool is not None:
        logger.info("Using existing database connection pool")
        return _db_pool
    
    # Get connection parameters from environment
    db_url = os.getenv("DATABASE_URL")
    
    if db_url:
        # Use full URL
        _db_pool = await asyncpg.create_pool(
            dsn=db_url,
            min_size=5,
            max_size=20,
            command_timeout=60
        )
        logger.info("Created database connection pool using DATABASE_URL")
    else:
        # Build URL from components
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = os.getenv("POSTGRES_PORT", "5432")
        database = os.getenv("POSTGRES_DB", "fte_db")
        user = os.getenv("POSTGRES_USER", "fte_user")
        password = os.environ.get("POSTGRES_PASSWORD")
        if not password:
            raise ValueError("POSTGRES_PASSWORD environment variable must be set")
        
        _db_pool = await asyncpg.create_pool(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            min_size=5,
            max_size=20,
            command_timeout=60
        )
        logger.info(f"Created database connection pool to {host}:{port}/{database}")
    
    # Test connection
    try:
        async with _db_pool.acquire() as conn:
            result = await conn.fetchval("SELECT 1")
            if result == 1:
                logger.info("Database connection test successful")
            else:
                logger.error("Database connection test failed")
    except Exception as e:
        logger.error(f"Database connection test error: {e}")
        raise
    
    return _db_pool


async def close_connection_pool():
    """Close the database connection pool."""
    global _db_pool
    
    if _db_pool:
        await _db_pool.close()
        logger.info("Database connection pool closed")
        _db_pool = None


def get_connection_pool() -> Optional[asyncpg.Pool]:
    """Get the current connection pool."""
    return _db_pool


@asynccontextmanager
async def get_db_connection():
    """
    Get a database connection from the pool.
    
    Usage:
        async with get_db_connection() as conn:
            results = await conn.fetch("SELECT * FROM table")
    
    Yields:
        asyncpg.Connection: Database connection
    """
    if _db_pool is None:
        raise RuntimeError("Database connection pool not initialized. Call create_connection_pool() first.")
    
    conn = await _db_pool.acquire()
    try:
        yield conn
    finally:
        await _db_pool.release(conn)


async def init_database_schema():
    """
    Initialize database schema from schema.sql file.
    
    This should be called once on first deployment.
    """
    schema_file = os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql")
    
    if not os.path.exists(schema_file):
        logger.error(f"Schema file not found: {schema_file}")
        return
    
    with open(schema_file, "r") as f:
        schema_sql = f.read()
    
    async with get_db_connection() as conn:
        try:
            await conn.execute(schema_sql)
            logger.info("Database schema initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing schema: {e}")
            raise


async def load_knowledge_base_entries():
    """
    Load knowledge base entries from product docs.
    
    This populates the knowledge_base table with product documentation.
    """
    docs_file = os.path.join(os.path.dirname(__file__), "..", "..", "context", "product-docs.md")
    
    if not os.path.exists(docs_file):
        logger.warning(f"Product docs file not found: {docs_file}")
        return
    
    with open(docs_file, "r") as f:
        content = f.read()
    
    # Parse the markdown file into sections
    # This is a simplified parser - in production, use proper markdown parsing
    sections = content.split("## ")[1:]  # Split by section headers
    
    async with get_db_connection() as conn:
        for section in sections:
            lines = section.split("\n")
            title = lines[0].strip()
            
            # Find category from table of contents or default to "general"
            category = "general"
            if "Authentication" in title:
                category = "authentication"
            elif "Testing" in title:
                category = "testing"
            elif "Monitoring" in title:
                category = "monitoring"
            elif "Integration" in title:
                category = "integration"
            elif "Team" in title:
                category = "team"
            
            content_text = "\n".join(lines[1:])
            
            # Check if entry already exists
            exists = await conn.fetchval(
                "SELECT 1 FROM knowledge_base WHERE title = $1",
                title
            )
            
            if not exists:
                # Insert new entry with zero vector (placeholder for embedding)
                zero_vector = "[0]" * 1536
                await conn.execute(
                    """
                    INSERT INTO knowledge_base (title, content, category, embedding, created_at, updated_at)
                    VALUES ($1, $2, $3, $4::vector, NOW(), NOW())
                    """,
                    title, content_text, category, zero_vector
                )
                logger.info(f"Loaded knowledge base entry: {title}")
    
    logger.info("Knowledge base entries loaded successfully")


# =============================================================================
# Database Query Helpers
# =============================================================================

async def get_customer_by_identifier(identifier: str) -> Optional[dict]:
    """Get customer by email or phone."""
    async with get_db_connection() as conn:
        if "@" in identifier:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE email = $1",
                identifier.lower()
            )
        else:
            row = await conn.fetchrow(
                "SELECT * FROM customers WHERE phone = $1",
                identifier
            )
        
        return dict(row) if row else None


async def create_customer(email: Optional[str] = None, phone: Optional[str] = None, 
                         name: Optional[str] = None) -> dict:
    """Create a new customer."""
    async with get_db_connection() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO customers (email, phone, name, created_at)
            VALUES ($1, $2, $3, NOW())
            RETURNING *
            """,
            email, phone, name
        )
        return dict(row)


async def get_or_create_customer(identifier: str, name: Optional[str] = None) -> dict:
    """Get existing customer or create new one."""
    customer = await get_customer_by_identifier(identifier)
    
    if customer:
        return customer
    
    email = identifier if "@" in identifier else None
    phone = identifier if "@" not in identifier else None
    
    return await create_customer(email=email, phone=phone, name=name)


async def create_conversation(customer_id: str, channel: str) -> str:
    """Create a new conversation."""
    async with get_db_connection() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO conversations (customer_id, initial_channel, status, started_at)
            VALUES ($1, $2, 'active', NOW())
            RETURNING id
            """,
            customer_id, channel
        )
        return str(row["id"])


async def create_ticket_db(conversation_id: str, customer_id: str, channel: str,
                          category: str, priority: str, subject: str, 
                          description: str) -> str:
    """Create a new ticket."""
    async with get_db_connection() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO tickets (
                conversation_id, customer_id, source_channel, 
                category, priority, status, created_at
            )
            VALUES ($1, $2, $3, $4, $5, 'open', NOW())
            RETURNING id
            """,
            conversation_id, customer_id, channel, category, priority
        )
        
        # Add initial message
        await conn.execute(
            """
            INSERT INTO messages (conversation_id, channel, direction, role, content, created_at)
            VALUES ($1, $2, 'inbound', 'customer', $3, NOW())
            """,
            conversation_id, channel, f"{subject}: {description}" if subject else description
        )
        
        return str(row["id"])
