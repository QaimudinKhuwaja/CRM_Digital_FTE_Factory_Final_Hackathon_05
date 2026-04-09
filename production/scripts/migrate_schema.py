"""
Complete Database Migration Script
Ensures all tables have ALL required columns as per schema.sql
"""

import os
import sys
import asyncio
import asyncpg
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def migrate_database():
    """Add ALL missing columns to existing tables."""
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("❌ DATABASE_URL not found in .env file")
        return
    
    print("="*60)
    print("🔄 Starting COMPREHENSIVE database migration...")
    print("="*60)
    
    try:
        # Connect to database
        conn = await asyncpg.connect(dsn=db_url)
        print("✅ Connected to database")
        
        # =====================================================================
        # 1. MESSAGES TABLE
        # =====================================================================
        print("\n📋 Checking messages table...")
        
        columns = await conn.fetch("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'messages'
            ORDER BY ordinal_position
        """)
        
        column_names = [row['column_name'] for row in columns]
        print(f"   Current columns: {', '.join(column_names)}")
        
        # Required columns for messages table
        required_columns = {
            'channel_message_id': 'VARCHAR(255)',
            'delivery_status': "VARCHAR(50) DEFAULT 'pending'",
            'sentiment_score': 'DECIMAL(3,2)',
            'tokens_used': 'INTEGER',
            'latency_ms': 'INTEGER',
            'tool_calls': "JSONB DEFAULT '[]'"
        }
        
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                print(f"   ➕ Adding {col_name} {col_type}...")
                await conn.execute(f"""
                    ALTER TABLE messages 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_type}
                """)
                print(f"   ✅ {col_name} added")
            else:
                print(f"   ✅ {col_name} already exists")
        
        # =====================================================================
        # 2. TICKETS TABLE
        # =====================================================================
        print("\n📋 Checking tickets table...")
        
        columns = await conn.fetch("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'tickets'
            ORDER BY ordinal_position
        """)
        
        column_names = [row['column_name'] for row in columns]
        print(f"   Current columns: {', '.join(column_names)}")
        
        # Required columns for tickets table
        required_columns = {
            'resolved_at': 'TIMESTAMP WITH TIME ZONE',
            'resolution_notes': 'TEXT',
            'escalation_reason': 'VARCHAR(100)',
            'assigned_to': 'VARCHAR(255)'
        }
        
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                print(f"   ➕ Adding {col_name} {col_type}...")
                await conn.execute(f"""
                    ALTER TABLE tickets 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_type}
                """)
                print(f"   ✅ {col_name} added")
            else:
                print(f"   ✅ {col_name} already exists")
        
        # =====================================================================
        # 3. CONVERSATIONS TABLE
        # =====================================================================
        print("\n📋 Checking conversations table...")
        
        columns = await conn.fetch("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'conversations'
            ORDER BY ordinal_position
        """)
        
        column_names = [row['column_name'] for row in columns]
        print(f"   Current columns: {', '.join(column_names)}")
        
        required_columns = {
            'sentiment_score': 'DECIMAL(3,2)',
            'resolution_type': 'VARCHAR(50)',
            'escalated_to': 'VARCHAR(255)',
            'metadata': "JSONB DEFAULT '{}'",
            'ended_at': 'TIMESTAMP WITH TIME ZONE'
        }
        
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                print(f"   ➕ Adding {col_name} {col_type}...")
                await conn.execute(f"""
                    ALTER TABLE conversations 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_type}
                """)
                print(f"   ✅ {col_name} added")
            else:
                print(f"   ✅ {col_name} already exists")
        
        # =====================================================================
        # 4. CUSTOMERS TABLE
        # =====================================================================
        print("\n📋 Checking customers table...")
        
        columns = await conn.fetch("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'customers'
            ORDER BY ordinal_position
        """)
        
        column_names = [row['column_name'] for row in columns]
        print(f"   Current columns: {', '.join(column_names)}")
        
        required_columns = {
            'metadata': "JSONB DEFAULT '{}'"
        }
        
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                print(f"   ➕ Adding {col_name} {col_type}...")
                await conn.execute(f"""
                    ALTER TABLE customers 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_type}
                """)
                print(f"   ✅ {col_name} added")
            else:
                print(f"   ✅ {col_name} already exists")
        
        # =====================================================================
        # 5. KNOWLEDGE_BASE TABLE
        # =====================================================================
        print("\n📋 Checking knowledge_base table...")
        
        columns = await conn.fetch("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'knowledge_base'
            ORDER BY ordinal_position
        """)
        
        column_names = [row['column_name'] for row in columns]
        print(f"   Current columns: {', '.join(column_names)}")
        
        required_columns = {
            'embedding': 'TEXT',
            'updated_at': 'TIMESTAMP WITH TIME ZONE DEFAULT NOW()'
        }
        
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                print(f"   ➕ Adding {col_name} {col_type}...")
                await conn.execute(f"""
                    ALTER TABLE knowledge_base 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_type}
                """)
                print(f"   ✅ {col_name} added")
            else:
                print(f"   ✅ {col_name} already exists")
        
        # =====================================================================
        # 6. ESCALATION_EVENTS TABLE (Create if not exists)
        # =====================================================================
        print("\n📋 Checking escalation_events table...")
        
        exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'escalation_events'
            )
        """)
        
        if not exists:
            print("   ➕ Creating escalation_events table...")
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS escalation_events (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
                    reason VARCHAR(100) NOT NULL,
                    urgency VARCHAR(20) NOT NULL,
                    assigned_to VARCHAR(255),
                    status VARCHAR(50) DEFAULT 'pending',
                    notes TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    resolved_at TIMESTAMP WITH TIME ZONE
                )
            """)
            print("   ✅ escalation_events table created")
        else:
            print("   ✅ escalation_events table already exists")
        
        # =====================================================================
        # 7. CUSTOMER_IDENTIFIERS TABLE (Create if not exists)
        # =====================================================================
        print("\n📋 Checking customer_identifiers table...")
        
        exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'customer_identifiers'
            )
        """)
        
        if not exists:
            print("   ➕ Creating customer_identifiers table...")
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS customer_identifiers (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
                    identifier_type VARCHAR(50) NOT NULL,
                    identifier_value VARCHAR(255) NOT NULL,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    UNIQUE(identifier_type, identifier_value)
                )
            """)
            print("   ✅ customer_identifiers table created")
        else:
            print("   ✅ customer_identifiers table already exists")
        
        # =====================================================================
        # 8. CREATE INDEXES
        # =====================================================================
        print("\n📊 Creating indexes...")
        
        indexes = [
            ("idx_messages_channel_message_id", "messages(channel_message_id)"),
            ("idx_messages_delivery_status", "messages(delivery_status)"),
            ("idx_messages_sentiment", "messages(sentiment_score)"),
            ("idx_tickets_escalation_reason", "tickets(escalation_reason)"),
            ("idx_tickets_resolved_at", "tickets(resolved_at)"),
            ("idx_conversations_sentiment", "conversations(sentiment_score)"),
        ]
        
        for idx_name, idx_def in indexes:
            await conn.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {idx_def}")
            print(f"   ✅ {idx_name} created")
        
        # =====================================================================
        # 9. SUMMARY
        # =====================================================================
        print("\n" + "="*60)
        print("✅ COMPREHENSIVE database migration completed successfully!")
        print("="*60)
        
        # Print final schema summary
        print("\n📊 Final Table Summary:")
        
        tables = ['customers', 'conversations', 'messages', 'tickets', 'knowledge_base']
        for table in tables:
            columns = await conn.fetch("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = $1
                ORDER BY ordinal_position
            """, table)
            
            if columns:
                col_list = ', '.join([row['column_name'] for row in columns])
                print(f"   📋 {table} ({len(columns)} columns): {col_list}")
        
        await conn.close()
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(migrate_database())
