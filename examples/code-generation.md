# Example: Code Generation Refinement

## Input Prompt
```
Write a Python REST API
```

## After 3 Passes
```
Create a production-ready Python REST API with the following specifications:

FRAMEWORK: FastAPI with async support

REQUIREMENTS:
- JWT authentication with refresh tokens
- Rate limiting (100 req/min per user)
- Request validation with Pydantic models
- Comprehensive error handling with proper HTTP status codes
- OpenAPI/Swagger documentation auto-generated
- Database integration with SQLAlchemy (async)
- Migrations with Alembic
- Logging with structlog
- Health check endpoint
- CORS configuration

ENDPOINTS:
- POST /auth/register
- POST /auth/login
- POST /auth/refresh
- GET /users/me
- CRUD for main resource

TESTING:
- pytest with async support
- 80%+ test coverage
- Integration tests with TestClient
- Mock external dependencies

DEPLOYMENT:
- Docker + docker-compose
- Environment variable configuration
- Gunicorn + uvicorn workers
```
