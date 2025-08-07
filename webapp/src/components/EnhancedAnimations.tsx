import React from 'react';
import { motion, AnimatePresence, useAnimation, useInView } from 'framer-motion';
import { Box, useColorModeValue } from '@chakra-ui/react';

// Animation variants for different use cases
export const fadeInUp = {
  initial: {
    opacity: 0,
    y: 20,
  },
  animate: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    y: -20,
    transition: {
      duration: 0.3,
    },
  },
};

export const fadeInDown = {
  initial: {
    opacity: 0,
    y: -20,
  },
  animate: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    y: 20,
    transition: {
      duration: 0.3,
    },
  },
};

export const fadeInLeft = {
  initial: {
    opacity: 0,
    x: -20,
  },
  animate: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.5,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    x: 20,
    transition: {
      duration: 0.3,
    },
  },
};

export const fadeInRight = {
  initial: {
    opacity: 0,
    x: 20,
  },
  animate: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.5,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    x: -20,
    transition: {
      duration: 0.3,
    },
  },
};

export const scaleIn = {
  initial: {
    opacity: 0,
    scale: 0.8,
  },
  animate: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.4,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    scale: 0.8,
    transition: {
      duration: 0.3,
    },
  },
};

export const slideInUp = {
  initial: {
    opacity: 0,
    y: 100,
  },
  animate: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    y: 100,
    transition: {
      duration: 0.4,
    },
  },
};

export const slideInDown = {
  initial: {
    opacity: 0,
    y: -100,
  },
  animate: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    y: -100,
    transition: {
      duration: 0.4,
    },
  },
};

export const rotateIn = {
  initial: {
    opacity: 0,
    rotate: -180,
    scale: 0.8,
  },
  animate: {
    opacity: 1,
    rotate: 0,
    scale: 1,
    transition: {
      duration: 0.6,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    rotate: 180,
    scale: 0.8,
    transition: {
      duration: 0.4,
    },
  },
};

export const bounceIn = {
  initial: {
    opacity: 0,
    scale: 0.3,
  },
  animate: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.6,
      ease: [0.68, -0.55, 0.265, 1.55],
    },
  },
  exit: {
    opacity: 0,
    scale: 0.3,
    transition: {
      duration: 0.3,
    },
  },
};

// Stagger animations for lists
export const staggerContainer = {
  animate: {
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2,
    },
  },
};

export const staggerItem = {
  initial: {
    opacity: 0,
    y: 20,
  },
  animate: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
};

// Hover animations
export const hoverScale = {
  whileHover: {
    scale: 1.05,
    transition: {
      duration: 0.2,
      ease: 'easeInOut',
    },
  },
  whileTap: {
    scale: 0.95,
    transition: {
      duration: 0.1,
    },
  },
};

export const hoverLift = {
  whileHover: {
    y: -4,
    boxShadow: '0 10px 25px rgba(0,0,0,0.15)',
    transition: {
      duration: 0.2,
      ease: 'easeInOut',
    },
  },
  whileTap: {
    y: 0,
    transition: {
      duration: 0.1,
    },
  },
};

export const hoverGlow = {
  whileHover: {
    boxShadow: '0 0 20px rgba(59, 130, 246, 0.4)',
    transition: {
      duration: 0.2,
    },
  },
};

// Loading animations
export const pulseAnimation = {
  animate: {
    scale: [1, 1.05, 1],
    opacity: [1, 0.8, 1],
    transition: {
      duration: 2,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

export const spinAnimation = {
  animate: {
    rotate: 360,
    transition: {
      duration: 1,
      repeat: Infinity,
      ease: 'linear',
    },
  },
};

export const breathingAnimation = {
  animate: {
    scale: [1, 1.02, 1],
    transition: {
      duration: 3,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

// Specialized medical animations
export const heartbeatAnimation = {
  animate: {
    scale: [1, 1.1, 1, 1.1, 1],
    transition: {
      duration: 1.2,
      repeat: Infinity,
      ease: 'easeInOut',
      times: [0, 0.1, 0.2, 0.3, 1],
    },
  },
};

export const waveAnimation = {
  animate: {
    scaleY: [1, 1.5, 1, 1.8, 1],
    transition: {
      duration: 1,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

// Page transitions
export const pageTransition = {
  initial: {
    opacity: 0,
    scale: 0.98,
  },
  animate: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.4,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    scale: 1.02,
    transition: {
      duration: 0.3,
    },
  },
};

// Modal animations
export const modalAnimation = {
  initial: {
    opacity: 0,
    scale: 0.9,
    y: 20,
  },
  animate: {
    opacity: 1,
    scale: 1,
    y: 0,
    transition: {
      duration: 0.3,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    scale: 0.9,
    y: 20,
    transition: {
      duration: 0.2,
    },
  },
};

// Notification animations
export const notificationSlideIn = {
  initial: {
    opacity: 0,
    x: 300,
  },
  animate: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.4,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  exit: {
    opacity: 0,
    x: 300,
    transition: {
      duration: 0.3,
    },
  },
};

// Custom animated components
export const AnimatedBox = motion(Box);

interface AnimatedContainerProps {
  children: React.ReactNode;
  variant?: keyof typeof animationVariants;
  delay?: number;
  duration?: number;
  [key: string]: any;
}

const animationVariants = {
  fadeInUp,
  fadeInDown,
  fadeInLeft,
  fadeInRight,
  scaleIn,
  slideInUp,
  slideInDown,
  rotateIn,
  bounceIn,
};

export const AnimatedContainer: React.FC<AnimatedContainerProps> = ({
  children,
  variant = 'fadeInUp',
  delay = 0,
  duration = 0.5,
  ...props
}) => {
  const controls = useAnimation();
  const ref = React.useRef(null);
  const inView = useInView(ref, { once: true, margin: '-100px' });

  React.useEffect(() => {
    if (inView) {
      controls.start('animate');
    }
  }, [controls, inView]);

  const selectedVariant = animationVariants[variant];
  const customVariant = {
    ...selectedVariant,
    animate: {
      ...selectedVariant.animate,
      transition: {
        ...selectedVariant.animate.transition,
        delay,
        duration,
      },
    },
  };

  return (
    <AnimatedBox
      ref={ref}
      initial="initial"
      animate={controls}
      variants={customVariant}
      {...props}
    >
      {children}
    </AnimatedBox>
  );
};

// Scroll-triggered animations
export const useScrollAnimation = (threshold = 0.1) => {
  const controls = useAnimation();
  const ref = React.useRef(null);
  const inView = useInView(ref, { once: true, margin: '-100px' });

  React.useEffect(() => {
    if (inView) {
      controls.start('animate');
    } else {
      controls.start('initial');
    }
  }, [controls, inView]);

  return { ref, controls };
};

// Gesture animations
export const swipeVariants = {
  initial: { x: 0 },
  left: { x: -100, opacity: 0 },
  right: { x: 100, opacity: 0 },
};

// Voice interaction animations
export const voiceWaveAnimation = {
  animate: {
    scaleY: [1, 1.5, 1, 1.8, 1, 1.3, 1],
    transition: {
      duration: 0.8,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

export const listeningAnimation = {
  animate: {
    scale: [1, 1.1, 1],
    boxShadow: [
      '0 0 0 0 rgba(59, 130, 246, 0.4)',
      '0 0 0 10px rgba(59, 130, 246, 0.1)',
      '0 0 0 20px rgba(59, 130, 246, 0)',
    ],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

// Medical chart animations
export const chartBarAnimation = {
  initial: { scaleY: 0, originY: 1 },
  animate: (i: number) => ({
    scaleY: 1,
    transition: {
      delay: i * 0.1,
      duration: 0.6,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  }),
};

export const chartLineAnimation = {
  initial: { pathLength: 0, opacity: 0 },
  animate: {
    pathLength: 1,
    opacity: 1,
    transition: {
      duration: 2,
      ease: 'easeInOut',
    },
  },
};

// Progress animations
export const progressAnimation = {
  initial: { width: 0 },
  animate: (progress: number) => ({
    width: `${progress}%`,
    transition: {
      duration: 1,
      ease: 'easeInOut',
    },
  }),
};

// Floating action button animation
export const fabAnimation = {
  initial: { scale: 0, rotate: -180 },
  animate: {
    scale: 1,
    rotate: 0,
    transition: {
      duration: 0.4,
      ease: [0.6, -0.05, 0.01, 0.99],
    },
  },
  whileHover: {
    scale: 1.1,
    rotate: 10,
    transition: {
      duration: 0.2,
    },
  },
  whileTap: {
    scale: 0.9,
    rotate: -10,
    transition: {
      duration: 0.1,
    },
  },
};

// Skeleton loading animation
export const skeletonAnimation = {
  animate: {
    backgroundPosition: ['200% 0', '-200% 0'],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      ease: 'linear',
    },
  },
};

// Success/Error state animations
export const successAnimation = {
  initial: { scale: 0, rotate: -180 },
  animate: {
    scale: 1,
    rotate: 0,
    transition: {
      duration: 0.5,
      ease: [0.68, -0.55, 0.265, 1.55],
    },
  },
};

export const errorShakeAnimation = {
  animate: {
    x: [-10, 10, -10, 10, 0],
    transition: {
      duration: 0.4,
      ease: 'easeInOut',
    },
  },
};

// Typewriter effect
export const typewriterAnimation = {
  initial: { width: 0 },
  animate: {
    width: '100%',
    transition: {
      duration: 2,
      ease: 'steps(20, end)',
    },
  },
};

// Particle system animation
export const particleAnimation = {
  animate: {
    y: [0, -20, 0],
    x: [0, 10, -10, 0],
    opacity: [0, 1, 0],
    transition: {
      duration: 3,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

// Medical device animations
export const stethoscopeAnimation = {
  animate: {
    rotate: [0, 5, -5, 0],
    transition: {
      duration: 2,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

export const thermometerAnimation = {
  animate: {
    scaleY: [1, 1.1, 1],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
};

// Export all animations as a single object
export const animations = {
  fadeInUp,
  fadeInDown,
  fadeInLeft,
  fadeInRight,
  scaleIn,
  slideInUp,
  slideInDown,
  rotateIn,
  bounceIn,
  staggerContainer,
  staggerItem,
  hoverScale,
  hoverLift,
  hoverGlow,
  pulseAnimation,
  spinAnimation,
  breathingAnimation,
  heartbeatAnimation,
  waveAnimation,
  pageTransition,
  modalAnimation,
  notificationSlideIn,
  voiceWaveAnimation,
  listeningAnimation,
  chartBarAnimation,
  chartLineAnimation,
  progressAnimation,
  fabAnimation,
  skeletonAnimation,
  successAnimation,
  errorShakeAnimation,
  typewriterAnimation,
  particleAnimation,
  stethoscopeAnimation,
  thermometerAnimation,
};

export default animations; 