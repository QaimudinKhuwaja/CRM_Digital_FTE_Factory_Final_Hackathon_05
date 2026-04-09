-- =============================================================================
-- Customer Success FTE - CRM Database Schema
-- =============================================================================
-- This PostgreSQL schema serves as the complete CRM system for:
-- - Customer tracking (unified across all channels)
-- - Conversation and message history
-- - Support ticket lifecycle management
-- - Knowledge base with vector search
-- - Performance metrics and reporting
-- =============================================================================

-- Enable pgvector extension for semantic search
-- Note: Commented out to allow setup without pgvector installation.
-- We use TEXT for embedding and rely on Full Text Search for now.
-- CREATE EXTENSION IF NOT EXISTS vector;

-- =============================================================================
-- Core Tables
-- =============================================================================

-- Customers table (unified across channels)
CREATE TABLE IF NOT EXISTS customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(50),
    name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);

-- Customer identifiers (for cross-channel matching)
CREATE TABLE IF NOT EXISTS customer_identifiers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
    identifier_type VARCHAR(50) NOT NULL,  -- 'email', 'phone', 'whatsapp'
    identifier_value VARCHAR(255) NOT NULL,
    verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(identifier_type, identifier_value)
);

-- Conversations table
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
    initial_channel VARCHAR(50) NOT NULL,  -- 'email', 'whatsapp', 'web_form'
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ended_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'active',  -- 'active', 'resolved', 'escalated'
    sentiment_score DECIMAL(3,2),
    resolution_type VARCHAR(50),
    escalated_to VARCHAR(255),
    metadata JSONB DEFAULT '{}'
);

-- Messages table (with channel tracking)
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    channel VARCHAR(50) NOT NULL,  -- 'email', 'whatsapp', 'web_form'
    direction VARCHAR(20) NOT NULL,  -- 'inbound', 'outbound'
    role VARCHAR(20) NOT NULL,  -- 'customer', 'agent', 'system'
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    tokens_used INTEGER,
    latency_ms INTEGER,
    tool_calls JSONB DEFAULT '[]',
    channel_message_id VARCHAR(255),  -- External ID (Gmail message ID, Twilio SID)
    delivery_status VARCHAR(50) DEFAULT 'pending',  -- 'pending', 'sent', 'delivered', 'failed'
    sentiment_score DECIMAL(3,2)
);

-- Tickets table
CREATE TABLE IF NOT EXISTS tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
    source_channel VARCHAR(50) NOT NULL,
    category VARCHAR(100),
    priority VARCHAR(20) DEFAULT 'medium',  -- 'low', 'medium', 'high', 'urgent', 'critical'
    status VARCHAR(50) DEFAULT 'open',  -- 'open', 'processing', 'escalated', 'resolved', 'closed'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolution_notes TEXT,
    escalation_reason VARCHAR(100),
    assigned_to VARCHAR(255)
);

-- Knowledge base entries (with vector embeddings for semantic search)
CREATE TABLE IF NOT EXISTS knowledge_base (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(100),
    embedding TEXT,  -- Changed to TEXT to support setup without pgvector
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Channel configurations
CREATE TABLE IF NOT EXISTS channel_configs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    channel VARCHAR(50) UNIQUE NOT NULL,  -- 'email', 'whatsapp', 'web_form'
    enabled BOOLEAN DEFAULT TRUE,
    config JSONB NOT NULL,  -- API keys, webhook URLs, etc.
    response_template TEXT,
    max_response_length INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent performance metrics
CREATE TABLE IF NOT EXISTS agent_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10,4) NOT NULL,
    channel VARCHAR(50),  -- Optional: channel-specific metrics
    dimensions JSONB DEFAULT '{}',
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Escalation events
CREATE TABLE IF NOT EXISTS escalation_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
    reason VARCHAR(100) NOT NULL,
    urgency VARCHAR(20) NOT NULL,  -- 'normal', 'high', 'urgent', 'critical'
    assigned_to VARCHAR(255),
    status VARCHAR(50) DEFAULT 'pending',  -- 'pending', 'accepted', 'resolved'
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- =============================================================================
-- Indexes for Performance
-- =============================================================================

-- Customer indexes
CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
CREATE INDEX IF NOT EXISTS idx_customers_created_at ON customers(created_at);

-- Customer identifiers indexes
CREATE INDEX IF NOT EXISTS idx_customer_identifiers_value ON customer_identifiers(identifier_value);
CREATE INDEX IF NOT EXISTS idx_customer_identifiers_customer ON customer_identifiers(customer_id);

-- Conversation indexes
CREATE INDEX IF NOT EXISTS idx_conversations_customer ON conversations(customer_id);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conversations_channel ON conversations(initial_channel);
CREATE INDEX IF NOT EXISTS idx_conversations_started_at ON conversations(started_at);

-- Message indexes
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_channel ON messages(channel);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_channel_message_id ON messages(channel_message_id);

-- Ticket indexes
CREATE INDEX IF NOT EXISTS idx_tickets_customer ON tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_channel ON tickets(source_channel);
CREATE INDEX IF NOT EXISTS idx_tickets_created_at ON tickets(created_at);
CREATE INDEX IF NOT EXISTS idx_tickets_category ON tickets(category);

-- Knowledge base indexes
-- Note: Using regular index since embedding is TEXT (not vector type)
-- For production with pgvector, change embedding column to VECTOR(1536) and uncomment below:
-- CREATE INDEX IF NOT EXISTS idx_knowledge_embedding ON knowledge_base
--     USING ivfflat (embedding vector_cosine_ops)
--     WITH (lists = 100);
CREATE INDEX IF NOT EXISTS idx_knowledge_category ON knowledge_base(category);
CREATE INDEX IF NOT EXISTS idx_knowledge_title ON knowledge_base(title);

-- Metrics indexes
CREATE INDEX IF NOT EXISTS idx_metrics_name ON agent_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_metrics_recorded_at ON agent_metrics(recorded_at);

-- Escalation indexes
CREATE INDEX IF NOT EXISTS idx_escalations_ticket ON escalation_events(ticket_id);
CREATE INDEX IF NOT EXISTS idx_escalations_status ON escalation_events(status);
CREATE INDEX IF NOT EXISTS idx_escalations_created_at ON escalation_events(created_at);

-- =============================================================================
-- Initial Data
-- =============================================================================

-- Insert default channel configurations
INSERT INTO channel_configs (channel, enabled, config, max_response_length) VALUES
    ('email', TRUE, '{"smtp_host": "smtp.gmail.com", "smtp_port": 587}'::jsonb, 2000),
    ('whatsapp', TRUE, '{"twilio_sandbox": true}'::jsonb, 1600),
    ('web_form', TRUE, '{"max_file_size_mb": 10}'::jsonb, 1000)
ON CONFLICT (channel) DO NOTHING;

-- =============================================================================
-- Helper Functions
-- =============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-update updated_at on knowledge_base
CREATE TRIGGER update_knowledge_base_updated_at
    BEFORE UPDATE ON knowledge_base
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to generate embedding for knowledge base entries
-- Note: In production, call OpenAI API to generate embeddings
CREATE OR REPLACE FUNCTION generate_embedding(text_content TEXT)
RETURNS VECTOR(1536) AS $$
BEGIN
    -- Placeholder: In production, call OpenAI embeddings API
    -- SELECT embedding FROM openai_embeddings WHERE text = text_content;
    RETURN NULL;  -- Placeholder
END;
$$ LANGUAGE plpgsql;

-- =============================================================================
-- Views for Reporting
-- =============================================================================

-- Customer conversation summary view
CREATE OR REPLACE VIEW customer_summary AS
SELECT 
    c.id,
    c.email,
    c.phone,
    c.name,
    c.created_at,
    COUNT(DISTINCT conv.id) as total_conversations,
    COUNT(DISTINCT t.id) as total_tickets,
    COUNT(DISTINCT t.id) FILTER (WHERE t.status = 'resolved') as resolved_tickets,
    COUNT(DISTINCT t.id) FILTER (WHERE t.status = 'escalated') as escalated_tickets,
    AVG(conv.sentiment_score) as avg_sentiment
FROM customers c
LEFT JOIN conversations conv ON conv.customer_id = c.id
LEFT JOIN tickets t ON t.customer_id = c.id
GROUP BY c.id, c.email, c.phone, c.name, c.created_at;

-- Ticket metrics view
CREATE OR REPLACE VIEW ticket_metrics AS
SELECT
    DATE_TRUNC('day', created_at) as date,
    source_channel,
    category,
    COUNT(*) as total_tickets,
    COUNT(*) FILTER (WHERE status = 'resolved') as resolved,
    COUNT(*) FILTER (WHERE status = 'escalated') as escalated,
    AVG(EXTRACT(EPOCH FROM (resolved_at - created_at))) as avg_resolution_time_seconds
FROM tickets
GROUP BY DATE_TRUNC('day', created_at), source_channel, category;

-- Channel performance view
CREATE OR REPLACE VIEW channel_performance AS
SELECT
    m.channel,
    DATE_TRUNC('hour', m.created_at) as hour,
    COUNT(*) as message_count,
    AVG(m.latency_ms) as avg_latency_ms,
    AVG(m.sentiment_score) as avg_sentiment
FROM messages m
GROUP BY m.channel, DATE_TRUNC('hour', m.created_at);

-- =============================================================================
-- End of Schema
-- =============================================================================
