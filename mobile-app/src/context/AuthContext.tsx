import React, { createContext, useContext, useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Alert } from 'react-native';

interface User {
  id: string;
  phone: string;
  name: string;
  email?: string;
  role: 'individual' | 'business' | 'agent' | 'admin';
  kycStatus: 'not_started' | 'pending' | 'verified' | 'rejected';
  trustLevel: 'new' | 'verified' | 'trusted' | 'premium';
  trustScore: number;
  language: string;
  location?: {
    lat: number;
    lng: number;
    address: string;
  };
  createdAt: string;
  lastLogin: string;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (phone: string, otp: string) => Promise<boolean>;
  register: (userData: Partial<User>) => Promise<boolean>;
  logout: () => Promise<void>;
  updateProfile: (data: Partial<User>) => Promise<void>;
  updateKYCStatus: (status: User['kycStatus']) => Promise<void>;
  updateTrustScore: (score: number) => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadUserFromStorage();
  }, []);

  const loadUserFromStorage = async () => {
    try {
      const userData = await AsyncStorage.getItem('user');
      if (userData) {
        const parsedUser = JSON.parse(userData);
        setUser(parsedUser);
      }
    } catch (error) {
      console.error('Error loading user from storage:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const saveUserToStorage = async (userData: User) => {
    try {
      await AsyncStorage.setItem('user', JSON.stringify(userData));
    } catch (error) {
      console.error('Error saving user to storage:', error);
    }
  };

  const login = async (phone: string, otp: string): Promise<boolean> => {
    try {
      setIsLoading(true);
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Mock user data - in real app, this would come from API
      const mockUser: User = {
        id: 'user_' + Date.now(),
        phone,
        name: 'User',
        role: 'individual',
        kycStatus: 'not_started',
        trustLevel: 'new',
        trustScore: 0,
        language: 'en',
        createdAt: new Date().toISOString(),
        lastLogin: new Date().toISOString(),
      };

      setUser(mockUser);
      await saveUserToStorage(mockUser);
      
      return true;
    } catch (error) {
      console.error('Login error:', error);
      Alert.alert('Login Failed', 'Please check your OTP and try again.');
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const register = async (userData: Partial<User>): Promise<boolean> => {
    try {
      setIsLoading(true);
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const newUser: User = {
        id: 'user_' + Date.now(),
        phone: userData.phone || '',
        name: userData.name || 'User',
        email: userData.email,
        role: userData.role || 'individual',
        kycStatus: 'not_started',
        trustLevel: 'new',
        trustScore: 0,
        language: userData.language || 'en',
        location: userData.location,
        createdAt: new Date().toISOString(),
        lastLogin: new Date().toISOString(),
      };

      setUser(newUser);
      await saveUserToStorage(newUser);
      
      return true;
    } catch (error) {
      console.error('Registration error:', error);
      Alert.alert('Registration Failed', 'Please try again.');
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async (): Promise<void> => {
    try {
      setUser(null);
      await AsyncStorage.removeItem('user');
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const updateProfile = async (data: Partial<User>): Promise<void> => {
    if (!user) return;
    
    try {
      const updatedUser = { ...user, ...data };
      setUser(updatedUser);
      await saveUserToStorage(updatedUser);
    } catch (error) {
      console.error('Profile update error:', error);
      throw error;
    }
  };

  const updateKYCStatus = async (status: User['kycStatus']): Promise<void> => {
    if (!user) return;
    
    try {
      const updatedUser = { ...user, kycStatus: status };
      setUser(updatedUser);
      await saveUserToStorage(updatedUser);
    } catch (error) {
      console.error('KYC status update error:', error);
      throw error;
    }
  };

  const updateTrustScore = async (score: number): Promise<void> => {
    if (!user) return;
    
    try {
      const updatedUser = { ...user, trustScore: score };
      
      // Update trust level based on score
      let trustLevel: User['trustLevel'] = 'new';
      if (score >= 80) trustLevel = 'premium';
      else if (score >= 60) trustLevel = 'trusted';
      else if (score >= 30) trustLevel = 'verified';
      
      updatedUser.trustLevel = trustLevel;
      
      setUser(updatedUser);
      await saveUserToStorage(updatedUser);
    } catch (error) {
      console.error('Trust score update error:', error);
      throw error;
    }
  };

  const refreshUser = async (): Promise<void> => {
    try {
      // In a real app, this would fetch fresh user data from API
      await loadUserFromStorage();
    } catch (error) {
      console.error('User refresh error:', error);
    }
  };

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    register,
    logout,
    updateProfile,
    updateKYCStatus,
    updateTrustScore,
    refreshUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 