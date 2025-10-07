"""
Pytest configuration and fixtures
"""
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
import os
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture(scope="session")
def anyio_backend():
    """Use asyncio backend for async tests"""
    return "asyncio"


@pytest_asyncio.fixture(scope="function")
async def test_db():
    """
    Setup test database connection
    Uses separate test database on port 27018
    """
    from app.database import db, connect_to_mongo, close_mongo_connection
    
    # Set test database URL
    original_url = os.environ.get("MONGODB_URL")
    os.environ["MONGODB_URL"] = "mongodb://localhost:27018/recipe_finder_test"
    
    # Connect to test database
    await connect_to_mongo()
    
    # Clean up before tests
    if db.database is not None:
        await db.database.recipes.delete_many({})
    
    yield db.database
    
    # Clean up after tests
    if db.database is not None:
        await db.database.recipes.delete_many({})
    
    # Close connection
    await close_mongo_connection()
    
    # Restore original URL
    if original_url:
        os.environ["MONGODB_URL"] = original_url
    else:
        os.environ.pop("MONGODB_URL", None)


@pytest.fixture(scope="function", autouse=True)
def setup_test_env():
    """Setup test environment before each test"""
    import os
    original_url = os.environ.get("MONGODB_URL")
    os.environ["MONGODB_URL"] = "mongodb://localhost:27018/recipe_finder_test"
    yield
    if original_url:
        os.environ["MONGODB_URL"] = original_url
    else:
        os.environ.pop("MONGODB_URL", None)


@pytest_asyncio.fixture(scope="module", autouse=True)
async def setup_db_for_api_tests():
    """Setup database connection once for all API tests"""
    from app.database import connect_to_mongo, close_mongo_connection
    import os
    
    # Set test database URL
    original_url = os.environ.get("MONGODB_URL")
    os.environ["MONGODB_URL"] = "mongodb://localhost:27018/recipe_finder_test"
    
    # Connect to database
    await connect_to_mongo()
    
    yield
    
    # Close connection after all tests
    await close_mongo_connection()
    
    # Restore original URL
    if original_url:
        os.environ["MONGODB_URL"] = original_url
    else:
        os.environ.pop("MONGODB_URL", None)


@pytest.fixture(autouse=True)
def mock_auth():
    """Mock authentication for all tests"""
    from main import app
    from app.auth import get_current_user, require_user_or_admin, require_admin
    
    async def mock_get_current_user():
        return {
            "sub": "test-user-id",
            "preferred_username": "testuser",
            "email": "test@example.com",
            "realm_access": {"roles": ["user", "admin"]}
        }
    
    async def mock_require_user_or_admin():
        return await mock_get_current_user()
    
    async def mock_require_admin():
        return await mock_get_current_user()
    
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[require_user_or_admin] = mock_require_user_or_admin
    app.dependency_overrides[require_admin] = mock_require_admin
    
    yield
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def client():
    """
    Create FastAPI test client with mocked authentication and services
    """
    from main import app
    from app.auth import get_current_user, require_user_or_admin, require_admin
    from app.dependencies import get_recipe_service
    from app.services import RecipeService
    from app.repositories.recipe_repository import RecipeRepository
    
    # Mock authentication dependencies
    async def mock_get_current_user():
        return {
            "sub": "test-user-id",
            "preferred_username": "testuser",
            "email": "test@example.com",
            "realm_access": {"roles": ["user", "admin"]}
        }
    
    async def mock_require_user_or_admin():
        return await mock_get_current_user()
    
    async def mock_require_admin():
        return await mock_get_current_user()
    
    # Mock service with real repository (will connect to test DB)
    def mock_get_recipe_service():
        repository = RecipeRepository()
        return RecipeService(repository)
    
    # Override dependencies
    app.dependency_overrides[get_current_user] = mock_get_current_user
    app.dependency_overrides[require_user_or_admin] = mock_require_user_or_admin
    app.dependency_overrides[require_admin] = mock_require_admin
    app.dependency_overrides[get_recipe_service] = mock_get_recipe_service
    
    # Use TestClient
    test_client = TestClient(app)
    
    yield test_client
    
    # Clear overrides
    app.dependency_overrides.clear()


@pytest.fixture
def mock_recipe_data():
    """Sample recipe data for testing"""
    return {
        "title": "Test Recipe",
        "ingredients": ["ingredient1", "ingredient2", "ingredient3"],
        "preparation": "This is a test preparation with more than 10 characters for validation",
        "cooking_time": 30,
        "difficulty": "easy",
        "cuisine": "Test Cuisine",
        "servings": 4,
        "tags": ["test", "recipe"]
    }


@pytest.fixture
def mock_recipe_repository():
    """Mock recipe repository for unit testing"""
    from app.interfaces.repository import RecipeRepositoryInterface
    from app.models import Recipe
    from unittest.mock import AsyncMock
    import uuid
    from datetime import datetime, timezone
    
    mock_repo = AsyncMock(spec=RecipeRepositoryInterface)
    
    # Configure default return values
    mock_recipe = Recipe(
        id=str(uuid.uuid4()),
        title="Test Recipe",
        ingredients=["test"],
        preparation="Test preparation",
        cooking_time=30,
        difficulty="easy",
        cuisine="Test",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    
    mock_repo.create.return_value = mock_recipe
    mock_repo.get_by_id.return_value = mock_recipe
    mock_repo.get_all.return_value = [mock_recipe]
    mock_repo.update.return_value = mock_recipe
    mock_repo.delete.return_value = True
    mock_repo.search.return_value = [mock_recipe]
    mock_repo.get_cuisines.return_value = ["Test", "Italian", "French"]
    mock_repo.get_ingredients.return_value = ["ingredient1", "ingredient2"]
    mock_repo.count.return_value = 1
    
    return mock_repo


@pytest.fixture
def mock_recipe_service(mock_recipe_repository):
    """Mock recipe service for testing"""
    from app.services import RecipeService
    return RecipeService(mock_recipe_repository)
