export interface Recipe {
  id: string;
  title: string;
  ingredients: string[];
  preparation: string;
  cooking_time: number;
  difficulty: 'easy' | 'medium' | 'hard';
  cuisine: string;
  servings?: number;
  tags?: string[];
  image_url?: string;
  created_at: string;
  updated_at: string;
}

export interface RecipeCreate {
  title: string;
  ingredients: string[];
  preparation: string;
  cooking_time: number;
  difficulty: 'easy' | 'medium' | 'hard';
  cuisine: string;
  servings?: number;
  tags?: string[];
  image_url?: string;
}

export interface RecipeUpdate {
  title?: string;
  ingredients?: string[];
  preparation?: string;
  cooking_time?: number;
  difficulty?: 'easy' | 'medium' | 'hard';
  cuisine?: string;
  servings?: number;
  tags?: string[];
  image_url?: string;
}

export interface RecipeFilters {
  cuisine?: string;
  difficulty?: 'easy' | 'medium' | 'hard';
  cooking_time_min?: number;
  cooking_time_max?: number;
  include_ingredients?: string[];
  exclude_ingredients?: string[];
  tags?: string[];
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
}

