from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from dotenv import load_dotenv

from app.database import connect_to_mongo, close_mongo_connection
from app.routes import router
from app.auth import auth_router
from app.keycloak_admin import keycloak_admin_service

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Recipe Finder API...")
    
    # Connect to MongoDB
    await connect_to_mongo()
    
    # Initialize Keycloak (realm, client, roles)
    logger.info("Initializing Keycloak...")
    try:
        keycloak_success = await keycloak_admin_service.initialize_keycloak_setup()
        if keycloak_success:
            logger.info("Keycloak initialization completed successfully")
        else:
            logger.warning("Keycloak initialization failed, but continuing startup...")
    except Exception as e:
        logger.error(f"Error during Keycloak initialization: {e}")
        logger.warning("Continuing startup despite Keycloak initialization error...")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Recipe Finder API...")
    await close_mongo_connection()


# Create FastAPI app
app = FastAPI(
    title="Recipe Finder API",
    description="A RESTful API for managing and searching recipes",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)
app.include_router(auth_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Recipe Finder API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "recipe-finder-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
