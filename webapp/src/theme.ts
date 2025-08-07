import { extendTheme, type ThemeConfig } from '@chakra-ui/react';

const config: ThemeConfig = {
  initialColorMode: 'light',
  useSystemColorMode: true,
};

export const theme = extendTheme({
  config,
  colors: {
    // Primary brand colors - Medical blue gradient
    brand: {
      50: '#f0f9ff',
      100: '#e0f2fe',
      200: '#bae6fd',
      300: '#7dd3fc',
      400: '#38bdf8',
      500: '#0ea5e9',
      600: '#0284c7',
      700: '#0369a1',
      800: '#075985',
      900: '#0c4a6e',
    },
    // Health-focused colors
    health: {
      50: '#f0fdf4',
      100: '#dcfce7',
      200: '#bbf7d0',
      300: '#86efac',
      400: '#4ade80',
      500: '#22c55e',
      600: '#16a34a',
      700: '#15803d',
      800: '#166534',
      900: '#14532d',
    },
    // Medical emergency colors
    medical: {
      50: '#fef2f2',
      100: '#fee2e2',
      200: '#fecaca',
      300: '#fca5a5',
      400: '#f87171',
      500: '#ef4444',
      600: '#dc2626',
      700: '#b91c1c',
      800: '#991b1b',
      900: '#7f1d1d',
    },
    // Neutral grays with medical precision
    gray: {
      50: '#f8fafc',
      100: '#f1f5f9',
      200: '#e2e8f0',
      300: '#cbd5e1',
      400: '#94a3b8',
      500: '#64748b',
      600: '#475569',
      700: '#334155',
      800: '#1e293b',
      900: '#0f172a',
    },
    // Success states
    success: {
      50: '#f0fdf4',
      100: '#dcfce7',
      200: '#bbf7d0',
      300: '#86efac',
      400: '#4ade80',
      500: '#22c55e',
      600: '#16a34a',
      700: '#15803d',
      800: '#166534',
      900: '#14532d',
    },
    // Warning states
    warning: {
      50: '#fffbeb',
      100: '#fef3c7',
      200: '#fde68a',
      300: '#fcd34d',
      400: '#fbbf24',
      500: '#f59e0b',
      600: '#d97706',
      700: '#b45309',
      800: '#92400e',
      900: '#78350f',
    },
    // Error states
    error: {
      50: '#fef2f2',
      100: '#fee2e2',
      200: '#fecaca',
      300: '#fca5a5',
      400: '#f87171',
      500: '#ef4444',
      600: '#dc2626',
      700: '#b91c1c',
      800: '#991b1b',
      900: '#7f1d1d',
    },
  },
  fonts: {
    heading: '"Inter", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    body: '"Inter", "SF Pro Text", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    mono: '"SF Mono", "Monaco", "Inconsolata", "Roboto Mono", "Source Code Pro", monospace',
  },
  fontSizes: {
    xs: '0.75rem',
    sm: '0.875rem',
    md: '1rem',
    lg: '1.125rem',
    xl: '1.25rem',
    '2xl': '1.5rem',
    '3xl': '1.875rem',
    '4xl': '2.25rem',
    '5xl': '3rem',
    '6xl': '3.75rem',
    '7xl': '4.5rem',
    '8xl': '6rem',
    '9xl': '8rem',
  },
  fontWeights: {
    hairline: 100,
    thin: 200,
    light: 300,
    normal: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
    extrabold: 800,
    black: 900,
  },
  lineHeights: {
    normal: 'normal',
    none: 1,
    shorter: 1.25,
    short: 1.375,
    base: 1.5,
    tall: 1.625,
    taller: '2',
    '3': '.75rem',
    '4': '1rem',
    '5': '1.25rem',
    '6': '1.5rem',
    '7': '1.75rem',
    '8': '2rem',
    '9': '2.25rem',
    '10': '2.5rem',
  },
  letterSpacings: {
    tighter: '-0.05em',
    tight: '-0.025em',
    normal: '0',
    wide: '0.025em',
    wider: '0.05em',
    widest: '0.1em',
  },
  space: {
    px: '1px',
    0.5: '0.125rem',
    1: '0.25rem',
    1.5: '0.375rem',
    2: '0.5rem',
    2.5: '0.625rem',
    3: '0.75rem',
    3.5: '0.875rem',
    4: '1rem',
    5: '1.25rem',
    6: '1.5rem',
    7: '1.75rem',
    8: '2rem',
    9: '2.25rem',
    10: '2.5rem',
    12: '3rem',
    14: '3.5rem',
    16: '4rem',
    20: '5rem',
    24: '6rem',
    28: '7rem',
    32: '8rem',
    36: '9rem',
    40: '10rem',
    44: '11rem',
    48: '12rem',
    52: '13rem',
    56: '14rem',
    60: '15rem',
    64: '16rem',
    72: '18rem',
    80: '20rem',
    96: '24rem',
  },
  sizes: {
    max: 'max-content',
    min: 'min-content',
    full: '100%',
    '3xs': '14rem',
    '2xs': '16rem',
    xs: '20rem',
    sm: '24rem',
    md: '28rem',
    lg: '32rem',
    xl: '36rem',
    '2xl': '42rem',
    '3xl': '48rem',
    '4xl': '56rem',
    '5xl': '64rem',
    '6xl': '72rem',
    '7xl': '80rem',
    '8xl': '90rem',
    container: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
    },
  },
  breakpoints: {
    sm: '30em',
    md: '48em',
    lg: '62em',
    xl: '80em',
    '2xl': '96em',
  },
  zIndices: {
    hide: -1,
    auto: 'auto',
    base: 0,
    docked: 10,
    dropdown: 1000,
    sticky: 1100,
    banner: 1200,
    overlay: 1300,
    modal: 1400,
    popover: 1500,
    skipLink: 1600,
    toast: 1700,
    tooltip: 1800,
  },
  radii: {
    none: '0',
    sm: '0.125rem',
    base: '0.25rem',
    md: '0.375rem',
    lg: '0.5rem',
    xl: '0.75rem',
    '2xl': '1rem',
    '3xl': '1.5rem',
    full: '9999px',
  },
  shadows: {
    xs: '0 0 0 1px rgba(0, 0, 0, 0.05)',
    sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
    base: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
    md: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
    xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
    '2xl': '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
    outline: '0 0 0 3px rgba(66, 153, 225, 0.6)',
    inner: 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)',
    none: 'none',
    'dark-lg': 'rgba(0, 0, 0, 0.1) 0px 0px 0px 1px, rgba(0, 0, 0, 0.2) 0px 5px 10px, rgba(0, 0, 0, 0.4) 0px 15px 40px',
  },
  components: {
    Button: {
      baseStyle: {
        fontWeight: 'semibold',
        borderRadius: 'lg',
        _focus: {
          boxShadow: 'outline',
        },
      },
      sizes: {
        lg: {
          fontSize: 'lg',
          px: 8,
          py: 4,
          h: 12,
        },
        md: {
          fontSize: 'md',
          px: 6,
          py: 3,
          h: 10,
        },
        sm: {
          fontSize: 'sm',
          px: 4,
          py: 2,
          h: 8,
        },
        xs: {
          fontSize: 'xs',
          px: 3,
          py: 1,
          h: 6,
        },
      },
      variants: {
        solid: {
          bg: 'brand.500',
          color: 'white',
          _hover: {
            bg: 'brand.600',
            transform: 'translateY(-1px)',
            boxShadow: 'lg',
          },
          _active: {
            bg: 'brand.700',
            transform: 'translateY(0)',
          },
        },
        outline: {
          border: '2px solid',
          borderColor: 'brand.500',
          color: 'brand.500',
          _hover: {
            bg: 'brand.50',
            borderColor: 'brand.600',
            color: 'brand.600',
          },
        },
        ghost: {
          color: 'brand.500',
          _hover: {
            bg: 'brand.50',
          },
        },
        'health-primary': {
          bg: 'health.500',
          color: 'white',
          _hover: {
            bg: 'health.600',
            transform: 'translateY(-1px)',
            boxShadow: 'lg',
          },
        },
        'medical-emergency': {
          bg: 'medical.500',
          color: 'white',
          _hover: {
            bg: 'medical.600',
            transform: 'translateY(-1px)',
            boxShadow: 'lg',
          },
        },
      },
      defaultProps: {
        size: 'md',
        variant: 'solid',
        colorScheme: 'brand',
      },
    },
    Card: {
      baseStyle: {
        container: {
          bg: 'white',
          borderRadius: 'xl',
          boxShadow: 'base',
          border: '1px solid',
          borderColor: 'gray.200',
          _dark: {
            bg: 'gray.800',
            borderColor: 'gray.700',
          },
        },
        header: {
          px: 6,
          py: 4,
          borderBottom: '1px solid',
          borderColor: 'gray.200',
          _dark: {
            borderColor: 'gray.700',
          },
        },
        body: {
          px: 6,
          py: 4,
        },
        footer: {
          px: 6,
          py: 4,
          borderTop: '1px solid',
          borderColor: 'gray.200',
          _dark: {
            borderColor: 'gray.700',
          },
        },
      },
      variants: {
        elevated: {
          container: {
            boxShadow: 'lg',
            _hover: {
              boxShadow: 'xl',
              transform: 'translateY(-2px)',
            },
          },
        },
        outline: {
          container: {
            boxShadow: 'none',
            borderWidth: '2px',
          },
        },
        filled: {
          container: {
            bg: 'gray.50',
            _dark: {
              bg: 'gray.700',
            },
          },
        },
      },
      defaultProps: {
        variant: 'elevated',
      },
    },
    Input: {
      baseStyle: {
        field: {
          borderRadius: 'lg',
          border: '2px solid',
          borderColor: 'gray.300',
          _hover: {
            borderColor: 'brand.400',
          },
          _focus: {
            borderColor: 'brand.500',
            boxShadow: '0 0 0 1px var(--chakra-colors-brand-500)',
          },
          _dark: {
            borderColor: 'gray.600',
            _hover: {
              borderColor: 'brand.400',
            },
            _focus: {
              borderColor: 'brand.400',
            },
          },
        },
      },
      sizes: {
        lg: {
          field: {
            fontSize: 'lg',
            px: 4,
            py: 3,
            h: 12,
          },
        },
        md: {
          field: {
            fontSize: 'md',
            px: 3,
            py: 2,
            h: 10,
          },
        },
        sm: {
          field: {
            fontSize: 'sm',
            px: 2,
            py: 1,
            h: 8,
          },
        },
      },
      defaultProps: {
        size: 'md',
      },
    },
    Textarea: {
      baseStyle: {
        borderRadius: 'lg',
        border: '2px solid',
        borderColor: 'gray.300',
        _hover: {
          borderColor: 'brand.400',
        },
        _focus: {
          borderColor: 'brand.500',
          boxShadow: '0 0 0 1px var(--chakra-colors-brand-500)',
        },
        _dark: {
          borderColor: 'gray.600',
          _hover: {
            borderColor: 'brand.400',
          },
          _focus: {
            borderColor: 'brand.400',
          },
        },
      },
    },
    Select: {
      baseStyle: {
        field: {
          borderRadius: 'lg',
          border: '2px solid',
          borderColor: 'gray.300',
          _hover: {
            borderColor: 'brand.400',
          },
          _focus: {
            borderColor: 'brand.500',
            boxShadow: '0 0 0 1px var(--chakra-colors-brand-500)',
          },
          _dark: {
            borderColor: 'gray.600',
            _hover: {
              borderColor: 'brand.400',
            },
            _focus: {
              borderColor: 'brand.400',
            },
          },
        },
      },
    },
    Badge: {
      baseStyle: {
        borderRadius: 'full',
        fontWeight: 'semibold',
        textTransform: 'none',
      },
      variants: {
        solid: {
          bg: 'brand.500',
          color: 'white',
        },
        subtle: {
          bg: 'brand.100',
          color: 'brand.800',
          _dark: {
            bg: 'brand.900',
            color: 'brand.100',
          },
        },
        outline: {
          color: 'brand.500',
          border: '1px solid',
          borderColor: 'brand.500',
        },
        'health-success': {
          bg: 'health.100',
          color: 'health.800',
          _dark: {
            bg: 'health.900',
            color: 'health.100',
          },
        },
        'medical-warning': {
          bg: 'warning.100',
          color: 'warning.800',
          _dark: {
            bg: 'warning.900',
            color: 'warning.100',
          },
        },
        'medical-error': {
          bg: 'error.100',
          color: 'error.800',
          _dark: {
            bg: 'error.900',
            color: 'error.100',
          },
        },
      },
      defaultProps: {
        variant: 'subtle',
      },
    },
    Progress: {
      baseStyle: {
        track: {
          borderRadius: 'full',
          bg: 'gray.200',
          _dark: {
            bg: 'gray.700',
          },
        },
        filledTrack: {
          borderRadius: 'full',
        },
      },
      variants: {
        'health-gradient': {
          filledTrack: {
            bgGradient: 'linear(to-r, health.400, health.500)',
          },
        },
        'brand-gradient': {
          filledTrack: {
            bgGradient: 'linear(to-r, brand.400, brand.500)',
          },
        },
      },
    },
    Tabs: {
      baseStyle: {
        tab: {
          fontWeight: 'semibold',
          borderRadius: 'lg',
          _selected: {
            bg: 'brand.500',
            color: 'white',
          },
          _hover: {
            bg: 'brand.50',
            _dark: {
              bg: 'brand.900',
            },
          },
        },
        tablist: {
          borderBottom: '2px solid',
          borderColor: 'gray.200',
          _dark: {
            borderColor: 'gray.700',
          },
        },
      },
    },
    Modal: {
      baseStyle: {
        dialog: {
          borderRadius: 'xl',
          boxShadow: '2xl',
        },
        header: {
          fontWeight: 'bold',
          fontSize: 'xl',
        },
      },
    },
    Drawer: {
      baseStyle: {
        dialog: {
          bg: 'white',
          _dark: {
            bg: 'gray.800',
          },
        },
      },
    },
  },
  styles: {
    global: {
      body: {
        bg: 'gray.50',
        color: 'gray.900',
        _dark: {
          bg: 'gray.900',
          color: 'gray.100',
        },
      },
    },
  },
}); 