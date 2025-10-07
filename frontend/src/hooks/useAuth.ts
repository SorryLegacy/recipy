import { useState, useEffect } from 'react';
import { authService, AuthState } from '../services/auth';

export const useAuth = () => {
  const [authState, setAuthState] = useState<AuthState>(authService.getAuthState());

  useEffect(() => {
    const unsubscribe = authService.subscribe(setAuthState);

    return unsubscribe;
  }, []);

  const login = async (username: string, password: string) => {
    try {
      await authService.login(username, password);
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      await authService.logout();
    } catch (error) {
      console.error('Logout error:', error);
      throw error;
    }
  };

  const refreshToken = async () => {
    try {
      return await authService.refreshToken();
    } catch (error) {
      console.error('Token refresh error:', error);
      throw error;
    }
  };

  const hasRole = (role: string) => {
    return authService.hasRole(role);
  };

  const getUserProfile = async () => {
    try {
      return await authService.getUserProfile();
    } catch (error) {
      console.error('Get user profile error:', error);
      throw error;
    }
  };

  return {
    ...authState,
    login,
    logout,
    refreshToken,
    hasRole,
    getUserProfile,
  };
};
