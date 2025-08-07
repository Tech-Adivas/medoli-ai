import React, { createContext, useContext, useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface Colors {
  primary: string;
  secondary: string;
  success: string;
  warning: string;
  error: string;
  background: string;
  surface: string;
  text: string;
  textSecondary: string;
  border: string;
  disabled: string;
}

interface Theme {
  colors: Colors;
  spacing: {
    xs: number;
    sm: number;
    md: number;
    lg: number;
    xl: number;
  };
  borderRadius: {
    sm: number;
    md: number;
    lg: number;
    xl: number;
  };
  fontSize: {
    xs: number;
    sm: number;
    md: number;
    lg: number;
    xl: number;
    xxl: number;
  };
  iconSize: {
    sm: number;
    md: number;
    lg: number;
    xl: number;
    xxl: number;
  };
  isAccessibilityMode: boolean;
  isLargeIcons: boolean;
  isHighContrast: boolean;
}

interface ThemeContextType {
  theme: Theme;
  toggleAccessibilityMode: () => void;
  toggleLargeIcons: () => void;
  toggleHighContrast: () => void;
  setLanguage: (language: string) => void;
  currentLanguage: string;
}

const lightColors: Colors = {
  primary: '#2563EB',
  secondary: '#7C3AED',
  success: '#059669',
  warning: '#D97706',
  error: '#DC2626',
  background: '#FFFFFF',
  surface: '#F8FAFC',
  text: '#1F2937',
  textSecondary: '#6B7280',
  border: '#E5E7EB',
  disabled: '#9CA3AF',
};

const darkColors: Colors = {
  primary: '#3B82F6',
  secondary: '#8B5CF6',
  success: '#10B981',
  warning: '#F59E0B',
  error: '#EF4444',
  background: '#111827',
  surface: '#1F2937',
  text: '#F9FAFB',
  textSecondary: '#D1D5DB',
  border: '#374151',
  disabled: '#6B7280',
};

const highContrastColors: Colors = {
  primary: '#000000',
  secondary: '#000000',
  success: '#000000',
  warning: '#000000',
  error: '#000000',
  background: '#FFFFFF',
  surface: '#FFFFFF',
  text: '#000000',
  textSecondary: '#000000',
  border: '#000000',
  disabled: '#666666',
};

const defaultTheme: Theme = {
  colors: lightColors,
  spacing: {
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
  },
  borderRadius: {
    sm: 4,
    md: 8,
    lg: 12,
    xl: 16,
  },
  fontSize: {
    xs: 12,
    sm: 14,
    md: 16,
    lg: 18,
    xl: 20,
    xxl: 24,
  },
  iconSize: {
    sm: 16,
    md: 24,
    lg: 32,
    xl: 48,
    xxl: 64,
  },
  isAccessibilityMode: false,
  isLargeIcons: false,
  isHighContrast: false,
};

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<Theme>(defaultTheme);
  const [currentLanguage, setCurrentLanguage] = useState('en');

  useEffect(() => {
    loadThemeSettings();
  }, []);

  const loadThemeSettings = async () => {
    try {
      const settings = await AsyncStorage.getItem('themeSettings');
      if (settings) {
        const parsedSettings = JSON.parse(settings);
        setTheme(prevTheme => ({
          ...prevTheme,
          isAccessibilityMode: parsedSettings.isAccessibilityMode || false,
          isLargeIcons: parsedSettings.isLargeIcons || false,
          isHighContrast: parsedSettings.isHighContrast || false,
        }));
        setCurrentLanguage(parsedSettings.language || 'en');
      }
    } catch (error) {
      console.error('Error loading theme settings:', error);
    }
  };

  const saveThemeSettings = async (newSettings: Partial<Theme>) => {
    try {
      const settings = {
        isAccessibilityMode: newSettings.isAccessibilityMode || theme.isAccessibilityMode,
        isLargeIcons: newSettings.isLargeIcons || theme.isLargeIcons,
        isHighContrast: newSettings.isHighContrast || theme.isHighContrast,
        language: currentLanguage,
      };
      await AsyncStorage.setItem('themeSettings', JSON.stringify(settings));
    } catch (error) {
      console.error('Error saving theme settings:', error);
    }
  };

  const getColors = (): Colors => {
    if (theme.isHighContrast) {
      return highContrastColors;
    }
    // For now, always use light theme
    // In a real app, you'd detect system theme or user preference
    return lightColors;
  };

  const toggleAccessibilityMode = () => {
    const newAccessibilityMode = !theme.isAccessibilityMode;
    const newTheme = {
      ...theme,
      isAccessibilityMode: newAccessibilityMode,
      colors: getColors(),
      fontSize: newAccessibilityMode ? {
        xs: 16,
        sm: 18,
        md: 20,
        lg: 22,
        xl: 24,
        xxl: 28,
      } : defaultTheme.fontSize,
      iconSize: newAccessibilityMode ? {
        sm: 24,
        md: 32,
        lg: 40,
        xl: 56,
        xxl: 72,
      } : defaultTheme.iconSize,
    };
    setTheme(newTheme);
    saveThemeSettings({ isAccessibilityMode: newAccessibilityMode });
  };

  const toggleLargeIcons = () => {
    const newLargeIcons = !theme.isLargeIcons;
    const newTheme = {
      ...theme,
      isLargeIcons: newLargeIcons,
      iconSize: newLargeIcons ? {
        sm: 32,
        md: 40,
        lg: 48,
        xl: 64,
        xxl: 80,
      } : defaultTheme.iconSize,
    };
    setTheme(newTheme);
    saveThemeSettings({ isLargeIcons: newLargeIcons });
  };

  const toggleHighContrast = () => {
    const newHighContrast = !theme.isHighContrast;
    const newTheme = {
      ...theme,
      isHighContrast: newHighContrast,
      colors: getColors(),
    };
    setTheme(newTheme);
    saveThemeSettings({ isHighContrast: newHighContrast });
  };

  const setLanguage = (language: string) => {
    setCurrentLanguage(language);
    saveThemeSettings({});
  };

  const value: ThemeContextType = {
    theme,
    toggleAccessibilityMode,
    toggleLargeIcons,
    toggleHighContrast,
    setLanguage,
    currentLanguage,
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
}; 