"""
Customer Success FTE - Production Agent Package

Production agent implementation using Google Gemini API.
"""

from .customer_success_agent import CustomerSuccessAgent, get_customer_success_agent, process_customer_message
from .tools import (
    ProductionTools, 
    get_production_tools, 
    call_tool,
    KnowledgeSearchInput,
    CreateTicketInput,
    GetCustomerHistoryInput,
    EscalateToHumanInput,
    SendResponseInput
)

__all__ = [
    # Agent
    "CustomerSuccessAgent",
    "get_customer_success_agent",
    "process_customer_message",
    
    # Tools
    "ProductionTools",
    "get_production_tools",
    "call_tool",
    
    # Input schemas
    "KnowledgeSearchInput",
    "CreateTicketInput",
    "GetCustomerHistoryInput",
    "EscalateToHumanInput",
    "SendResponseInput",
]
