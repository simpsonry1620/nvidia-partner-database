from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.config import settings
from app.api import partners, customers_simple, account_managers, reports, subscriptions
from app.db.database import engine
from app.models import partner, customer, account_manager, report, subscription, account_manager_partner, account_manager_customer


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting NVIDIA Partner Database Server...")
    # Create database tables
    partner.Base.metadata.create_all(bind=engine)
    customer.Base.metadata.create_all(bind=engine)
    account_manager.Base.metadata.create_all(bind=engine)
    report.Base.metadata.create_all(bind=engine)
    subscription.Base.metadata.create_all(bind=engine)
    account_manager_partner.Base.metadata.create_all(bind=engine)
    account_manager_customer.Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    
    yield
    
    # Shutdown
    print("Shutting down NVIDIA Partner Database Server...")


app = FastAPI(
    title="NVIDIA Partner Database Server",
    description="A pgvector-powered database server for storing and searching NVIDIA partner and customer information",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(partners.router, prefix="/api/v1")
app.include_router(customers_simple.router, prefix="/api/v1")
app.include_router(account_managers.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(subscriptions.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "NVIDIA Partner Database Server",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "nvidia-partner-db",
        "version": "1.0.0"
    }


@app.get("/test/customer/{customer_id}")
async def test_customer_hierarchy(customer_id: int):
    """Test endpoint to verify hierarchy fields work"""
    from app.db.database import get_db
    from sqlalchemy import text
    
    db = next(get_db())
    
    try:
        result = db.execute(text("""
            SELECT name, hierarchy_level, root_customer_id, 
                   level1_customer_id, level2_customer_id, level3_customer_id,
                   parent_customer_id
            FROM customers 
            WHERE id = :customer_id AND is_active = true
        """), {"customer_id": customer_id})
        
        row = result.first()
        if not row:
            return {"error": "Customer not found"}
        
        return {
            "name": row.name,
            "hierarchy_level": row.hierarchy_level,
            "root_customer_id": row.root_customer_id,
            "level1_customer_id": row.level1_customer_id,
            "level2_customer_id": row.level2_customer_id,
            "level3_customer_id": row.level3_customer_id,
            "parent_customer_id": row.parent_customer_id
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
