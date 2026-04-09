"""
Script to load Knowledge Base entries into PostgreSQL.
Run this once to populate the database.
"""

import os
import json
import asyncio
import asyncpg
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def main():
    # Database connection details
    # Try to get full URL first, otherwise build it
    db_url = os.getenv("DATABASE_URL")
    
    # Define defaults for components if needed
    user = os.getenv("POSTGRES_USER", "fte_user")
    password = os.environ.get("POSTGRES_PASSWORD")
    if not password:
        raise ValueError("POSTGRES_PASSWORD environment variable must be set")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    database = os.getenv("POSTGRES_DB", "fte_db")

    if not db_url:
        db_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"

    print(f"🔌 Connecting to database at {host}:{port}/{database}...")
    
    try:
        conn = await asyncpg.connect(db_url)
        print("✅ Connected successfully.")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return

    # Load JSON file
    json_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
        "data", 
        "knowledge_base.json"
    )
    
    if not os.path.exists(json_path):
        print(f"❌ knowledge_base.json not found at {json_path}.")
        print("Please ensure you have run the knowledge base generation script first.")
        await conn.close()
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        entries = json.load(f)

    print(f"📖 Loaded {len(entries)} entries from JSON file.")
    
    # Insert into DB
    count = 0
    for entry in entries:
        title = entry.get('title', '')
        content = entry.get('content', '')
        category = entry.get('category', 'general')
        keywords = entry.get('keywords', [])
        
        # Convert keywords list to a format we can store or use
        keywords_str = ', '.join(keywords)

        try:
            # We use NULL for embedding for now to avoid API quota usage
            # We rely on Postgres Full Text Search instead
            await conn.execute("""
                INSERT INTO knowledge_base (title, content, category, embedding)
                VALUES ($1, $2, $3, NULL)
                ON CONFLICT DO NOTHING
            """, title, content, category)
            count += 1
        except Exception as e:
            print(f"⚠️ Failed to insert '{title}': {e}")

    print(f"✅ Successfully inserted/updated {count} entries into PostgreSQL.")
    await conn.close()
    print("🔌 Connection closed.")

if __name__ == "__main__":
    asyncio.run(main())
