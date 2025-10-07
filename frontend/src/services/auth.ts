const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export interface AuthState {
  isAuthenticated: boolean;
  token: string | null;
  user: {
    id: string;
    username: string;
    email?: string;
    roles: string[];
  } | null;
  isLoading: boolean;
}

class AuthService {
  private authState: AuthState = {
    isAuthenticated: false,
    token: null,
    user: null,
    isLoading: true,
  };

  private listeners: ((state: AuthState) => void)[] = [];

  constructor() {
    this.initializeAuth();
  }

  private async initializeAuth(): Promise<void> {
    try {
      const token = localStorage.getItem('auth_token');
      if (token) {
        const isValid = await this.verifyToken(token);
        if (isValid) {
          this.authState = {
            isAuthenticated: true,
            token: token,
            user: JSON.parse(localStorage.getItem('auth_user') || '{}'),
            isLoading: false,
          };
        } else {
          this.clearAuth();
        }
      } else {
        this.authState = {
          isAuthenticated: false,
          token: null,
          user: null,
          isLoading: false,
        };
      }
    } catch (error) {
      console.error('Auth initialization failed:', error);
      this.clearAuth();
    }

    this.notifyListeners();
  }

  private async verifyToken(token: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
      });
      return response.ok;
    } catch (error) {
      console.error('Token verification failed:', error);
      return false;
    }
  }

  private clearAuth(): void {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
    this.authState = {
      isAuthenticated: false,
      token: null,
      user: null,
      isLoading: false,
    };
  }

  async login(username: string, password: string): Promise<void> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
      });

      if (!response.ok) {
        throw new Error('Login failed');
      }

      const data = await response.json();
      
      localStorage.setItem('auth_token', data.token);
      localStorage.setItem('auth_user', JSON.stringify(data.user));
      
      this.authState = {
        isAuthenticated: true,
        token: data.token,
        user: data.user,
        isLoading: false,
      };

      this.notifyListeners();
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  }

  async logout(): Promise<void> {
    try {
      if (this.authState.token) {
        await fetch(`${API_BASE_URL}/api/auth/logout`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${this.authState.token}`,
          },
        });
      }
    } catch (error) {
      console.error('Logout request failed:', error);
    } finally {
      this.clearAuth();
      this.notifyListeners();
    }
  }

  getAuthState(): AuthState {
    return { ...this.authState };
  }

  getToken(): string | null {
    return this.authState.token;
  }

  hasRole(role: string): boolean {
    const roles = this.authState.user?.roles;
    return Array.isArray(roles) && roles.indexOf(role) !== -1;
  }

  isAuthenticated(): boolean {
    return this.authState.isAuthenticated;
  }

  async refreshToken(): Promise<boolean> {
    try {
      if (!this.authState.token) {
        return false;
      }

      const response = await fetch(`${API_BASE_URL}/api/auth/refresh`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${this.authState.token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('auth_token', data.token);
        this.authState.token = data.token;
        this.notifyListeners();
        return true;
      }
      return false;
    } catch (error) {
      console.error('Token refresh failed:', error);
      return false;
    }
  }

  subscribe(listener: (state: AuthState) => void): () => void {
    this.listeners.push(listener);
    
    return () => {
      const index = this.listeners.indexOf(listener);
      if (index > -1) {
        this.listeners.splice(index, 1);
      }
    };
  }

  private notifyListeners(): void {
    this.listeners.forEach(listener => listener(this.getAuthState()));
  }

  async getUserProfile(): Promise<any> {
    if (!this.isAuthenticated()) {
      throw new Error('User is not authenticated');
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/profile`, {
        headers: {
          'Authorization': `Bearer ${this.authState.token}`,
        },
      });

      if (!response.ok) {
        throw new Error('Failed to load user profile');
      }

      return await response.json();
    } catch (error) {
      console.error('Failed to load user profile:', error);
      throw error;
    }
  }
}

export const authService = new AuthService();
