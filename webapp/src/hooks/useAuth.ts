import { useState, useEffect, useCallback } from 'react';
import { authService, User, LoginRequest, RegisterFormData } from '../services/auth';

export interface UseAuthReturn {
  user: User | null;
  isLoading: boolean;
  error: string | null;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<boolean>;
  register: (credentials: RegisterFormData) => Promise<boolean>;
  logout: () => void;
  isBiometricAvailable: () => boolean;
  isFaceIDAvailable: () => boolean;
  hasRole: (role: string) => boolean;
  hasPermission: (permission: string) => boolean;
}

export const useAuth = (): UseAuthReturn => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const login = useCallback(async (credentials: LoginRequest): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await authService.login(credentials);
      if (response.success && response.user) {
        setUser(response.user);
        return true;
      } else {
        setError(response.message || 'Login failed');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Login failed');
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(async (credentials: RegisterFormData): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await authService.register(credentials);
      if (response.success && response.user) {
        setUser(response.user);
        return true;
      } else {
        setError(response.message || 'Registration failed');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Registration failed');
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(() => {
    setUser(null);
    setError(null);
  }, []);

  const isBiometricAvailable = useCallback(() => {
    return authService.isBiometricAvailable();
  }, []);

  const isFaceIDAvailable = useCallback(() => {
    return authService.isFaceIDAvailable();
  }, []);

  const hasRole = useCallback((role: string): boolean => {
    return user?.role === role || false;
  }, [user]);

  const hasPermission = useCallback((permission: string): boolean => {
    return user?.permissions.includes(permission) || false;
  }, [user]);

  return {
    user,
    isLoading,
    error,
    isAuthenticated: !!user,
    login,
    register,
    logout,
    isBiometricAvailable,
    isFaceIDAvailable,
    hasRole,
    hasPermission,
  };
}; 