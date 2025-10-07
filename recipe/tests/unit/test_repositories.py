"""
Unit tests for repository layer
"""
import pytest
from app.repositories.recipe_repository import RecipeRepository
from app.models import RecipeCreate, RecipeUpdate, RecipeFilter, Difficulty


@pytest.mark.asyncio
async def test_repository_create_recipe(test_db, mock_recipe_data):
    """Test creating a recipe in repository"""
    repo = RecipeRepository()
    recipe_create = RecipeCreate(**mock_recipe_data)
    
    result = await repo.create(recipe_create)
    
    assert result is not None
    assert result.id is not None
    assert result.title == mock_recipe_data["title"]
    assert result.cuisine == mock_recipe_data["cuisine"]
    assert result.created_at is not None
    assert result.updated_at is not None


@pytest.mark.asyncio
async def test_repository_get_by_id(test_db, mock_recipe_data):
    """Test getting a recipe by ID from repository"""
    repo = RecipeRepository()
    recipe_create = RecipeCreate(**mock_recipe_data)
    
    # Create recipe first
    created = await repo.create(recipe_create)
    
    # Get it back
    result = await repo.get_by_id(created.id)
    
    assert result is not None
    assert result.id == created.id
    assert result.title == mock_recipe_data["title"]


@pytest.mark.asyncio
async def test_repository_get_by_id_not_found(test_db):
    """Test getting non-existent recipe"""
    repo = RecipeRepository()
    
    result = await repo.get_by_id("nonexistent-id")
    
    assert result is None


@pytest.mark.asyncio
async def test_repository_get_all(test_db, mock_recipe_data):
    """Test getting all recipes from repository"""
    repo = RecipeRepository()
    
    # Create multiple recipes
    for i in range(3):
        data = mock_recipe_data.copy()
        data["title"] = f"Recipe {i}"
        await repo.create(RecipeCreate(**data))
    
    # Get all
    result = await repo.get_all(skip=0, limit=10)
    
    assert isinstance(result, list)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_repository_get_all_with_pagination(test_db, mock_recipe_data):
    """Test pagination in get_all"""
    repo = RecipeRepository()
    
    # Create 5 recipes
    for i in range(5):
        data = mock_recipe_data.copy()
        data["title"] = f"Recipe {i}"
        await repo.create(RecipeCreate(**data))
    
    # Get with pagination
    result = await repo.get_all(skip=2, limit=2)
    
    assert len(result) == 2


@pytest.mark.asyncio
async def test_repository_get_all_with_filters(test_db):
    """Test filtering recipes"""
    repo = RecipeRepository()
    
    # Create recipes with different cuisines
    italian_data = {
        "title": "Pasta",
        "ingredients": ["pasta", "tomato"],
        "preparation": "Cook pasta and add tomato sauce",
        "cooking_time": 20,
        "difficulty": "easy",
        "cuisine": "Italian"
    }
    
    french_data = {
        "title": "Croissant",
        "ingredients": ["flour", "butter"],
        "preparation": "Make croissant dough and bake",
        "cooking_time": 60,
        "difficulty": "hard",
        "cuisine": "French"
    }
    
    await repo.create(RecipeCreate(**italian_data))
    await repo.create(RecipeCreate(**french_data))
    
    # Filter by cuisine
    filters = RecipeFilter(cuisine="Italian")
    result = await repo.get_all(filters=filters)
    
    assert len(result) == 1
    assert result[0].cuisine == "Italian"


@pytest.mark.asyncio
async def test_repository_update(test_db, mock_recipe_data):
    """Test updating a recipe"""
    repo = RecipeRepository()
    recipe_create = RecipeCreate(**mock_recipe_data)
    
    # Create recipe
    created = await repo.create(recipe_create)
    
    # Update it
    update_data = RecipeUpdate(title="Updated Title", difficulty=Difficulty.HARD)
    result = await repo.update(created.id, update_data)
    
    assert result is not None
    assert result.title == "Updated Title"
    assert result.difficulty == Difficulty.HARD
    assert result.cuisine == mock_recipe_data["cuisine"]  # unchanged


@pytest.mark.asyncio
async def test_repository_delete(test_db, mock_recipe_data):
    """Test deleting a recipe"""
    repo = RecipeRepository()
    recipe_create = RecipeCreate(**mock_recipe_data)
    
    # Create recipe
    created = await repo.create(recipe_create)
    
    # Delete it
    result = await repo.delete(created.id)
    
    assert result is True
    
    # Verify it's deleted
    deleted = await repo.get_by_id(created.id)
    assert deleted is None


@pytest.mark.asyncio
async def test_repository_search(test_db):
    """Test searching recipes"""
    repo = RecipeRepository()
    
    # Create recipes
    chocolate_data = {
        "title": "Chocolate Cake",
        "ingredients": ["chocolate", "flour", "sugar"],
        "preparation": "Mix and bake chocolate cake",
        "cooking_time": 45,
        "difficulty": "medium",
        "cuisine": "Dessert"
    }
    
    vanilla_data = {
        "title": "Vanilla Ice Cream",
        "ingredients": ["milk", "vanilla", "sugar"],
        "preparation": "Mix and freeze vanilla ice cream",
        "cooking_time": 30,
        "difficulty": "easy",
        "cuisine": "Dessert"
    }
    
    await repo.create(RecipeCreate(**chocolate_data))
    await repo.create(RecipeCreate(**vanilla_data))
    
    # Search for chocolate
    result = await repo.search("chocolate")
    
    assert len(result) >= 1
    assert any("chocolate" in r.title.lower() or "chocolate" in str(r.ingredients).lower() for r in result)


@pytest.mark.asyncio
async def test_repository_get_cuisines(test_db):
    """Test getting unique cuisines"""
    repo = RecipeRepository()
    
    # Create recipes with different cuisines
    cuisines = ["Italian", "French", "Japanese"]
    for cuisine in cuisines:
        data = {
            "title": f"{cuisine} Recipe",
            "ingredients": ["test"],
            "preparation": "Test preparation steps",
            "cooking_time": 30,
            "difficulty": "easy",
            "cuisine": cuisine
        }
        await repo.create(RecipeCreate(**data))
    
    result = await repo.get_cuisines()
    
    assert isinstance(result, list)
    assert len(result) == 3
    assert set(result) == set(cuisines)


@pytest.mark.asyncio
async def test_repository_get_ingredients(test_db):
    """Test getting unique ingredients"""
    repo = RecipeRepository()
    
    # Create recipes with different ingredients
    data = {
        "title": "Test Recipe",
        "ingredients": ["flour", "sugar", "eggs"],
        "preparation": "Test preparation steps",
        "cooking_time": 30,
        "difficulty": "easy",
        "cuisine": "Test"
    }
    await repo.create(RecipeCreate(**data))
    
    result = await repo.get_ingredients()
    
    assert isinstance(result, list)
    assert len(result) >= 3
    assert "flour" in result
    assert "sugar" in result
    assert "eggs" in result


@pytest.mark.asyncio
async def test_repository_count(test_db, mock_recipe_data):
    """Test counting recipes"""
    repo = RecipeRepository()
    
    # Create recipes
    for i in range(3):
        data = mock_recipe_data.copy()
        data["title"] = f"Recipe {i}"
        await repo.create(RecipeCreate(**data))
    
    result = await repo.count()
    
    assert result == 3


@pytest.mark.asyncio
async def test_repository_count_with_filters(test_db):
    """Test counting recipes with filters"""
    repo = RecipeRepository()
    
    # Create recipes
    italian_data = {
        "title": "Pasta",
        "ingredients": ["pasta"],
        "preparation": "Cook pasta",
        "cooking_time": 20,
        "difficulty": "easy",
        "cuisine": "Italian"
    }
    
    french_data = {
        "title": "Croissant",
        "ingredients": ["flour"],
        "preparation": "Bake croissant",
        "cooking_time": 60,
        "difficulty": "hard",
        "cuisine": "French"
    }
    
    await repo.create(RecipeCreate(**italian_data))
    await repo.create(RecipeCreate(**french_data))
    
    # Count with filter
    filters = RecipeFilter(cuisine="Italian")
    result = await repo.count(filters)
    
    assert result == 1
