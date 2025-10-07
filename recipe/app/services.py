from typing import List, Optional
from app.models import Recipe, RecipeCreate, RecipeUpdate, RecipeFilter
from app.interfaces.repository import RecipeRepositoryInterface
import logging

logger = logging.getLogger(__name__)


class RecipeService:
    def __init__(self, recipe_repository: RecipeRepositoryInterface):
        self.recipe_repository = recipe_repository

    async def create_recipe(self, recipe: RecipeCreate) -> Recipe:
        """Create a new recipe"""
        return await self.recipe_repository.create(recipe)

    async def get_recipe(self, recipe_id: str) -> Optional[Recipe]:
        """Get a recipe by ID"""
        return await self.recipe_repository.get_by_id(recipe_id)

    async def get_recipes(
        self, 
        skip: int = 0, 
        limit: int = 100,
        filters: Optional[RecipeFilter] = None
    ) -> List[Recipe]:
        """Get recipes with optional filtering"""
        return await self.recipe_repository.get_all(skip=skip, limit=limit, filters=filters)

    async def update_recipe(self, recipe_id: str, recipe_update: RecipeUpdate) -> Optional[Recipe]:
        """Update a recipe"""
        return await self.recipe_repository.update(recipe_id, recipe_update)

    async def delete_recipe(self, recipe_id: str) -> bool:
        """Delete a recipe"""
        return await self.recipe_repository.delete(recipe_id)

    async def search_recipes(self, search_term: str, skip: int = 0, limit: int = 100) -> List[Recipe]:
        """Search recipes by text using regex for partial matching"""
        return await self.recipe_repository.search(search_term, skip=skip, limit=limit)

    async def get_cuisines(self) -> List[str]:
        """Get all unique cuisines"""
        return await self.recipe_repository.get_cuisines()

    async def get_ingredients(self) -> List[str]:
        """Get all unique ingredients"""
        return await self.recipe_repository.get_ingredients()

    async def count_recipes(self, filters: Optional[RecipeFilter] = None) -> int:
        """Count recipes with optional filtering"""
        return await self.recipe_repository.count(filters)
