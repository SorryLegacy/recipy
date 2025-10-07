from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from app.models import Recipe, RecipeCreate, RecipeUpdate, RecipeFilter, RecipeResponse
from app.dependencies import get_recipe_service
from app.auth import get_current_user, require_user_or_admin, require_admin
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


@router.post("/", response_model=RecipeResponse, status_code=201)
async def create_recipe(
    recipe: RecipeCreate, 
    current_user: dict = Depends(require_user_or_admin),
    recipe_service = Depends(get_recipe_service)
):
    """Create a new recipe"""
    try:
        created_recipe = await recipe_service.create_recipe(recipe)
        return created_recipe
    except Exception as e:
        logger.error(f"Error creating recipe: {e}")
        raise HTTPException(status_code=500, detail="Failed to create recipe")


@router.get("/", response_model=List[RecipeResponse])
async def get_recipes(
    skip: int = Query(0, ge=0, description="Number of recipes to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of recipes to return"),
    q: Optional[str] = Query(None, description="Search term for text search"),
    cuisine: Optional[str] = Query(None, description="Filter by cuisine"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty (easy, medium, hard)"),
    cooking_time_min: Optional[int] = Query(None, ge=1, description="Minimum cooking time in minutes"),
    cooking_time_max: Optional[int] = Query(None, ge=1, description="Maximum cooking time in minutes"),
    include: Optional[str] = Query(None, description="Comma-separated ingredients to include"),
    exclude: Optional[str] = Query(None, description="Comma-separated ingredients to exclude"),
    tags: Optional[str] = Query(None, description="Comma-separated tags to filter by"),
    recipe_service = Depends(get_recipe_service)
):
    """Get recipes with optional filtering and search"""
    try:
        # If search term is provided, use search functionality
        if q:
            recipes = await recipe_service.search_recipes(q, skip=skip, limit=limit)
            return recipes
        
        # Otherwise use regular filtering
        filters = None
        if any([cuisine, difficulty, cooking_time_min, cooking_time_max, include, exclude, tags]):
            filters = RecipeFilter(
                cuisine=cuisine,
                difficulty=difficulty,
                cooking_time_min=cooking_time_min,
                cooking_time_max=cooking_time_max,
                include_ingredients=include.split(",") if include else None,
                exclude_ingredients=exclude.split(",") if exclude else None,
                tags=tags.split(",") if tags else None
            )
        
        recipes = await recipe_service.get_recipes(skip=skip, limit=limit, filters=filters)
        return recipes
    except Exception as e:
        logger.error(f"Error getting recipes: {e}")
        raise HTTPException(status_code=500, detail="Failed to get recipes")



@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(recipe_id: str, recipe_service = Depends(get_recipe_service)):
    """Get a specific recipe by ID"""
    try:
        recipe = await recipe_service.get_recipe(recipe_id)
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        return recipe
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting recipe {recipe_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get recipe")


@router.put("/{recipe_id}", response_model=RecipeResponse)
async def update_recipe(recipe_id: str, recipe_update: RecipeUpdate, current_user: dict = Depends(require_user_or_admin), recipe_service = Depends(get_recipe_service)):
    """Update a recipe"""
    try:
        updated_recipe = await recipe_service.update_recipe(recipe_id, recipe_update)
        if not updated_recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        return updated_recipe
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating recipe {recipe_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update recipe")


@router.delete("/{recipe_id}", status_code=204)
async def delete_recipe(recipe_id: str, current_user: dict = Depends(require_admin), recipe_service = Depends(get_recipe_service)):
    """Delete a recipe"""
    try:
        success = await recipe_service.delete_recipe(recipe_id)
        if not success:
            raise HTTPException(status_code=404, detail="Recipe not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting recipe {recipe_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete recipe")


@router.get("/meta/cuisines", response_model=List[str])
async def get_cuisines(recipe_service = Depends(get_recipe_service)):
    """Get all available cuisines"""
    try:
        cuisines = await recipe_service.get_cuisines()
        return cuisines
    except Exception as e:
        logger.error(f"Error getting cuisines: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cuisines")


@router.get("/meta/ingredients", response_model=List[str])
async def get_ingredients(recipe_service = Depends(get_recipe_service)):
    """Get all available ingredients"""
    try:
        ingredients = await recipe_service.get_ingredients()
        return ingredients
    except Exception as e:
        logger.error(f"Error getting ingredients: {e}")
        raise HTTPException(status_code=500, detail="Failed to get ingredients")


@router.get("/meta/count")
async def get_recipe_count(
    cuisine: Optional[str] = Query(None, description="Filter by cuisine"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty"),
    cooking_time_min: Optional[int] = Query(None, ge=1, description="Minimum cooking time"),
    cooking_time_max: Optional[int] = Query(None, ge=1, description="Maximum cooking time"),
    include: Optional[str] = Query(None, description="Comma-separated ingredients to include"),
    exclude: Optional[str] = Query(None, description="Comma-separated ingredients to exclude"),
    tags: Optional[str] = Query(None, description="Comma-separated tags to filter by"),
    recipe_service = Depends(get_recipe_service)
):
    """Get count of recipes with optional filtering"""
    try:
        filters = None
        if any([cuisine, difficulty, cooking_time_min, cooking_time_max, include, exclude, tags]):
            filters = RecipeFilter(
                cuisine=cuisine,
                difficulty=difficulty,
                cooking_time_min=cooking_time_min,
                cooking_time_max=cooking_time_max,
                include_ingredients=include.split(",") if include else None,
                exclude_ingredients=exclude.split(",") if exclude else None,
                tags=tags.split(",") if tags else None
            )
        
        count = await recipe_service.count_recipes(filters)
        return {"count": count}
    except Exception as e:
        logger.error(f"Error getting recipe count: {e}")
        raise HTTPException(status_code=500, detail="Failed to get recipe count")


# Authentication routes
@router.get("/auth/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return current_user


@router.get("/auth/health")
async def auth_health_check():
    """Check authentication service health"""
    return {"status": "healthy", "auth_service": "keycloak"}
