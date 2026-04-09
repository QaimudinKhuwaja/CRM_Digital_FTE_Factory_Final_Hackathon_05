"""
Knowledge Base Search Module

Searches product documentation for relevant information to answer customer questions.
Uses keyword-based search with relevance scoring (prototype - will be replaced with 
vector search in production).
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
import re


@dataclass
class SearchResult:
    """
    A search result from the knowledge base.
    
    Attributes:
        title: Title of the matching document section
        content: Matching content snippet
        category: Category of the document
        relevance_score: Score indicating relevance (0-1)
        source: Source document/section identifier
    """
    title: str
    content: str
    category: str
    relevance_score: float
    source: str


@dataclass
class SearchResponse:
    """
    Response from knowledge base search.
    
    Attributes:
        query: Original search query
        results: List of search results
        found: Whether relevant results were found
        summary: Brief summary of findings
    """
    query: str
    results: List[SearchResult]
    found: bool
    summary: str


class KnowledgeBaseSearch:
    """
    Searches product documentation for relevant information.
    
    This is a prototype implementation using keyword matching.
    Production will use vector embeddings with pgvector.
    """
    
    def __init__(self, product_docs_path: Optional[str] = None):
        """
        Initialize the knowledge base search.
        
        Args:
            product_docs_path: Path to product documentation file
        """
        self.product_docs_path = product_docs_path
        self.knowledge_base = self._load_knowledge_base()
    
    def _load_knowledge_base(self) -> Dict[str, Any]:
        """
        Load knowledge base from product documentation.
        
        For prototype, we use a pre-defined set of knowledge entries
        based on the product-docs.md file.
        """
        # This is a simplified knowledge base for the prototype
        # In production, this would be loaded from PostgreSQL with vector embeddings
        return {
            "authentication": {
                "title": "API Authentication",
                "content": """
All APIFlow API requests require an API key for authentication.

How to Get Your API Key:
1. Log in to your APIFlow dashboard
2. Navigate to Settings → API Keys
3. Click "Generate New Key"
4. Copy and securely store your key (shown only once)

Using Your API Key:
Include it in the X-API-Key header:
curl -H "X-API-Key: your_api_key_here" https://api.techcorp-api.com/v1/projects

API Key Best Practices:
- Store keys in environment variables
- Rotate keys every 90 days
- Use different keys for development and production
- Never commit keys to version control
- Never share keys via email or chat

Resetting Your API Key:
If your API key is compromised, go to Settings → API Keys, 
click "Revoke" on the compromised key, and generate a new one.
                """,
                "keywords": ["api key", "authentication", "authorize", "x-api-key", "login", "credential"],
                "category": "authentication"
            },
            "password_reset": {
                "title": "Password Reset",
                "content": """
To reset your password:
1. Go to https://techcorp-api.com/reset-password
2. Enter your email address
3. Check your email for the reset link
4. Click the link and set a new password

The reset link expires after 24 hours for security.

If you don't receive the email:
- Check your spam folder
- Verify you're using the correct email address
- Contact support if the issue persists
                """,
                "keywords": ["password", "reset", "forgot password", "change password", "login issue"],
                "category": "account"
            },
            "test_timeout": {
                "title": "Configuring Test Timeouts",
                "content": """
If your API endpoints take longer than the default 30 seconds to respond, 
you can increase the timeout setting.

To configure timeout:
1. Open your test collection
2. Go to Settings → Timeout
3. Set timeout value (max: 300 seconds)
4. Save changes

You can also set timeout per test:
- Click on the test
- Go to Advanced Settings
- Set custom timeout value

Best Practices:
- Keep timeouts as low as possible for faster test runs
- Use 60-120 seconds for most APIs
- Only use 300 seconds for very slow operations
                """,
                "keywords": ["timeout", "timing out", "slow", "takes long", "30s", "30 seconds"],
                "category": "testing"
            },
            "openapi_import": {
                "title": "Importing OpenAPI Specifications",
                "content": """
APIFlow supports importing OpenAPI/Swagger specifications.

Supported Formats:
- OpenAPI 2.0 (Swagger)
- OpenAPI 3.0
- OpenAPI 3.1
- JSON or YAML format

How to Import:
1. Click "Import" in your project
2. Select "OpenAPI/Swagger"
3. Upload file or paste URL
4. Review and confirm import

File Size Limits:
- Starter plan: 5MB max
- Professional plan: 10MB max
- Enterprise: Contact support for larger files

If Import Fails:
1. Validate your spec at https://editor.swagger.io
2. Check for syntax errors (missing commas, quotes)
3. Ensure OpenAPI version is supported
4. Try converting to YAML format
5. Check file size is within limits
                """,
                "keywords": ["import", "openapi", "swagger", "spec", "upload", "file"],
                "category": "api_design"
            },
            "github_actions": {
                "title": "GitHub Actions Integration",
                "content": """
Run APIFlow tests automatically on every PR with GitHub Actions.

Setup:
1. Go to Project → Integrations → GitHub Actions
2. Generate CI token
3. Add token to GitHub Secrets as APIFLOW_API_KEY
4. Create .github/workflows/apiflow.yml

Example Workflow:
```yaml
name: API Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run APIFlow Tests
        uses: techcorp/apiflow-action@v1
        with:
          api-key: ${{ secrets.APIFLOW_API_KEY }}
          project: my-api
          collection: smoke-tests
```

Supported Triggers:
- Push to branch
- Pull request created/updated
- Scheduled runs (cron)
- Manual trigger
                """,
                "keywords": ["github", "actions", "ci/cd", "pipeline", "automation", "workflow", "pr"],
                "category": "integrations"
            },
            "team_members": {
                "title": "Adding Team Members",
                "content": """
To add team members to your APIFlow project:

1. Go to Settings → Team
2. Click "Invite Member"
3. Enter their email address
4. Select role:
   - Viewer: Can view projects only
   - Editor: Can edit and run tests
   - Admin: Full access including billing
5. Send invitation

Team members will receive an email invitation.
They need to create an account (if they don't have one) to accept.

Role Permissions:
| Permission | Viewer | Editor | Admin |
|------------|--------|--------|-------|
| View projects | ✓ | ✓ | ✓ |
| Run tests | ✗ | ✓ | ✓ |
| Edit APIs | ✗ | ✓ | ✓ |
| Manage team | ✗ | ✗ | ✓ |
| Billing access | ✗ | ✗ | ✓ |
                """,
                "keywords": ["team", "members", "add user", "invite", "collaborate", "permission", "role"],
                "category": "team_management"
            },
            "sdk_generation": {
                "title": "SDK Generation",
                "content": """
APIFlow can automatically generate client SDKs from your API specification.

Supported Languages:
- JavaScript/TypeScript
- Python
- Go
- Java
- PHP
- Ruby
- C#
- Swift

How to Generate SDK:
1. Go to Project → Documentation → SDK
2. Select target language
3. Configure options (package name, namespace)
4. Click "Generate SDK"
5. Download or publish to package registry

The generated SDK includes:
- Type-safe API client
- Request/response models
- Authentication handling
- Example usage code
                """,
                "keywords": ["sdk", "generate", "client", "library", "python", "javascript", "package"],
                "category": "api_design"
            },
            "webhook_setup": {
                "title": "Webhook Configuration",
                "content": """
Configure outgoing webhooks to notify your systems of events.

Setup:
1. Go to Settings → Webhooks
2. Click "Add Webhook"
3. Enter payload URL (must be publicly accessible)
4. Select events to subscribe:
   - test.completed
   - monitor.alert
   - api.changed
   - deployment.triggered
5. Choose content type (JSON recommended)
6. Add secret for HMAC signature verification
7. Save and test

Webhook Payload Example:
```json
{
  "event": "test.completed",
  "timestamp": "2025-03-31T10:00:00Z",
  "data": {
    "project_id": "proj_123",
    "collection": "smoke-tests",
    "status": "passed",
    "duration_ms": 1250
  }
}
```

Troubleshooting:
- Verify URL is publicly accessible (not localhost)
- Check firewall rules allow our IPs
- Verify SSL certificate is valid
- Check webhook logs for delivery attempts
- Webhooks retry 3 times with exponential backoff
                """,
                "keywords": ["webhook", "callback", "notify", "event", "integration", "trigger"],
                "category": "integrations"
            },
            "monitoring_setup": {
                "title": "Setting Up Monitors",
                "content": """
Monitor your API health and performance 24/7.

Create a Monitor:
1. Go to Monitoring → New Monitor
2. Enter endpoint URL
3. Configure check frequency (1-60 minutes)
4. Set up alert thresholds
5. Add notification channels (email, Slack, PagerDuty)

Monitor Types:
- Uptime: HTTP/HTTPS endpoint availability
- Performance: Response time tracking
- Functional: Run test collections on schedule
- SSL: Certificate expiry monitoring

Alert Configuration:
- Email notifications
- Slack webhooks
- Microsoft Teams
- PagerDuty integration
- Custom webhooks

SSL Certificate Alerts:
- 30 days before expiry
- 14 days before expiry
- 7 days before expiry
                """,
                "keywords": ["monitor", "alert", "uptime", "status", "notification", "ssl", "certificate"],
                "category": "monitoring"
            },
            "status_page": {
                "title": "Status Pages",
                "content": """
Create public status pages for your APIs.

Setup:
1. Go to Monitoring → Status Pages
2. Click "Create Status Page"
3. Add monitors to display
4. Customize branding (logo, colors)
5. Share your status page URL

Features:
- Real-time status updates
- Incident history
- Scheduled maintenance announcements
- Subscriber notifications
- Custom domain support

Your status page URL: https://status.techcorp-api.com/your-project
                """,
                "keywords": ["status page", "public status", "uptime page", "share status"],
                "category": "monitoring"
            },
            "environment_variables": {
                "title": "Environment Variables",
                "content": """
Manage different configurations per environment.

Setup:
1. Go to Settings → Environments
2. Create environments (Dev, Staging, Production)
3. Define variables per environment:
   - Base URLs
   - API keys
   - Authentication tokens
4. Reference in tests: {{base_url}}/api/users

Using Variables:
In your tests, use {{variable_name}} syntax:
- {{base_url}}/api/users
- {{api_key}} in headers
- {{auth_token}} for authentication

Best Practices:
- Never store sensitive values in test code
- Use different API keys per environment
- Rotate environment secrets regularly
                """,
                "keywords": ["environment", "variable", "config", "staging", "production", "dev"],
                "category": "testing"
            },
            "postman_import": {
                "title": "Importing Postman Collections",
                "content": """
Import your existing Postman collections into APIFlow.

Supported Versions:
- Postman Collection v2.0
- Postman Collection v2.1

How to Import:
1. Export collection from Postman (JSON format)
2. In APIFlow, click "Import"
3. Select "Postman Collection"
4. Upload JSON file or paste URL
5. Review and confirm import

What Gets Imported:
- Requests and endpoints
- Headers and parameters
- Test scripts (converted to APIFlow assertions)
- Environment variables
- Collection structure

After Import:
- Review converted tests
- Update any Postman-specific syntax
- Run tests to verify import success
                """,
                "keywords": ["postman", "import", "collection", "migrate", "migration"],
                "category": "api_design"
            },
            "two_factor_auth": {
                "title": "Two-Factor Authentication (2FA)",
                "content": """
Enable 2FA for enhanced account security.

Setup:
1. Go to Settings → Security
2. Click "Enable 2FA"
3. Scan QR code with authenticator app:
   - Google Authenticator
   - Authy
   - Microsoft Authenticator
4. Enter verification code
5. Save backup codes securely

Backup Codes:
- Generate 10 backup codes
- Store in secure location
- Each code can only be used once
- Use if you lose access to authenticator app

Note: 2FA is required for Enterprise accounts.
                """,
                "keywords": ["2fa", "two-factor", "authentication", "security", "authenticator"],
                "category": "account"
            },
            "offline_mode": {
                "title": "Offline Mode",
                "content": """
APIFlow offers limited offline functionality for Professional+ plans.

What Works Offline:
- View existing projects
- Edit API specifications
- Run local tests (cached)
- View documentation

What Requires Internet:
- Sync changes
- Run cloud-based tests
- Access monitoring
- Team collaboration

To Use Offline:
1. Open APIFlow while online
2. Navigate to projects you need offline
3. They will be cached locally
4. Work offline - changes sync when back online

Note: Offline mode requires Professional plan or higher.
                """,
                "keywords": ["offline", "without internet", "travel", "cached", "local"],
                "category": "general"
            },
            "file_size_limits": {
                "title": "File Size Limits",
                "content": """
APIFlow has the following file size limits:

Upload Limits by Plan:
- Starter: 5MB per file
- Professional: 10MB per file
- Enterprise: Contact support for custom limits

File Types:
- OpenAPI specs: Up to plan limit
- Test attachments: 10MB max
- Import files: Up to plan limit

If You Need Larger Limits:
- Contact support for Enterprise plan
- Split large specs into multiple files
- Use $ref to reference external definitions
                """,
                "keywords": ["file size", "upload limit", "large file", "mb", "megabyte"],
                "category": "general"
            },
            "graphql_support": {
                "title": "GraphQL Support",
                "content": """
Currently, APIFlow primarily supports REST APIs with OpenAPI/Swagger specifications.

GraphQL Status:
- GraphQL schema import: Not yet supported
- GraphQL query testing: Available via custom requests
- GraphQL roadmap: Planned for future release

Workaround for GraphQL:
1. Use custom HTTP requests
2. Define GraphQL queries manually
3. Test responses with JSON assertions

For GraphQL-specific features, please contact our sales team 
to discuss your requirements and timeline.
                """,
                "keywords": ["graphql", "schema", "query", "mutation"],
                "category": "general"
            },
            "rate_limits": {
                "title": "API Rate Limits",
                "content": """
APIFlow API has the following rate limits:

Default Limits:
- 100 requests per minute per API key
- 10,000 requests per day (Starter)
- 50,000 requests per day (Professional)
- Unlimited (Enterprise)

Rate Limit Headers:
- X-RateLimit-Limit: Your limit
- X-RateLimit-Remaining: Remaining requests
- X-RateLimit-Reset: Unix timestamp for reset

If You Need Higher Limits:
- Upgrade to Enterprise plan
- Contact support for custom limits
- Implement request batching
- Use webhooks instead of polling
                """,
                "keywords": ["rate limit", "quota", "throttle", "requests per minute", "api limit"],
                "category": "general"
            },
            "account_deletion": {
                "title": "Account Deletion and Data Export",
                "content": """
Delete your account or export your data.

Export Your Data (GDPR):
1. Go to Settings → Privacy
2. Click "Export My Data"
3. Receive download link via email
4. Download within 7 days

Delete Account:
1. Go to Settings → Account
2. Click "Delete Account"
3. Confirm deletion
4. Account deleted within 30 days

Note: Account deletion is permanent and cannot be undone.
All projects, tests, and data will be permanently removed.

For GDPR requests, contact: privacy@techcorp-api.com
                """,
                "keywords": ["delete account", "export data", "gdpr", "privacy", "remove data"],
                "category": "account"
            },
            "ssl_monitoring": {
                "title": "SSL Certificate Monitoring",
                "content": """
Monitor SSL certificate expiration for your domains.

Setup:
1. Create a new monitor
2. Select "SSL Certificate" type
3. Enter domain URL
4. Configure alert thresholds

Alert Schedule:
- 30 days before expiry (warning)
- 14 days before expiry (urgent)
- 7 days before expiry (critical)

Certificate Details Tracked:
- Expiration date
- Issuing authority
- Domain coverage
- Certificate chain validity
                """,
                "keywords": ["ssl", "certificate", "https", "tls", "expiry", "expiration"],
                "category": "monitoring"
            },
            "pagerduty_integration": {
                "title": "PagerDuty Integration",
                "content": """
Integrate APIFlow with PagerDuty for incident management.

Setup:
1. Go to Settings → Integrations → PagerDuty
2. Create PagerDuty integration key
3. Copy integration key to APIFlow
4. Select which alerts trigger incidents
5. Test connection

Configuration:
- Map APIFlow severity to PagerDuty urgency
- Configure escalation policies
- Set maintenance windows

Troubleshooting:
- Verify integration key is correct
- Check PagerDuty service is active
- Test webhook delivery in PagerDuty
- Review PagerDuty event logs
                """,
                "keywords": ["pagerduty", "incident", "on-call", "escalation"],
                "category": "integrations"
            }
        }
    
    def search(self, query: str, max_results: int = 5, category: Optional[str] = None) -> SearchResponse:
        """
        Search the knowledge base for relevant information.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            category: Optional category filter
            
        Returns:
            SearchResponse: Search results with relevance scores
        """
        query_lower = query.lower()
        query_keywords = self._extract_keywords(query_lower)
        
        results = []
        
        for source, entry in self.knowledge_base.items():
            # Skip if category filter doesn't match
            if category and entry.get('category') != category:
                continue
            
            # Calculate relevance score
            score = self._calculate_relevance(query_keywords, entry)
            
            if score > 0:
                results.append(SearchResult(
                    title=entry['title'],
                    content=entry['content'].strip(),
                    category=entry.get('category', 'general'),
                    relevance_score=min(score, 1.0),
                    source=source
                ))
        
        # Sort by relevance score (descending)
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        # Limit results
        results = results[:max_results]
        
        # Build response
        found = len(results) > 0 and results[0].relevance_score > 0.1
        
        if found:
            summary = f"Found {len(results)} relevant result(s) for '{query}'"
        else:
            summary = f"No relevant documentation found for '{query}'"
        
        return SearchResponse(
            query=query,
            results=results,
            found=found,
            summary=summary
        )
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from query."""
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'must', 'shall',
            'can', 'need', 'dare', 'ought', 'used', 'to', 'of', 'in',
            'for', 'on', 'with', 'at', 'by', 'from', 'as', 'into',
            'through', 'during', 'before', 'after', 'above', 'below',
            'between', 'under', 'again', 'further', 'then', 'once',
            'here', 'there', 'when', 'where', 'why', 'how', 'all',
            'each', 'few', 'more', 'most', 'other', 'some', 'such',
            'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
            'too', 'very', 'just', 'and', 'but', 'if', 'or', 'because',
            'until', 'while', 'although', 'though', 'after', 'before',
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves',
            'you', 'your', 'yours', 'yourself', 'yourselves', 'he', 'him',
            'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its',
            'itself', 'they', 'them', 'their', 'theirs', 'themselves',
            'what', 'which', 'who', 'whom', 'this', 'that', 'these',
            'those', 'am', 'about', 'get', 'help', 'need', 'want'
        }
        
        # Extract words
        words = re.findall(r'\b[a-z]+\b', query)
        
        # Filter stop words and short words
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        return keywords
    
    def _calculate_relevance(self, query_keywords: List[str], entry: Dict[str, Any]) -> float:
        """
        Calculate relevance score for an entry.
        
        Args:
            query_keywords: Keywords from the search query
            entry: Knowledge base entry
            
        Returns:
            float: Relevance score (0-1)
        """
        if not query_keywords:
            return 0.0
        
        score = 0.0
        
        # Check title match (high weight)
        title_lower = entry['title'].lower()
        for keyword in query_keywords:
            if keyword in title_lower:
                score += 0.3
        
        # Check keyword match in keywords list (highest weight)
        entry_keywords = entry.get('keywords', [])
        for keyword in query_keywords:
            if any(keyword in ek or ek in keyword for ek in entry_keywords):
                score += 0.4
        
        # Check content match (medium weight)
        content_lower = entry['content'].lower()
        matched_keywords = 0
        for keyword in query_keywords:
            if keyword in content_lower:
                score += 0.1
                matched_keywords += 1
        
        # Bonus for multiple keyword matches
        if matched_keywords >= 3:
            score += 0.2
        elif matched_keywords >= 2:
            score += 0.1
        
        return min(score, 1.0)
    
    def format_results(self, response: SearchResponse) -> str:
        """
        Format search results for the agent to use.
        
        Args:
            response: Search response to format
            
        Returns:
            str: Formatted results string
        """
        if not response.found:
            return "No relevant documentation found. Consider escalating to human support."
        
        formatted = []
        for i, result in enumerate(response.results, 1):
            formatted.append(f"**{result.title}** (relevance: {result.relevance_score:.2f})")
            # Truncate long content
            content = result.content.strip()
            if len(content) > 500:
                content = content[:500] + "..."
            formatted.append(content)
            formatted.append("---")
        
        return "\n\n".join(formatted)


# Convenience function
def search_knowledge_base(query: str, max_results: int = 5) -> SearchResponse:
    """
    Convenience function to search the knowledge base.
    
    Args:
        query: Search query
        max_results: Maximum results to return
        
    Returns:
        SearchResponse: Search results
    """
    kb = KnowledgeBaseSearch()
    return kb.search(query, max_results)
