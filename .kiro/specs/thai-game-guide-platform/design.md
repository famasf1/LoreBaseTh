# Design Document

## Overview

The Thai Game Guide Platform is designed as a microservices-based system optimized for minimal maintenance and high performance. The architecture leverages managed cloud services and focuses on three core components: content scraping/translation, community voting, and content delivery. The system prioritizes edge delivery for performance-critical operations while maintaining cost-effectiveness through strategic use of free-tier services.

## Tech Stack Comparison & Recommendation

### Backend Language Analysis

#### Go (Recommended)
**Strengths:**
- Excellent performance for concurrent operations (voting system)
- Low memory footprint, ideal for serverless deployments
- Strong standard library for HTTP services and JSON processing
- Fast compilation and deployment
- Built-in concurrency primitives perfect for scraping operations
- Minimal runtime dependencies

**Considerations:**
- Smaller ecosystem compared to Python for AI/ML integrations
- Less mature web scraping libraries

#### Python
**Strengths:**
- Superior ecosystem for web scraping (BeautifulSoup, Scrapy, Selenium)
- Excellent AI/ML library support (OpenAI SDK, transformers)
- Rich data processing capabilities
- Extensive third-party integrations

**Considerations:**
- Higher memory usage and slower performance
- GIL limitations for concurrent operations
- Larger deployment packages

#### C#
**Strengths:**
- Strong performance characteristics
- Excellent tooling and debugging
- Good async/await support
- Strong typing system

**Considerations:**
- Higher hosting costs (Windows licensing)
- Larger runtime footprint
- Less suitable for serverless architectures

### Recommended Architecture: Hybrid Approach

**Primary Backend: Go**
- Content API endpoints
- Voting system (performance-critical)
- User content submission
- Authentication/authorization

**Scraping Service: Python**
- Web scraping and content extraction
- AI translation integration
- Image processing and optimization
- Deployed as separate microservice

## Architecture

### System Components

```mermaid
graph TB
    subgraph "Client Layer"
        FA[Flutter Mobile App]
        FW[Flutter Web App]
        CMS[Flutter CMS]
    end
    
    subgraph "API Gateway"
        GW[API Gateway/Load Balancer]
    end
    
    subgraph "Core Services (Go)"
        CS[Content Service]
        VS[Voting Service]
        US[User Content Service]
        AS[Auth Service]
    end
    
    subgraph "Specialized Services"
        SS[Scraping Service - Python]
        TS[Translation Service]
    end
    
    subgraph "Data Layer"
        PDB[(Primary Database - PostgreSQL)]
        RDB[(Redis Cache)]
        FS[File Storage - S3/CloudFlare R2]
    end
    
    subgraph "External Services"
        AI[OpenAI/Google Translate API]
        CDN[CDN - CloudFlare]
    end
    
    FA --> GW
    FW --> GW
    CMS --> GW
    
    GW --> CS
    GW --> VS
    GW --> US
    GW --> AS
    GW --> SS
    
    CS --> PDB
    CS --> RDB
    VS --> RDB
    US --> PDB
    
    SS --> TS
    SS --> PDB
    SS --> FS
    TS --> AI
    
    CDN --> FS
```

### Database Strategy

**Primary Database: PostgreSQL (Managed)**
- Supabase (free tier: 500MB, 2 concurrent connections)
- PlanetScale (free tier: 1GB, 1 billion reads/month)
- Neon (free tier: 3GB, compute included)

**Caching: Redis**
- Upstash Redis (free tier: 10K commands/day)
- Used for voting operations and content caching

**File Storage:**
- Cloudflare R2 (free tier: 10GB storage, 1M Class A operations)
- Alternative: Supabase Storage (1GB free)

## Components and Interfaces

### API Endpoints Design

#### Content Service (Go)
```
GET /api/v1/content/{gameId}/{contentId}
- Returns: JSON with Thai content, images, vote counts
- Cache: 5 minutes for approved content, 30 seconds for pending

GET /api/v1/content/search?q={query}&game={gameId}
- Returns: Paginated search results
- Cache: 2 minutes

GET /api/v1/games
- Returns: List of supported games
- Cache: 1 hour
```

#### Voting Service (Go) - Performance Critical
```
POST /api/v1/vote
Body: {contentId, voteType: "up"|"down", userId?}
- Returns: Updated vote counts
- Cache: Immediate Redis update
- Response time: <100ms

GET /api/v1/vote/stats/{contentId}
- Returns: Vote statistics
- Cache: Redis with 30-second TTL
```

#### Content Submission Service (Go)
```
POST /api/v1/content
Body: {gameId, title, content, images[], tags[], authorId?}
- Returns: Created contentId
- Validation: Content structure, image formats
- Storage: PostgreSQL + file uploads to R2

PUT /api/v1/content/{contentId}
- Updates existing content
- Requires: Author or admin permissions
```

#### Scraping Service (Python)
```
POST /api/v1/scrape
Body: {url, targetLanguage: "th", gameId?}
- Returns: {contentId, translatedText, images[], confidence}
- Process: Extract → Translate → Store → Return
- Timeout: 30 seconds
- Queue: For long-running scrapes
```

#### Authentication Service (Go)
```
POST /api/v1/auth/anonymous
- Returns: Anonymous session token
- Purpose: Basic spam prevention

POST /api/v1/auth/verify
- Validates session tokens
- Rate limiting: 1000 requests/hour per token
```

## Data Models

## Database Naming Conventions

### Table Prefixes
- **SY_** - System tables (configuration, audit logs, system users)
- **CM_** - Content Management (user-generated content, articles, guides)
- **UC_** - User Community (votes, comments, user interactions)
- **GM_** - Game Management (game data, categories, metadata)
- **OP_** - Operations (logs, analytics, monitoring data)

### Content Model (Table: CM_CONTENT)
```go
type Content struct {
    ContentID   string    `json:"contentId" db:"content_id"`
    GameID      string    `json:"gameId" db:"game_id"`
    Title       string    `json:"title" db:"title"`
    Body        string    `json:"body" db:"body"`
    Images      []string  `json:"images" db:"images"`
    Tags        []string  `json:"tags" db:"tags"`
    Status      string    `json:"status" db:"status"` // draft, pending, approved, flagged
    Source      string    `json:"source" db:"source"` // ai, user, scraper
    AuthorID    *string   `json:"authorId" db:"author_id"`
    CreatedAt   time.Time `json:"createdAt" db:"created_at"`
    UpdatedAt   time.Time `json:"updatedAt" db:"updated_at"`
    VoteScore   int       `json:"voteScore" db:"vote_score"`
    UpVotes     int       `json:"upVotes" db:"up_votes"`
    DownVotes   int       `json:"downVotes" db:"down_votes"`
}
```

### Vote Model (Table: UC_VOTE)
```go
type Vote struct {
    VoteID    string    `json:"voteId" db:"vote_id"`
    ContentID string    `json:"contentId" db:"content_id"`
    UserID    *string   `json:"userId" db:"user_id"`
    VoteType  string    `json:"voteType" db:"vote_type"` // up, down
    IPAddress string    `json:"-" db:"ip_address"`
    CreatedAt time.Time `json:"createdAt" db:"created_at"`
}
```

### Game Model (Table: GM_GAME)
```go
type Game struct {
    GameID      string    `json:"gameId" db:"game_id"`
    Name        string    `json:"name" db:"name"`
    NameThai    string    `json:"nameThai" db:"name_thai"`
    Description string    `json:"description" db:"description"`
    IconURL     string    `json:"iconUrl" db:"icon_url"`
    IsActive    bool      `json:"isActive" db:"is_active"`
    CreatedAt   time.Time `json:"createdAt" db:"created_at"`
}
```

## Error Handling

### Error Response Format
```json
{
  "error": {
    "code": "CONTENT_NOT_FOUND",
    "message": "The requested content could not be found",
    "details": {
      "contentId": "abc123",
      "gameId": "game456"
    }
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "requestId": "req_789xyz"
}
```

### Error Categories
- **4xx Client Errors**: Invalid requests, missing parameters
- **5xx Server Errors**: Database failures, external API failures
- **Rate Limiting**: 429 with retry-after headers
- **Validation Errors**: Detailed field-level error messages

### Retry Strategy
- Voting operations: No retry (prevent double voting)
- Content fetching: 3 retries with exponential backoff
- Scraping operations: 2 retries with 5-second delay
- Translation API: 3 retries with circuit breaker

## Documentation Requirements

### ADHD-Friendly Documentation Standards
- **Keep it short**: Maximum 3 sentences per section
- **Use bullet points**: No paragraph walls
- **Include examples**: Show, don't just tell
- **Update immediately**: Document as you build, not after

### Required Documentation Files
- `README.md` in each service folder (setup + usage)
- `API.md` for endpoint documentation (request/response examples)
- `SETUP.md` for environment configuration (step-by-step)
- `TROUBLESHOOTING.md` for common issues (problem + solution)

## Testing Strategy

### Unit Testing
- Go services: Standard `testing` package with table-driven tests
- Python scraping: `pytest` with mocking for external APIs
- Coverage target: 80% for core business logic

### Integration Testing
- Database operations with test containers
- API endpoint testing with real database
- External API mocking for translation services

### Performance Testing
- Voting endpoint: Load testing for 1000 concurrent votes
- Content delivery: Response time under 200ms
- Scraping service: Memory usage monitoring

### End-to-End Testing
- Flutter integration tests for critical user flows
- API contract testing between services
- Translation quality validation with sample content

## Deployment Strategy

### Recommended Platform: Railway/Render (Go services)
- Free tier suitable for initial deployment
- Automatic scaling and zero-downtime deployments
- Built-in monitoring and logging

### Scraping Service: Google Cloud Run (Python)
- Pay-per-use pricing model
- Automatic scaling to zero
- 2 million requests free per month

### Database: Supabase
- PostgreSQL with real-time subscriptions
- Built-in auth (if needed later)
- Automatic backups and scaling

### CDN: Cloudflare
- Free tier with global edge locations
- Image optimization and caching
- DDoS protection included