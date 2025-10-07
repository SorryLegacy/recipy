"""
Unit tests for service layer
"""
import pytest
from app.services import RecipeService
from app.models import RecipeCreate, RecipeUpdate, RecipeFilter, Difficulty


@pytest.mark.asyncio
async def test_create_recipe(mock_recipe_service, mock_recipe_data):
    """Test creating a recipe through service"""
    recipe_create = RecipeCreate(**mock_recipe_data)
    
    result = await mock_recipe_service.create_recipe(recipe_create)
    
    assert result is not None
    assert hasattr(result, 'id')
    mock_recipe_service.recipe_repository.create.assert_called_once()


@pytest.mark.asyncio
async def test_get_recipe(mock_recipe_service):
    """Test getting a recipe by ID"""
    recipe_id = "test-recipe-id"
    
    result = await mock_recipe_service.get_recipe(recipe_id)
    
    assert result is not None
    mock_recipe_service.recipe_repository.get_by_id.assert_called_once_with(recipe_id)


@pytest.mark.asyncio
async def test_get_recipes(mock_recipe_service):
    """Test getting all recipes"""
    result = await mock_recipe_service.get_recipes(skip=0, limit=10)
    
    assert isinstance(result, list)
    assert len(result) > 0
    mock_recipe_service.recipe_repository.get_all.assert_called_once()


@pytest.mark.asyncio
async def test_get_recipes_with_filters(mock_recipe_service):
    """Test getting recipes with filters"""
    filters = RecipeFilter(
        cuisine="Italian",
        difficulty=Difficulty.EASY
    )
    
    result = await mock_recipe_service.get_recipes(filters=filters)
    
    assert isinstance(result, list)
    mock_recipe_service.recipe_repository.get_all.assert_called_once()


@pytest.mark.asyncio
async def test_update_recipe(mock_recipe_service):
    """Test updating a recipe"""
    recipe_id = "test-recipe-id"
    update_data = RecipeUpdate(title="Updated Title")
    
    result = await mock_recipe_service.update_recipe(recipe_id, update_data)
    
    assert result is not None
    mock_recipe_service.recipe_repository.update.assert_called_once_with(recipe_id, update_data)


@pytest.mark.asyncio
async def test_delete_recipe(mock_recipe_service):
    """Test deleting a recipe"""
    recipe_id = "test-recipe-id"
    
    result = await mock_recipe_service.delete_recipe(recipe_id)
    
    assert result is True
    mock_recipe_service.recipe_repository.delete.assert_called_once_with(recipe_id)


@pytest.mark.asyncio
async def test_search_recipes(mock_recipe_service):
    """Test searching recipes"""
    search_term = "chocolate"
    
    result = await mock_recipe_service.search_recipes(search_term)
    
    assert isinstance(result, list)
    mock_recipe_service.recipe_repository.search.assert_called_once()


@pytest.mark.asyncio
async def test_get_cuisines(mock_recipe_service):
    """Test getting available cuisines"""
    result = await mock_recipe_service.get_cuisines()
    
    assert isinstance(result, list)
    assert len(result) > 0
    mock_recipe_service.recipe_repository.get_cuisines.assert_called_once()


@pytest.mark.asyncio
async def test_get_ingredients(mock_recipe_service):
    """Test getting available ingredients"""
    result = await mock_recipe_service.get_ingredients()
    
    assert isinstance(result, list)
    mock_recipe_service.recipe_repository.get_ingredients.assert_called_once()


@pytest.mark.asyncio
async def test_count_recipes(mock_recipe_service):
    """Test counting recipes"""
    result = await mock_recipe_service.count_recipes()
    
    assert isinstance(result, int)
    assert result >= 0
    mock_recipe_service.recipe_repository.count.assert_called_once()


@pytest.mark.asyncio
async def test_count_recipes_with_filters(mock_recipe_service):
    """Test counting recipes with filters"""
    filters = RecipeFilter(cuisine="Italian")
    
    result = await mock_recipe_service.count_recipes(filters)
    
    assert isinstance(result, int)
    mock_recipe_service.recipe_repository.count.assert_called_once_with(filters)
