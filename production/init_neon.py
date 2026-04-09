"""
Neon Database Initialization Script
1. Connects to Neon
2. Creates all tables from schema.sql
3. Loads knowledge_base.json
"""

import os
import sys
import json
import asyncio
import asyncpg
from dotenv import load_dotenv

# Load env vars
load_dotenv()

async def main():
    # 1. Get Neon URL
    db_url = os.getenv("DATABASE_URL")
    if not db_url or "localhost" in db_url:
        print("❌ ERROR: Please set your Neon DATABASE_URL in the .env file!")
        return

    print(f"🔌 Connecting to Neon DB...")
    try:
        conn = await asyncpg.connect(db_url)
        print("✅ Connected to Neon successfully.")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return

    try:
        # 2. Create Tables
        schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "schema.sql")
        if os.path.exists(schema_path):
            print("📂 Creating tables from schema.sql...")
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            
            # Neon handles vector extension usually, but safe to comment out if causing issues
            # We rely on standard text search anyway for this fix.
            schema_sql = schema_sql.replace("CREATE EXTENSION IF NOT EXISTS vector;", "-- vector extension skipped")
            
            await conn.execute(schema_sql)
            print("✅ Tables created successfully.")
        else:
            print("⚠️ schema.sql not found. Assuming tables exist.")

        # 3. Load Knowledge Base Data
        json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "knowledge_base.json")
        if os.path.exists(json_path):
            print("📖 Loading knowledge base data...")
            with open(json_path, 'r') as f:
                entries = json.load(f)
            
            count = 0
            for entry in entries:
                title = entry.get('title', '')
                content = entry.get('content', '')
                category = entry.get('category', 'general')
                
                try:
                    await conn.execute("""
                        INSERT INTO knowledge_base (title, content, category, embedding)
                        VALUES ($1, $2, $3, NULL)
                        ON CONFLICT DO NOTHING
                    """, title, content, category)
                    count += 1
                except Exception as e:
                    print(f"⚠️ Error inserting '{title}': {e}")
            
            print(f"✅ Loaded {count} entries into Neon knowledge_base.")
        else:
            print("⚠️ knowledge_base.json not found.")

    except Exception as e:
        print(f"❌ Error during initialization: {e}")
    finally:
        await conn.close()
        print("🔌 Connection closed.")

if __name__ == "__main__":
    asyncio.run(main())
