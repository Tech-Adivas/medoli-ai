import React from 'react';
import { View, Text, StyleSheet, Dimensions } from 'react-native';

const { width, height } = Dimensions.get('window');

// 🎨 Professional Design System for 10M Users
export const DesignSystem = {
  // 🎯 Color Palette
  colors: {
    // Primary Brand Colors
    primary: {
      50: '#EFF6FF',
      100: '#DBEAFE',
      200: '#BFDBFE',
      300: '#93C5FD',
      400: '#60A5FA',
      500: '#3B82F6', // Main Primary
      600: '#2563EB',
      700: '#1D4ED8',
      800: '#1E40AF',
      900: '#1E3A8A',
    },
    
    // Secondary Colors
    secondary: {
      50: '#F0FDF4',
      100: '#DCFCE7',
      200: '#BBF7D0',
      300: '#86EFAC',
      400: '#4ADE80',
      500: '#22C55E', // Main Secondary
      600: '#16A34A',
      700: '#15803D',
      800: '#166534',
      900: '#14532D',
    },
    
    // Accent Colors
    accent: {
      purple: '#8B5CF6',
      pink: '#EC4899',
      orange: '#F97316',
      yellow: '#EAB308',
      teal: '#14B8A6',
      indigo: '#6366F1',
    },
    
    // Neutral Colors
    neutral: {
      50: '#F9FAFB',
      100: '#F3F4F6',
      200: '#E5E7EB',
      300: '#D1D5DB',
      400: '#9CA3AF',
      500: '#6B7280',
      600: '#4B5563',
      700: '#374151',
      800: '#1F2937',
      900: '#111827',
    },
    
    // Semantic Colors
    semantic: {
      success: '#10B981',
      warning: '#F59E0B',
      error: '#EF4444',
      info: '#3B82F6',
    },
    
    // Background Colors
    background: {
      primary: '#FFFFFF',
      secondary: '#F9FAFB',
      tertiary: '#F3F4F6',
      dark: '#111827',
      darkSecondary: '#1F2937',
    },
    
    // Text Colors
    text: {
      primary: '#111827',
      secondary: '#6B7280',
      tertiary: '#9CA3AF',
      inverse: '#FFFFFF',
      disabled: '#D1D5DB',
    },
  },
  
  // 📏 Typography Scale
  typography: {
    // Font Sizes (Responsive)
    sizes: {
      xs: Math.max(10, width * 0.025),
      sm: Math.max(12, width * 0.03),
      base: Math.max(14, width * 0.035),
      lg: Math.max(16, width * 0.04),
      xl: Math.max(18, width * 0.045),
      '2xl': Math.max(20, width * 0.05),
      '3xl': Math.max(24, width * 0.06),
      '4xl': Math.max(30, width * 0.075),
      '5xl': Math.max(36, width * 0.09),
      '6xl': Math.max(48, width * 0.12),
    },
    
    // Font Weights
    weights: {
      thin: '100',
      light: '300',
      normal: '400',
      medium: '500',
      semibold: '600',
      bold: '700',
      extrabold: '800',
      black: '900',
    },
    
    // Line Heights
    lineHeights: {
      tight: 1.25,
      normal: 1.5,
      relaxed: 1.75,
      loose: 2,
    },
  },
  
  // 📐 Spacing Scale
  spacing: {
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
    '2xl': 48,
    '3xl': 64,
    '4xl': 96,
  },
  
  // 🔲 Border Radius
  borderRadius: {
    none: 0,
    sm: 4,
    md: 8,
    lg: 12,
    xl: 16,
    '2xl': 24,
    full: 9999,
  },
  
  // 🌟 Shadows & Elevation
  shadows: {
    sm: {
      shadowColor: '#000',
      shadowOffset: { width: 0, height: 1 },
      shadowOpacity: 0.05,
      shadowRadius: 2,
      elevation: 1,
    },
    md: {
      shadowColor: '#000',
      shadowOffset: { width: 0, height: 2 },
      shadowOpacity: 0.1,
      shadowRadius: 4,
      elevation: 3,
    },
    lg: {
      shadowColor: '#000',
      shadowOffset: { width: 0, height: 4 },
      shadowOpacity: 0.15,
      shadowRadius: 8,
      elevation: 6,
    },
    xl: {
      shadowColor: '#000',
      shadowOffset: { width: 0, height: 8 },
      shadowOpacity: 0.2,
      shadowRadius: 16,
      elevation: 12,
    },
  },
  
  // 🎭 Animation Durations
  animation: {
    fast: 150,
    normal: 300,
    slow: 500,
    slower: 700,
  },
  
  // 📱 Breakpoints (for responsive design)
  breakpoints: {
    sm: 640,
    md: 768,
    lg: 1024,
    xl: 1280,
    '2xl': 1536,
  },
  
  // 🎨 Component Styles
  components: {
    // Button Styles
    button: {
      primary: {
        backgroundColor: '#3B82F6',
        color: '#FFFFFF',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 24,
        fontSize: 16,
        fontWeight: '600',
      },
      secondary: {
        backgroundColor: '#F3F4F6',
        color: '#374151',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 24,
        fontSize: 16,
        fontWeight: '600',
      },
      success: {
        backgroundColor: '#10B981',
        color: '#FFFFFF',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 24,
        fontSize: 16,
        fontWeight: '600',
      },
      danger: {
        backgroundColor: '#EF4444',
        color: '#FFFFFF',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 24,
        fontSize: 16,
        fontWeight: '600',
      },
    },
    
    // Card Styles
    card: {
      default: {
        backgroundColor: '#FFFFFF',
        borderRadius: 12,
        padding: 16,
        ...this.shadows.md,
      },
      elevated: {
        backgroundColor: '#FFFFFF',
        borderRadius: 12,
        padding: 16,
        ...this.shadows.lg,
      },
      outlined: {
        backgroundColor: '#FFFFFF',
        borderRadius: 12,
        padding: 16,
        borderWidth: 1,
        borderColor: '#E5E7EB',
      },
    },
    
    // Input Styles
    input: {
      default: {
        backgroundColor: '#FFFFFF',
        borderWidth: 1,
        borderColor: '#D1D5DB',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 16,
        fontSize: 16,
      },
      focused: {
        backgroundColor: '#FFFFFF',
        borderWidth: 2,
        borderColor: '#3B82F6',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 16,
        fontSize: 16,
      },
      error: {
        backgroundColor: '#FFFFFF',
        borderWidth: 1,
        borderColor: '#EF4444',
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 16,
        fontSize: 16,
      },
    },
  },
};

// 🎯 Professional Typography Components
export const Typography = {
  // Display Text
  Display1: ({ children, style, ...props }: any) => (
    <Text style={[styles.display1, style]} {...props}>
      {children}
    </Text>
  ),
  
  Display2: ({ children, style, ...props }: any) => (
    <Text style={[styles.display2, style]} {...props}>
      {children}
    </Text>
  ),
  
  // Headings
  H1: ({ children, style, ...props }: any) => (
    <Text style={[styles.h1, style]} {...props}>
      {children}
    </Text>
  ),
  
  H2: ({ children, style, ...props }: any) => (
    <Text style={[styles.h2, style]} {...props}>
      {children}
    </Text>
  ),
  
  H3: ({ children, style, ...props }: any) => (
    <Text style={[styles.h3, style]} {...props}>
      {children}
    </Text>
  ),
  
  H4: ({ children, style, ...props }: any) => (
    <Text style={[styles.h4, style]} {...props}>
      {children}
    </Text>
  ),
  
  // Body Text
  Body1: ({ children, style, ...props }: any) => (
    <Text style={[styles.body1, style]} {...props}>
      {children}
    </Text>
  ),
  
  Body2: ({ children, style, ...props }: any) => (
    <Text style={[styles.body2, style]} {...props}>
      {children}
    </Text>
  ),
  
  // Caption Text
  Caption: ({ children, style, ...props }: any) => (
    <Text style={[styles.caption, style]} {...props}>
      {children}
    </Text>
  ),
  
  // Button Text
  Button: ({ children, style, ...props }: any) => (
    <Text style={[styles.button, style]} {...props}>
      {children}
    </Text>
  ),
};

// 🎨 Professional Button Components
export const Button = {
  Primary: ({ children, style, ...props }: any) => (
    <View style={[styles.buttonPrimary, style]} {...props}>
      <Typography.Button style={styles.buttonTextPrimary}>
        {children}
      </Typography.Button>
    </View>
  ),
  
  Secondary: ({ children, style, ...props }: any) => (
    <View style={[styles.buttonSecondary, style]} {...props}>
      <Typography.Button style={styles.buttonTextSecondary}>
        {children}
      </Typography.Button>
    </View>
  ),
  
  Success: ({ children, style, ...props }: any) => (
    <View style={[styles.buttonSuccess, style]} {...props}>
      <Typography.Button style={styles.buttonTextSuccess}>
        {children}
      </Typography.Button>
    </View>
  ),
  
  Danger: ({ children, style, ...props }: any) => (
    <View style={[styles.buttonDanger, style]} {...props}>
      <Typography.Button style={styles.buttonTextDanger}>
        {children}
      </Typography.Button>
    </View>
  ),
};

// 🃏 Professional Card Components
export const Card = {
  Default: ({ children, style, ...props }: any) => (
    <View style={[styles.cardDefault, style]} {...props}>
      {children}
    </View>
  ),
  
  Elevated: ({ children, style, ...props }: any) => (
    <View style={[styles.cardElevated, style]} {...props}>
      {children}
    </View>
  ),
  
  Outlined: ({ children, style, ...props }: any) => (
    <View style={[styles.cardOutlined, style]} {...props}>
      {children}
    </View>
  ),
};

// 🎯 Professional Input Components
export const Input = {
  Default: ({ style, ...props }: any) => (
    <View style={[styles.inputDefault, style]} {...props} />
  ),
  
  Focused: ({ style, ...props }: any) => (
    <View style={[styles.inputFocused, style]} {...props} />
  ),
  
  Error: ({ style, ...props }: any) => (
    <View style={[styles.inputError, style]} {...props} />
  ),
};

// 📐 Professional Spacing Components
export const Spacing = {
  XS: ({ children }: any) => <View style={styles.spacingXS}>{children}</View>,
  SM: ({ children }: any) => <View style={styles.spacingSM}>{children}</View>,
  MD: ({ children }: any) => <View style={styles.spacingMD}>{children}</View>,
  LG: ({ children }: any) => <View style={styles.spacingLG}>{children}</View>,
  XL: ({ children }: any) => <View style={styles.spacingXL}>{children}</View>,
};

// 🎨 Professional Styles
const styles = StyleSheet.create({
  // Typography Styles
  display1: {
    fontSize: DesignSystem.typography.sizes['6xl'],
    fontWeight: DesignSystem.typography.weights.bold,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.tight,
  },
  
  display2: {
    fontSize: DesignSystem.typography.sizes['5xl'],
    fontWeight: DesignSystem.typography.weights.bold,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.tight,
  },
  
  h1: {
    fontSize: DesignSystem.typography.sizes['4xl'],
    fontWeight: DesignSystem.typography.weights.bold,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.tight,
  },
  
  h2: {
    fontSize: DesignSystem.typography.sizes['3xl'],
    fontWeight: DesignSystem.typography.weights.semibold,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.tight,
  },
  
  h3: {
    fontSize: DesignSystem.typography.sizes['2xl'],
    fontWeight: DesignSystem.typography.weights.semibold,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.normal,
  },
  
  h4: {
    fontSize: DesignSystem.typography.sizes.xl,
    fontWeight: DesignSystem.typography.weights.medium,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.normal,
  },
  
  body1: {
    fontSize: DesignSystem.typography.sizes.lg,
    fontWeight: DesignSystem.typography.weights.normal,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.relaxed,
  },
  
  body2: {
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.normal,
    color: DesignSystem.colors.text.primary,
    lineHeight: DesignSystem.typography.lineHeights.relaxed,
  },
  
  caption: {
    fontSize: DesignSystem.typography.sizes.sm,
    fontWeight: DesignSystem.typography.weights.normal,
    color: DesignSystem.colors.text.secondary,
    lineHeight: DesignSystem.typography.lineHeights.normal,
  },
  
  button: {
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.semibold,
    lineHeight: DesignSystem.typography.lineHeights.tight,
  },
  
  // Button Styles
  buttonPrimary: {
    backgroundColor: DesignSystem.colors.primary[500],
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    alignItems: 'center',
    justifyContent: 'center',
    ...DesignSystem.shadows.sm,
  },
  
  buttonSecondary: {
    backgroundColor: DesignSystem.colors.neutral[100],
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: DesignSystem.colors.neutral[300],
  },
  
  buttonSuccess: {
    backgroundColor: DesignSystem.colors.semantic.success,
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    alignItems: 'center',
    justifyContent: 'center',
    ...DesignSystem.shadows.sm,
  },
  
  buttonDanger: {
    backgroundColor: DesignSystem.colors.semantic.error,
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    alignItems: 'center',
    justifyContent: 'center',
    ...DesignSystem.shadows.sm,
  },
  
  buttonTextPrimary: {
    color: DesignSystem.colors.text.inverse,
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.semibold,
  },
  
  buttonTextSecondary: {
    color: DesignSystem.colors.text.primary,
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.semibold,
  },
  
  buttonTextSuccess: {
    color: DesignSystem.colors.text.inverse,
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.semibold,
  },
  
  buttonTextDanger: {
    color: DesignSystem.colors.text.inverse,
    fontSize: DesignSystem.typography.sizes.base,
    fontWeight: DesignSystem.typography.weights.semibold,
  },
  
  // Card Styles
  cardDefault: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderRadius: DesignSystem.borderRadius.lg,
    padding: DesignSystem.spacing.lg,
    ...DesignSystem.shadows.md,
  },
  
  cardElevated: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderRadius: DesignSystem.borderRadius.lg,
    padding: DesignSystem.spacing.lg,
    ...DesignSystem.shadows.lg,
  },
  
  cardOutlined: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderRadius: DesignSystem.borderRadius.lg,
    padding: DesignSystem.spacing.lg,
    borderWidth: 1,
    borderColor: DesignSystem.colors.neutral[200],
  },
  
  // Input Styles
  inputDefault: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderWidth: 1,
    borderColor: DesignSystem.colors.neutral[300],
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    fontSize: DesignSystem.typography.sizes.base,
  },
  
  inputFocused: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderWidth: 2,
    borderColor: DesignSystem.colors.primary[500],
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    fontSize: DesignSystem.typography.sizes.base,
  },
  
  inputError: {
    backgroundColor: DesignSystem.colors.background.primary,
    borderWidth: 1,
    borderColor: DesignSystem.colors.semantic.error,
    borderRadius: DesignSystem.borderRadius.md,
    paddingVertical: DesignSystem.spacing.md,
    paddingHorizontal: DesignSystem.spacing.lg,
    fontSize: DesignSystem.typography.sizes.base,
  },
  
  // Spacing Styles
  spacingXS: {
    padding: DesignSystem.spacing.xs,
  },
  
  spacingSM: {
    padding: DesignSystem.spacing.sm,
  },
  
  spacingMD: {
    padding: DesignSystem.spacing.md,
  },
  
  spacingLG: {
    padding: DesignSystem.spacing.lg,
  },
  
  spacingXL: {
    padding: DesignSystem.spacing.xl,
  },
});

export default DesignSystem; 