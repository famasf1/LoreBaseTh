# Thai Game Guide Platform - Backend

Go-based backend service for the Thai Game Guide Platform providing high-performance APIs for content management, voting, and user interactions.

## Quick Start

1. Copy environment file: `cp .env.example .env`
2. Update database credentials in `.env`
3. Run: `go run cmd/api/main.go`

## Project Structure

- `cmd/api/` - Application entry point
- `internal/models/` - Data models and structs
- `internal/handlers/` - HTTP request handlers
- `internal/services/` - Business logic layer
- `internal/repository/` - Database access layer
- `internal/config/` - Configuration management
- `migrations/` - Database schema migrations

## Dependencies

- Gin (HTTP framework)
- PostgreSQL (primary database)
- Redis (caching and voting)
- Go 1.21+

## Environment Setup

See `.env.example` for required environment variables.
Database and Redis must be running before starting the service.