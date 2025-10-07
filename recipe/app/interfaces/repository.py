from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from app.models import Recipe, RecipeCreate, RecipeUpdate, RecipeFilter


class BaseRepository(ABC):
    """Base repository interface for database operations"""
    
    @abstractmethod
    async def create(self, data: RecipeCreate) -> Recipe:
        """Create a new entity"""
        pass
    
    @abstractmethod
    async def get_by_id(self, entity_id: str) -> Optional[Recipe]:
        """Get entity by ID"""
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100, filters: Optional[RecipeFilter] = None) -> List[Recipe]:
        """Get all entities with optional filtering"""
        pass
    
    @abstractmethod
    async def update(self, entity_id: str, data: RecipeUpdate) -> Optional[Recipe]:
        """Update entity by ID"""
        pass
    
    @abstractmethod
    async def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        pass
    
    @abstractmethod
    async def count(self, filters: Optional[RecipeFilter] = None) -> int:
        """Count entities with optional filtering"""
        pass


class RecipeRepositoryInterface(BaseRepository):
    """Recipe repository interface with specific methods"""
    
    @abstractmethod
    async def search(self, search_term: str, skip: int = 0, limit: int = 100) -> List[Recipe]:
        """Search recipes by text"""
        pass
    
    @abstractmethod
    async def get_cuisines(self) -> List[str]:
        """Get all unique cuisines"""
        pass
    
    @abstractmethod
    async def get_ingredients(self) -> List[str]:
        """Get all unique ingredients"""
        pass

