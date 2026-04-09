"""
Customer Success FTE - Database Package

PostgreSQL database connection and utilities.
"""

from .connection import (
    create_connection_pool,
    close_connection_pool,
    get_connection_pool,
    get_db_connection,
    init_database_schema,
    load_knowledge_base_entries,
    get_customer_by_identifier,
    create_customer,
    get_or_create_customer,
    create_conversation,
    create_ticket_db
)

__all__ = [
    "create_connection_pool",
    "close_connection_pool",
    "get_connection_pool",
    "get_db_connection",
    "init_database_schema",
    "load_knowledge_base_entries",
    "get_customer_by_identifier",
    "create_customer",
    "get_or_create_customer",
    "create_conversation",
    "create_ticket_db",
]
