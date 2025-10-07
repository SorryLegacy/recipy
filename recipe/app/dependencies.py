from app.interfaces.repository import RecipeRepositoryInterface
from app.repositories.recipe_repository import RecipeRepository
from app.services import RecipeService

def get_recipe_repository() -> RecipeRepositoryInterface:
    """Get recipe repository instance"""
    return RecipeRepository()


def get_recipe_service() -> RecipeService:
    """Get recipe service instance with dependencies"""
    recipe_repository = get_recipe_repository()
    return RecipeService(recipe_repository)

