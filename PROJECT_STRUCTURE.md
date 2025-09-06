# Thai Game Guide Platform - Project Structure

## Overview

Microservices architecture with Go backend and Python scraping service.

## Directory Structure

```
thai-game-guide-platform/
├── backend/                    # Go backend service
│   ├── cmd/api/               # Application entry point
│   ├── internal/              # Private application code
│   │   ├── models/           # Data models (CM_*, UC_*, GM_*)
│   │   ├── handlers/         # HTTP request handlers
│   │   ├── services/         # Business logic layer
│   │   ├── repository/       # Database access layer
│   │   └── config/           # Configuration management
│   ├── migrations/           # Database schema migrations
│   ├── go.mod               # Go module definition
│   ├── .env.example         # Environment template
│   └── README.md            # Backend setup guide
├── content_scraper/          # Python scraping service
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment template
│   └── README.md            # Scraper setup guide
└── PROJECT_STRUCTURE.md     # This file
```

## Naming Conventions

### Database Tables
- **CM_** - Content Management (user content, articles)
- **UC_** - User Community (votes, interactions)
- **GM_** - Game Management (game data, metadata)
- **SY_** - System tables (config, audit logs)
- **OP_** - Operations (monitoring, analytics)

### Go Packages
- `models/` - Struct definitions matching database schema
- `handlers/` - HTTP endpoint implementations
- `services/` - Business logic and validation
- `repository/` - Database queries and transactions

### File Naming
- Go files: `snake_case.go`
- Struct names: `PascalCase`
- Function names: `camelCase` (public), `camelCase` (private)
- Constants: `UPPER_SNAKE_CASE`

### API Endpoints
- Base path: `/api/v1/`
- Resources: plural nouns (`/content`, `/votes`, `/games`)
- Actions: HTTP verbs (GET, POST, PUT, DELETE)

## Service Communication

- **Backend → Scraper**: HTTP REST calls
- **Client → Backend**: JSON API over HTTPS
- **Backend → Database**: SQL with connection pooling
- **Backend → Redis**: Key-value operations for caching

## Configuration Management

- Environment variables for secrets and URLs
- `.env.example` files for documentation
- No hardcoded credentials in source code
- Separate configs for development/production

## Documentation Standards

- README.md in each service directory
- API documentation in separate files
- Code comments for complex business logic
- Migration files with descriptive names