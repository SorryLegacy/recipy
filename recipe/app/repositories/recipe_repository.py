from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorCollection
from app.interfaces.repository import RecipeRepositoryInterface
from app.models import Recipe, RecipeCreate, RecipeUpdate, RecipeFilter
from app.database import get_database
import logging
import uuid
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class RecipeRepository(RecipeRepositoryInterface):
    """MongoDB implementation of RecipeRepository"""
    
    def __init__(self):
        self.collection_name = "recipes"
    
    async def get_collection(self) -> AsyncIOMotorCollection:
        """Get MongoDB collection"""
        db = await get_database()
        return db[self.collection_name]
    
    async def create(self, data: RecipeCreate) -> Recipe:
        """Create a new recipe"""
        collection = await self.get_collection()
        recipe_dict = data.model_dump()
        recipe_dict["id"] = str(uuid.uuid4())
        recipe_dict["created_at"] = datetime.now(timezone.utc)
        recipe_dict["updated_at"] = datetime.now(timezone.utc)
        
        await collection.insert_one(recipe_dict)
        created_recipe = await collection.find_one({"id": recipe_dict["id"]})
        return Recipe(**created_recipe)
    
    async def get_by_id(self, recipe_id: str) -> Optional[Recipe]:
        """Get a recipe by ID"""
        collection = await self.get_collection()
        recipe = await collection.find_one({"id": recipe_id})
        return Recipe(**recipe) if recipe else None
    
    async def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        filters: Optional[RecipeFilter] = None
    ) -> List[Recipe]:
        """Get recipes with optional filtering"""
        collection = await self.get_collection()
        
        # Build query
        query = {}
        if filters:
            query = self._build_filter_query(filters)
        
        cursor = collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
        recipes = []
        async for recipe in cursor:
            recipes.append(Recipe(**recipe))
        
        return recipes
    
    async def update(self, recipe_id: str, data: RecipeUpdate) -> Optional[Recipe]:
        """Update a recipe"""
        collection = await self.get_collection()
        
        # Remove None values
        update_data = {k: v for k, v in data.model_dump().items() if v is not None}
        if not update_data:
            return await self.get_by_id(recipe_id)
        
        update_data["updated_at"] = datetime.now(timezone.utc)
        
        result = await collection.update_one(
            {"id": recipe_id},
            {"$set": update_data}
        )
        
        if result.modified_count:
            return await self.get_by_id(recipe_id)
        return None
    
    async def delete(self, recipe_id: str) -> bool:
        """Delete a recipe"""
        collection = await self.get_collection()
        result = await collection.delete_one({"id": recipe_id})
        return result.deleted_count > 0
    
    async def search(self, search_term: str, skip: int = 0, limit: int = 100) -> List[Recipe]:
        """Search recipes by text using regex for partial matching"""
        collection = await self.get_collection()
        
        # Use regex search for partial matching
        query = {
            "$or": [
                {"title": {"$regex": search_term, "$options": "i"}},
                {"ingredients": {"$regex": search_term, "$options": "i"}},
                {"preparation": {"$regex": search_term, "$options": "i"}},
                {"cuisine": {"$regex": search_term, "$options": "i"}},
                {"tags": {"$regex": search_term, "$options": "i"}}
            ]
        }
        
        cursor = collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
        recipes = []
        async for recipe in cursor:
            recipes.append(Recipe(**recipe))
        
        return recipes
    
    async def get_cuisines(self) -> List[str]:
        """Get all unique cuisines"""
        collection = await self.get_collection()
        cuisines = await collection.distinct("cuisine")
        return sorted(cuisines)
    
    async def get_ingredients(self) -> List[str]:
        """Get all unique ingredients"""
        collection = await self.get_collection()
        # Get distinct ingredients directly
        ingredients = await collection.distinct("ingredients")
        return sorted(ingredients)
    
    async def count(self, filters: Optional[RecipeFilter] = None) -> int:
        """Count recipes with optional filtering"""
        collection = await self.get_collection()
        
        query = {}
        if filters:
            query = self._build_filter_query(filters)
        
        return await collection.count_documents(query)
    
    def _build_filter_query(self, filters: RecipeFilter) -> dict:
        """Build MongoDB query from RecipeFilter"""
        query = {}
        
        if filters.cuisine:
            query["cuisine"] = {"$regex": filters.cuisine, "$options": "i"}
        
        if filters.difficulty:
            query["difficulty"] = filters.difficulty
        
        if filters.cooking_time_min or filters.cooking_time_max:
            cooking_time_query = {}
            if filters.cooking_time_min:
                cooking_time_query["$gte"] = filters.cooking_time_min
            if filters.cooking_time_max:
                cooking_time_query["$lte"] = filters.cooking_time_max
            query["cooking_time"] = cooking_time_query
        
        if filters.include_ingredients:
            # Recipes must contain ALL included ingredients (case-insensitive)
            include_conditions = []
            for ing in filters.include_ingredients:
                include_conditions.append({"ingredients": {"$regex": ing.strip(), "$options": "i"}})
            if include_conditions:
                query["$and"] = query.get("$and", []) + include_conditions
        
        if filters.exclude_ingredients:
            # Recipes must NOT contain ANY excluded ingredients (case-insensitive)
            exclude_conditions = []
            for ing in filters.exclude_ingredients:
                exclude_conditions.append({"ingredients": {"$not": {"$regex": ing.strip(), "$options": "i"}}})
            if exclude_conditions:
                query["$and"] = query.get("$and", []) + exclude_conditions
        
        if filters.tags:
            query["tags"] = {"$in": filters.tags}
        
        return query
