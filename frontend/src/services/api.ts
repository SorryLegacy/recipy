import axios, { AxiosResponse } from 'axios';
import { Recipe, RecipeCreate, RecipeUpdate, RecipeFilters } from '../types';
import { authService } from './auth';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
    
    const token = authService.getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    console.error('API Error:', error.response?.data || error.message);
    
    if (error.response?.status === 401 && authService.isAuthenticated()) {
      try {
        const refreshed = await authService.refreshToken();
        if (refreshed) {
          const token = authService.getToken();
          if (token) {
            error.config.headers.Authorization = `Bearer ${token}`;
            return api.request(error.config);
          }
        }
      } catch (refreshError) {
        console.error('Token refresh failed:', refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

export const recipeService = {
  getRecipes: async (
    skip: number = 0,
    limit: number = 100,
    filters?: RecipeFilters,
    searchTerm?: string
  ): Promise<Recipe[]> => {
    const params = new URLSearchParams();
    params.append('skip', skip.toString());
    params.append('limit', limit.toString());

    if (searchTerm) {
      params.append('q', searchTerm);
    }

    if (filters) {
      if (filters.cuisine) params.append('cuisine', filters.cuisine);
      if (filters.difficulty) params.append('difficulty', filters.difficulty);
      if (filters.cooking_time_min) params.append('cooking_time_min', filters.cooking_time_min.toString());
      if (filters.cooking_time_max) params.append('cooking_time_max', filters.cooking_time_max.toString());
      if (filters.include_ingredients?.length) params.append('include', filters.include_ingredients.join(','));
      if (filters.exclude_ingredients?.length) params.append('exclude', filters.exclude_ingredients.join(','));
      if (filters.tags?.length) params.append('tags', filters.tags.join(','));
    }

    const response: AxiosResponse<Recipe[]> = await api.get(`/api/recipes?${params.toString()}`);
    return response.data;
  },

  getRecipe: async (id: string): Promise<Recipe> => {
    const response: AxiosResponse<Recipe> = await api.get(`/api/recipes/${id}`);
    return response.data;
  },

  createRecipe: async (recipe: RecipeCreate): Promise<Recipe> => {
    const response: AxiosResponse<Recipe> = await api.post('/api/recipes', recipe);
    return response.data;
  },

  updateRecipe: async (id: string, recipe: RecipeUpdate): Promise<Recipe> => {
    const response: AxiosResponse<Recipe> = await api.put(`/api/recipes/${id}`, recipe);
    return response.data;
  },

  deleteRecipe: async (id: string): Promise<void> => {
    await api.delete(`/api/recipes/${id}`);
  },

  getCuisines: async (): Promise<string[]> => {
    const response: AxiosResponse<string[]> = await api.get('/api/recipes/meta/cuisines');
    return response.data;
  },

  getIngredients: async (): Promise<string[]> => {
    const response: AxiosResponse<string[]> = await api.get('/api/recipes/meta/ingredients');
    return response.data;
  },

  getRecipeCount: async (filters?: RecipeFilters): Promise<number> => {
    const params = new URLSearchParams();

    if (filters) {
      if (filters.cuisine) params.append('cuisine', filters.cuisine);
      if (filters.difficulty) params.append('difficulty', filters.difficulty);
      if (filters.cooking_time_min) params.append('cooking_time_min', filters.cooking_time_min.toString());
      if (filters.cooking_time_max) params.append('cooking_time_max', filters.cooking_time_max.toString());
      if (filters.include_ingredients?.length) params.append('include', filters.include_ingredients.join(','));
      if (filters.exclude_ingredients?.length) params.append('exclude', filters.exclude_ingredients.join(','));
      if (filters.tags?.length) params.append('tags', filters.tags.join(','));
    }

    const response: AxiosResponse<{ count: number }> = await api.get(`/api/recipes/meta/count?${params.toString()}`);
    return response.data.count;
  },
};

export const authApiService = {
  getCurrentUser: async (): Promise<any> => {
    const response: AxiosResponse<any> = await api.get('/api/auth/me');
    return response.data;
  },

  checkAuth: async (): Promise<boolean> => {
    try {
      await api.get('/api/auth/check');
      return true;
    } catch (error) {
      return false;
    }
  },
};

export default api;
