import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None


db = Database()


async def get_database():
    return db.database


async def connect_to_mongo():
    """Create database connection"""
    try:
        mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        db.client = AsyncIOMotorClient(mongodb_url)
        db.database = db.client.recipe_finder
        
        # Test the connection
        await db.client.admin.command('ping')
        logger.info("Connected to MongoDB")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Could not connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close database connection"""
    if db.client:
        db.client.close()
        logger.info("Disconnected from MongoDB")


async def create_indexes():
    """Create database indexes for better performance"""
    try:
        # Create indexes for common queries
        await db.database.recipes.create_index("cuisine")
        await db.database.recipes.create_index("difficulty")
        await db.database.recipes.create_index("cooking_time")
        await db.database.recipes.create_index("ingredients")
        await db.database.recipes.create_index("tags")
        await db.database.recipes.create_index("created_at")
        
        # Create text index for search functionality
        await db.database.recipes.create_index([
            ("title", "text"),
            ("ingredients", "text"),
            ("preparation", "text")
        ])
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")
