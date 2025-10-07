from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime
import uuid


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class RecipeBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    ingredients: List[str] = Field(..., min_length=1)
    preparation: str = Field(..., min_length=10)
    cooking_time: int = Field(..., gt=0, description="Cooking time in minutes")
    difficulty: Difficulty
    cuisine: str = Field(..., min_length=2, max_length=50)
    servings: Optional[int] = Field(None, gt=0, description="Number of servings")
    tags: Optional[List[str]] = Field(default_factory=list, description="Recipe tags")
    image_url: Optional[str] = Field(None, description="URL to recipe image")


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    ingredients: Optional[List[str]] = Field(None, min_length=1)
    preparation: Optional[str] = Field(None, min_length=10)
    cooking_time: Optional[int] = Field(None, gt=0)
    difficulty: Optional[Difficulty] = None
    cuisine: Optional[str] = Field(None, min_length=2, max_length=50)
    servings: Optional[int] = Field(None, gt=0)
    tags: Optional[List[str]] = None
    image_url: Optional[str] = None


class Recipe(RecipeBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime | None = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default_factory=datetime.utcnow)


class RecipeResponse(Recipe):
    pass


class RecipeFilter(BaseModel):
    cuisine: Optional[str] = None
    difficulty: Optional[Difficulty] = None
    cooking_time_max: Optional[int] = Field(None, gt=0)
    cooking_time_min: Optional[int] = Field(None, gt=0)
    include_ingredients: Optional[List[str]] = None
    exclude_ingredients: Optional[List[str]] = None
    tags: Optional[List[str]] = None
