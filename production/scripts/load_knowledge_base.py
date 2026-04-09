"""
Load Knowledge Base from Product Documentation

This script loads the product docs into the knowledge base
so the AI agent can search and answer customer questions.
"""

import os
import sys
import json
import re
from typing import List, Dict

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Product docs file path
PRODUCT_DOCS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "context",
    "product-docs.md"
)

def parse_markdown_docs(filepath: str) -> List[Dict[str, str]]:
    """
    Parse markdown file into knowledge base entries.
    
    Returns list of dicts with: title, content, category, keywords
    """
    if not os.path.exists(filepath):
        print(f"❌ Product docs not found: {filepath}")
        return []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by major sections (## headers)
    sections = re.split(r'\n## ', content)
    
    entries = []
    
    for section in sections:
        if not section.strip():
            continue
        
        # Extract title (first line)
        lines = section.split('\n')
        title = lines[0].strip()
        
        # Rest is content
        section_content = '\n'.join(lines[1:]).strip()
        
        if not section_content:
            continue
        
        # Determine category from title
        category = determine_category(title)
        
        # Extract keywords from content
        keywords = extract_keywords(section_content)
        
        entries.append({
            "title": title,
            "content": section_content[:2000],  # Limit content length
            "category": category,
            "keywords": keywords
        })
    
    return entries

def determine_category(title: str) -> str:
    """Determine category from section title."""
    title_lower = title.lower()
    
    if 'auth' in title_lower or 'key' in title_lower or 'password' in title_lower:
        return 'authentication'
    elif 'test' in title_lower:
        return 'testing'
    elif 'monitor' in title_lower or 'alert' in title_lower:
        return 'monitoring'
    elif 'integrat' in title_lower or 'webhook' in title_lower:
        return 'integration'
    elif 'team' in title_lower or 'collaborat' in title_lower:
        return 'team'
    elif 'design' in title_lower or 'openapi' in title_lower:
        return 'api_design'
    elif 'troubleshoot' in title_lower or 'issue' in title_lower:
        return 'troubleshooting'
    elif 'getting' in title_lower or 'start' in title_lower or 'quick' in title_lower:
        return 'getting_started'
    else:
        return 'general'

def extract_keywords(content: str) -> List[str]:
    """Extract important keywords from content."""
    # Common words to exclude
    stop_words = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
        'ought', 'used', 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by',
        'from', 'as', 'into', 'through', 'during', 'before', 'after', 'above',
        'below', 'between', 'out', 'off', 'over', 'under', 'again', 'further',
        'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all',
        'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no',
        'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
        'just', 'because', 'but', 'and', 'or', 'if', 'while', 'that', 'this',
        'these', 'those', 'it', 'its', 'you', 'your', 'we', 'our', 'they',
        'their', 'what', 'which', 'who', 'whom', 'i', 'me', 'my', 'he', 'him',
        'his', 'she', 'her'
    }
    
    # Extract words (alphanumeric only)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
    
    # Filter stop words and get unique
    keywords = list(set(w for w in words if w not in stop_words))
    
    return keywords[:50]  # Limit to 50 keywords

def save_to_json(entries: List[Dict], output_path: str):
    """Save knowledge base entries to JSON file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved {len(entries)} entries to {output_path}")

def main():
    print("="*60)
    print("  Loading Knowledge Base from Product Documentation")
    print("="*60)
    print()
    
    # Parse product docs
    print(f"📖 Reading product docs from: {PRODUCT_DOCS_PATH}")
    entries = parse_markdown_docs(PRODUCT_DOCS_PATH)
    
    if not entries:
        print("❌ No entries found. Exiting.")
        return
    
    print(f"✅ Parsed {len(entries)} knowledge base entries")
    print()
    
    # Show entries
    print("Knowledge Base Entries:")
    print("-" * 60)
    for i, entry in enumerate(entries, 1):
        print(f"{i}. {entry['title']}")
        print(f"   Category: {entry['category']}")
        print(f"   Keywords: {len(entry['keywords'])}")
        print(f"   Content: {len(entry['content'])} chars")
        print()
    
    # Save to JSON
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "knowledge_base.json"
    )
    
    # Create data directory if not exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    save_to_json(entries, output_path)
    
    print()
    print("="*60)
    print("  Knowledge Base Loaded Successfully!")
    print("="*60)
    print()
    print("Next steps:")
    print("1. The agent can now search these entries")
    print("2. Test by submitting a support request")
    print("3. The AI will find relevant info and answer")

if __name__ == "__main__":
    main()
