"""
API integration tests using httpx.AsyncClient
This approach properly handles async database operations
"""
import pytest
import httpx
from httpx import AsyncClient, ASGITransport


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint"""
    from main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["message"] == "Recipe Finder API"


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint"""
    from main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_recipe(test_db):
    """Test creating a recipe"""
    from main import app
    
    recipe_data = {
        "title": "Test Recipe",
        "ingredients": ["ingredient1", "ingredient2"],
        "preparation": "This is a test preparation with more than 10 characters",
        "cooking_time": 30,
        "difficulty": "easy",
        "cuisine": "Test Cuisine",
        "servings": 4,
        "tags": ["test", "recipe"]
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/recipes/", json=recipe_data)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == recipe_data["title"]
        assert data["difficulty"] == recipe_data["difficulty"]
        assert "id" in data


@pytest.mark.asyncio
async def test_get_recipes(test_db):
    """Test getting recipes"""
    from main import app
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/recipes/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_recipe_by_id(test_db):
    """Test getting a recipe by ID"""
    from main import app
    
    recipe_data = {
        "title": "Test Recipe for ID",
        "ingredients": ["ingredient1"],
        "preparation": "This is a test preparation with more than 10 characters",
        "cooking_time": 20,
        "difficulty": "medium",
        "cuisine": "Test Cuisine"
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create recipe
        create_response = await client.post("/api/recipes/", json=recipe_data)
        recipe_id = create_response.json()["id"]
        
        # Get it by ID
        response = await client.get(f"/api/recipes/{recipe_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == recipe_id
        assert data["title"] == recipe_data["title"]


@pytest.mark.asyncio
async def test_update_recipe(test_db):
    """Test updating a recipe"""
    from main import app
    
    recipe_data = {
        "title": "Original Title",
        "ingredients": ["ingredient1"],
        "preparation": "This is a test preparation with more than 10 characters",
        "cooking_time": 20,
        "difficulty": "easy",
        "cuisine": "Test Cuisine"
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create recipe
        create_response = await client.post("/api/recipes/", json=recipe_data)
        recipe_id = create_response.json()["id"]
        
        # Update it
        update_data = {
            "title": "Updated Title",
            "difficulty": "hard"
        }
        
        response = await client.put(f"/api/recipes/{recipe_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["difficulty"] == update_data["difficulty"]


@pytest.mark.asyncio
async def test_delete_recipe(test_db):
    """Test deleting a recipe"""
    from main import app
    
    recipe_data = {
        "title": "Recipe to Delete",
        "ingredients": ["ingredient1"],
        "preparation": "This is a test preparation with more than 10 characters",
        "cooking_time": 20,
        "difficulty": "easy",
        "cuisine": "Test Cuisine"
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create recipe
        create_response = await client.post("/api/recipes/", json=recipe_data)
        recipe_id = create_response.json()["id"]
        
        # Delete it
        response = await client.delete(f"/api/recipes/{recipe_id}")
        assert response.status_code == 204
        
        # Verify it's deleted
        get_response = await client.get(f"/api/recipes/{recipe_id}")
        assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_filter_recipes_by_cuisine(test_db):
    """Test filtering recipes by cuisine"""
    from main import app
    
    recipes = [
        {
            "title": "Italian Recipe",
            "ingredients": ["pasta"],
            "preparation": "This is a test preparation with more than 10 characters",
            "cooking_time": 20,
            "difficulty": "easy",
            "cuisine": "Italian"
        },
        {
            "title": "French Recipe",
            "ingredients": ["butter"],
            "preparation": "This is a test preparation with more than 10 characters",
            "cooking_time": 30,
            "difficulty": "medium",
            "cuisine": "French"
        }
    ]
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create recipes
        for recipe in recipes:
            await client.post("/api/recipes/", json=recipe)
        
        # Filter by Italian cuisine
        response = await client.get("/api/recipes/?cuisine=Italian")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert all(recipe["cuisine"] == "Italian" for recipe in data)


@pytest.mark.asyncio
async def test_search_recipes(test_db):
    """Test searching recipes by text"""
    from main import app
    
    recipe_data = {
        "title": "Delicious Chocolate Cake",
        "ingredients": ["chocolate", "flour", "sugar"],
        "preparation": "This is a delicious chocolate cake recipe with more than 10 characters",
        "cooking_time": 45,
        "difficulty": "medium",
        "cuisine": "Dessert"
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create recipe
        await client.post("/api/recipes/", json=recipe_data)
        
        # Search for chocolate
        response = await client.get("/api/recipes/?q=chocolate")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_cuisines(test_db):
    """Test getting available cuisines"""
    from main import app
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/recipes/meta/cuisines")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_ingredients(test_db):
    """Test getting available ingredients"""
    from main import app
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/recipes/meta/ingredients")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


@pytest.mark.asyncio
async def test_recipe_validation():
    """Test recipe validation"""
    from main import app
    
    invalid_recipe = {
        "title": "Test",
        # Missing required fields
    }
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/recipes/", json=invalid_recipe)
        assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_recipe_not_found(test_db):
    """Test getting non-existent recipe"""
    from main import app
    
    fake_id = "550e8400-e29b-41d4-a716-446655440000"  # Valid UUID format
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(f"/api/recipes/{fake_id}")
        assert response.status_code == 404
