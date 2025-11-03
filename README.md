# NVIDIA Partner Database Server

A pgvector-powered database server for storing and searching NVIDIA partner and end customer information. This server provides both traditional SQL queries and vector similarity search capabilities.

## Features

- **Partner Management**: Store and manage NVIDIA partner information including company details, certifications, specializations, and business metrics
- **Customer Management**: Store and manage NVIDIA end customer information including use cases, technologies, and product usage
- **Vector Search**: Advanced similarity search using pgvector for finding similar partners and customers
- **RESTful API**: Complete CRUD operations with filtering and search capabilities
- **Statistics**: Built-in analytics and reporting endpoints
- **Database Migrations**: Alembic-based migration system for schema management

## Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector extension
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Vector Search**: pgvector for similarity search

## Prerequisites

- Python 3.8+
- PostgreSQL 13+ with pgvector extension
- Docker (optional, for containerized setup)

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd partner_db
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL with pgvector

#### Option A: Using Docker (Recommended)

```bash
# Create a Docker network
docker network create nvidia-partner-network

# Run PostgreSQL with pgvector
docker run -d \
  --name nvidia-partner-postgres \
  --network nvidia-partner-network \
  -e POSTGRES_DB=nvidia_partner_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  pgvector/pgvector:pg15
```

#### Option B: Manual PostgreSQL setup

1. Install PostgreSQL 13+ on your system
2. Install pgvector extension:
   ```bash
   # On Ubuntu/Debian
   sudo apt-get install postgresql-13-pgvector
   
   # On macOS with Homebrew
   brew install pgvector
   ```
3. Create database and enable extension:
   ```sql
   CREATE DATABASE nvidia_partner_db;
   \c nvidia_partner_db
   CREATE EXTENSION vector;
   ```

### 5. Configure environment

Create a `.env` file in the project root:

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/nvidia_partner_db
POSTGRES_DB=nvidia_partner_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Vector Search Configuration
VECTOR_DIMENSION=1536
```

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start the server

```bash
python -m app.main
```

The server will be available at `http://localhost:8000`

## API Documentation

Once the server is running, you can access:

- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## API Endpoints

### Partners

- `GET /api/v1/partners/` - List all partners with filtering
- `POST /api/v1/partners/` - Create a new partner
- `GET /api/v1/partners/{partner_id}` - Get specific partner
- `PUT /api/v1/partners/{partner_id}` - Update partner
- `DELETE /api/v1/partners/{partner_id}` - Soft delete partner
- `POST /api/v1/partners/search/vector` - Vector similarity search
- `GET /api/v1/partners/stats/summary` - Partner statistics

### Customers

- `GET /api/v1/customers/` - List all customers with filtering
- `POST /api/v1/customers/` - Create a new customer
- `GET /api/v1/customers/{customer_id}` - Get specific customer
- `PUT /api/v1/customers/{customer_id}` - Update customer
- `DELETE /api/v1/customers/{customer_id}` - Soft delete customer
- `POST /api/v1/customers/search/vector` - Vector similarity search
- `GET /api/v1/customers/stats/summary` - Customer statistics

### Health Check

- `GET /health` - Server health status
- `GET /` - Root endpoint with service information

## Documentation

### Core Documentation
- **[SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md)** - Complete database schema reference
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** - Guide to all documentation

### Quick Start Guides
- **[MCP Quick Start](docs/guides/MCP_QUICK_START.md)** - Get started with MCP server in 5 minutes
- **[GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md)** - API reference for partner assessments
- **[Hierarchical Customer Example](docs/guides/HIERARCHICAL_CUSTOMER_EXAMPLE.md)** - Working with customer hierarchies

### Additional Resources
- **[MCP Tools Reference](docs/guides/MCP_TOOLS_QUICK_REFERENCE.md)** - Quick reference for all 14 MCP tools
- **[Operations Guide](docs/operations/)** - Backup configuration and web portal requirements
- **[Feature Documentation](docs/features/)** - Account manager subscriptions and MCP server tools

## Data Models

For complete schema documentation, see [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md).

### Core Tables

#### Partner Model
```python
{
    "id": int,
    "name": str,
    "company_name": str,
    "email": str,
    "phone": str,
    "website": str,
    "address": str,
    "city": str,
    "state": str,
    "country": str,
    "postal_code": str,
    "partner_type": PartnerType,  # SP, OEM, ISV, etc.
    "partner_tier": PartnerTier,  # Elite, Preferred, Partner
    "partner_since": datetime,
    "specializations": List[str],
    "total_revenue": float,
    "nvidia_revenue": float,
    "employee_count": int,
    "developer_count": int,
    "nvidia_developers": int,
    "cagr": float,
    "nvidia_cagr": float,
    "top_government_customers": List[str],
    "primary_industries": List[str],
    "created_at": datetime,
    "updated_at": datetime,
    "is_active": bool
}
```

#### Customer Model
```python
{
    "id": int,
    "name": str,
    "company_name": str,
    "email": str,
    "phone": str,
    "website": str,
    "address": str,
    "city": str,
    "state": str,
    "country": str,
    "postal_code": str,
    "customer_type": CustomerType,  # Enterprise, SMB, Startup, etc.
    "industry": Industry,  # 19 specific industries
    "sub_industry": str,  # Optional sub-industry
    "use_cases": List[str],
    "technologies": List[str],
    "annual_revenue": float,
    "employee_count": int,
    "company_size": CompanySize,  # 1-10, 11-50, 51-200, 200+
    "nvidia_products": List[str],
    "partner_referral": str,
    "customer_since": datetime,
    "parent_customer_id": int,  # Optional: hierarchical customer structure
    "created_at": datetime,
    "updated_at": datetime,
    "is_active": bool
}
```

**Hierarchical Customer Structure:**
The customer model supports parent-child relationships for organizations with multiple locations/divisions:
- **Government**: US Navy → San Diego Naval Base, Pearl Harbor Naval Base
- **Enterprise**: Microsoft → Azure Division, Office Division  
- **Education**: University of California → UC San Diego, UC Berkeley
- **Healthcare**: Mayo Clinic → Mayo Clinic Rochester, Mayo Clinic Jacksonville

### Relationship Tables

#### Partner Competencies
```python
{
    "id": int,
    "partner_id": int,
    "competency_id": int,
    "level": CompetencyLevel,  # Beginner, Intermediate, Advanced, Expert
    "is_active": bool,
    "created_at": datetime
}
```

#### Software Usage (Partners & Customers)
```python
{
    "id": int,
    "partner_id": int,  # or customer_id
    "software_id": int,
    "usage_level": SoftwareUsageLevel,  # Primary, Secondary, Evaluating, Planning
    "notes": str,
    "is_active": bool,
    "created_at": datetime
}
```

## Vector Search

The server supports vector similarity search using pgvector. Currently, the vector search endpoints use placeholder implementations. To implement full vector search:

1. Integrate with an embedding model (e.g., OpenAI embeddings, sentence-transformers)
2. Update the search endpoints to convert text queries to embeddings
3. Use pgvector's similarity functions for search

Example vector search request:

```json
{
    "query": "AI and machine learning specialists",
    "limit": 10,
    "similarity_threshold": 0.7
}
```

## Development

### Running Tests

#### Local Development

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

#### Containerized Testing

After deploying with Docker, you can test the API:

```bash
# Run the basic test script
python test_basic.py

# Or test individual endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/partners/
curl http://localhost:8000/api/v1/customers/
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Code Formatting

```bash
# Install formatting tools
pip install black isort

# Format code
black app/
isort app/
```

## Docker Deployment

### Quick Start (Recommended)

The easiest way to deploy the application is using the provided deployment script:

```bash
# Make sure you have Docker and Docker Compose installed
./deploy.sh
```

This script will:
- Check Docker and Docker Compose availability
- Create the necessary Docker network
- Build and start all services
- Wait for services to be ready
- Display useful information and URLs

### Manual Docker Compose Deployment

If you prefer to run Docker Compose manually:

```bash
# Build and start services
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Docker Compose Configuration

The `docker-compose.yml` file includes:

- **PostgreSQL with pgvector**: Database with vector extension
- **Application**: FastAPI server with automatic migrations
- **Health checks**: Ensures services are running properly
- **Persistent volumes**: Data persistence across container restarts
- **Network isolation**: Secure communication between services

### Container Features

- **Automatic migrations**: Database schema is created automatically
- **Health monitoring**: Built-in health checks for both services
- **Security**: Non-root user execution
- **Optimized builds**: Multi-stage builds and .dockerignore
- **Environment configuration**: Easy configuration via environment variables

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the repository or contact the development team.
