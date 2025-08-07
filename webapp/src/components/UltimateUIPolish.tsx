import React, { useEffect, useRef, useState } from 'react';
import { Box, Flex, Text, useColorModeValue } from '@chakra-ui/react';
import { keyframes } from '@emotion/react';
import { motion, useAnimation, useScroll, useTransform, AnimatePresence } from 'framer-motion';

// Keyframes for various animations
const float = keyframes`
  0%, 100% { transform: translateY(0px) rotate(0deg) scale(1); }
  25% { transform: translateY(-15px) rotate(90deg) scale(1.05); }
  50% { transform: translateY(-20px) rotate(180deg) scale(1.1); }
  75% { transform: translateY(-15px) rotate(270deg) scale(1.05); }
`;

const shimmer = keyframes`
  0% { transform: translateX(-100%) skewX(-15deg); }
  50% { transform: translateX(0%) skewX(-15deg); }
  100% { transform: translateX(100%) skewX(-15deg); }
`;

const pulse = keyframes`
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(0.95); opacity: 0.8; }
`;

const gradient = keyframes`
  0%, 100% { background-position: 0% 50%; filter: hue-rotate(0deg); }
  25% { background-position: 50% 100%; filter: hue-rotate(90deg); }
  50% { background-position: 100% 50%; filter: hue-rotate(180deg); }
  75% { background-position: 50% 0%; filter: hue-rotate(270deg); }
`;

// Particle system for background effects
const ParticleSystem: React.FC<{ count?: number }> = ({ count = 50 }) => {
  const particles = Array.from({ length: count }, (_, i) => ({
    id: i,
    x: Math.random() * 100,
    y: Math.random() * 100,
    size: Math.random() * 4 + 1,
    opacity: Math.random() * 0.5 + 0.1,
    duration: Math.random() * 20 + 10,
  }));

  return (
    <Box
      position="absolute"
      top={0}
      left={0}
      width="100%"
      height="100%"
      overflow="hidden"
      pointerEvents="none"
      zIndex={-1}
    >
      {particles.map((particle) => (
        <motion.div
          key={particle.id}
          style={{
            position: 'absolute',
            left: `${particle.x}%`,
            top: `${particle.y}%`,
            width: `${particle.size}px`,
            height: `${particle.size}px`,
            borderRadius: '50%',
            background: 'linear-gradient(45deg, #667eea 0%, #764ba2 100%)',
            opacity: particle.opacity,
          }}
          animate={{
            y: [-20, 20],
            x: [-10, 10],
            scale: [1, 1.2, 1],
            rotate: [0, 360],
          }}
          transition={{
            duration: particle.duration,
            repeat: Infinity,
            repeatType: 'reverse',
            ease: 'easeInOut',
          }}
        />
      ))}
    </Box>
  );
};

// Glass morphism card component
export const GlassMorphismCard: React.FC<{
  children: React.ReactNode;
  blur?: number;
  opacity?: number;
  borderRadius?: string;
  padding?: string;
  hover?: boolean;
}> = ({ 
  children, 
  blur = 12, 
  opacity = 0.1, 
  borderRadius = '20px', 
  padding = '24px',
  hover = true 
}) => {
  return (
    <motion.div
      style={{
        background: `rgba(255, 255, 255, ${opacity})`,
        backdropFilter: `blur(${blur}px)`,
        borderRadius,
        padding,
        border: '1px solid rgba(255, 255, 255, 0.2)',
        boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.37)',
      }}
      whileHover={hover ? {
        scale: 1.02,
        y: -5,
        boxShadow: '0 12px 40px 0 rgba(31, 38, 135, 0.5)',
      } : undefined}
      transition={{ duration: 0.3, ease: 'easeOut' }}
    >
      {children}
    </motion.div>
  );
};

// Animated gradient background
export const AnimatedGradientBackground: React.FC<{
  children: React.ReactNode;
  colors?: string[];
  speed?: number;
}> = ({ 
  children, 
  colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe'],
  speed = 15
}) => {
  return (
    <Box
      position="relative"
      minHeight="100vh"
      background={`linear-gradient(-45deg, ${colors.join(', ')})`}
      backgroundSize="400% 400%"
      animation={`${gradient} ${speed}s ease infinite`}
    >
      <ParticleSystem />
      {children}
    </Box>
  );
};

// Shimmer loading effect
export const ShimmerEffect: React.FC<{
  width?: string;
  height?: string;
  borderRadius?: string;
}> = ({ width = '100%', height = '20px', borderRadius = '4px' }) => {
  return (
    <Box
      width={width}
      height={height}
      borderRadius={borderRadius}
      background="linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%)"
      backgroundSize="200% 100%"
      animation={`${shimmer} 2s infinite`}
      position="relative"
      overflow="hidden"
    />
  );
};

// Floating action button with magnetic effect
export const MagneticFloatingButton: React.FC<{
  children: React.ReactNode;
  onClick?: () => void;
  size?: number;
  color?: string;
}> = ({ children, onClick, size = 60, color = '#667eea' }) => {
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
  const [isHovered, setIsHovered] = useState(false);
  const buttonRef = useRef<HTMLDivElement>(null);

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!buttonRef.current) return;
    
    const rect = buttonRef.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    
    const deltaX = e.clientX - centerX;
    const deltaY = e.clientY - centerY;
    
    setMousePosition({ x: deltaX * 0.3, y: deltaY * 0.3 });
  };

  const handleMouseLeave = () => {
    setMousePosition({ x: 0, y: 0 });
    setIsHovered(false);
  };

  return (
    <motion.div
      ref={buttonRef}
      style={{
        position: 'fixed',
        bottom: '30px',
        right: '30px',
        width: `${size}px`,
        height: `${size}px`,
        borderRadius: '50%',
        background: `linear-gradient(45deg, ${color}, ${color}dd)`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        cursor: 'pointer',
        boxShadow: '0 4px 20px rgba(0, 0, 0, 0.3)',
        zIndex: 1000,
      }}
      animate={{
        x: mousePosition.x,
        y: mousePosition.y,
        scale: isHovered ? 1.1 : 1,
      }}
      transition={{ type: 'spring', stiffness: 300, damping: 30 }}
      onMouseMove={handleMouseMove}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={handleMouseLeave}
      onClick={onClick}
      whileTap={{ scale: 0.95 }}
    >
      {children}
    </motion.div>
  );
};

// Parallax scroll effect
export const ParallaxSection: React.FC<{
  children: React.ReactNode;
  speed?: number;
  offset?: number;
}> = ({ children, speed = 0.5, offset = 0 }) => {
  const { scrollY } = useScroll();
  const y = useTransform(scrollY, [0, 1000], [offset, offset + 1000 * speed]);

  return (
    <motion.div style={{ y }}>
      {children}
    </motion.div>
  );
};

// Morphing shapes animation
export const MorphingShape: React.FC<{
  size?: number;
  colors?: string[];
  duration?: number;
}> = ({ size = 100, colors = ['#667eea', '#764ba2'], duration = 4 }) => {
  const shapes = [
    'M50,10 L90,90 L10,90 Z', // Triangle
    'M50,10 A40,40 0 1,1 50,90 A40,40 0 1,1 50,10', // Circle
    'M10,10 L90,10 L90,90 L10,90 Z', // Square
    'M50,10 L70,30 L90,50 L70,70 L50,90 L30,70 L10,50 L30,30 Z', // Octagon
  ];

  return (
    <motion.svg
      width={size}
      height={size}
      viewBox="0 0 100 100"
      style={{
        filter: 'drop-shadow(0 4px 8px rgba(0, 0, 0, 0.3))',
      }}
    >
      <motion.path
        d={shapes[0]}
        fill={`url(#gradient-${Math.random()})`}
        animate={{
          d: shapes,
        }}
        transition={{
          duration,
          repeat: Infinity,
          repeatType: 'loop',
          ease: 'easeInOut',
        }}
      />
      <defs>
        <linearGradient id={`gradient-${Math.random()}`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={colors[0]} />
          <stop offset="100%" stopColor={colors[1]} />
        </linearGradient>
      </defs>
    </motion.svg>
  );
};

// Interactive wave animation
export const InteractiveWave: React.FC<{
  height?: number;
  color?: string;
  speed?: number;
}> = ({ height = 200, color = '#667eea', speed = 2 }) => {
  const [mouseX, setMouseX] = useState(0);

  const handleMouseMove = (e: React.MouseEvent) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setMouseX((e.clientX - rect.left) / rect.width);
  };

  return (
    <Box
      height={`${height}px`}
      width="100%"
      overflow="hidden"
      onMouseMove={handleMouseMove}
      cursor="none"
    >
      <motion.svg
        width="100%"
        height="100%"
        viewBox="0 0 1200 200"
        preserveAspectRatio="none"
      >
        <motion.path
          d="M0,100 C300,50 600,150 900,100 C1050,75 1150,125 1200,100 L1200,200 L0,200 Z"
          fill={color}
          animate={{
            d: [
              "M0,100 C300,50 600,150 900,100 C1050,75 1150,125 1200,100 L1200,200 L0,200 Z",
              `M0,${100 + mouseX * 50} C300,${50 + mouseX * 30} 600,${150 - mouseX * 40} 900,${100 + mouseX * 20} C1050,${75 + mouseX * 25} 1150,${125 - mouseX * 35} 1200,${100 + mouseX * 15} L1200,200 L0,200 Z`,
            ],
          }}
          transition={{
            duration: speed,
            repeat: Infinity,
            repeatType: 'reverse',
            ease: 'easeInOut',
          }}
        />
      </motion.svg>
    </Box>
  );
};

// Holographic effect
export const HolographicText: React.FC<{
  children: React.ReactNode;
  fontSize?: string;
  fontWeight?: string;
}> = ({ children, fontSize = '2xl', fontWeight = 'bold' }) => {
  return (
    <Text
      fontSize={fontSize}
      fontWeight={fontWeight}
      background="linear-gradient(45deg, #667eea, #764ba2, #f093fb, #f5576c)"
      backgroundSize="400% 400%"
      animation={`${gradient} 3s ease infinite`}
      backgroundClip="text"
      color="transparent"
      textShadow="0 0 30px rgba(102, 126, 234, 0.5)"
      position="relative"
      _before={{
        content: '""',
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: 'linear-gradient(45deg, transparent 30%, rgba(255, 255, 255, 0.5) 50%, transparent 70%)',
        animation: `${shimmer} 2s infinite`,
        zIndex: 1,
      }}
    >
      {children}
    </Text>
  );
};

// Liquid loading animation
export const LiquidLoading: React.FC<{
  size?: number;
  color?: string;
}> = ({ size = 60, color = '#667eea' }) => {
  return (
    <Box
      width={`${size}px`}
      height={`${size}px`}
      position="relative"
    >
      <motion.div
        style={{
          width: '100%',
          height: '100%',
          borderRadius: '50%',
          background: `linear-gradient(45deg, ${color}, ${color}aa)`,
          position: 'absolute',
        }}
        animate={{
          scale: [1, 1.2, 1],
          rotate: [0, 180, 360],
        }}
        transition={{
          duration: 2,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
      />
      <motion.div
        style={{
          width: '70%',
          height: '70%',
          borderRadius: '50%',
          background: `linear-gradient(135deg, ${color}dd, ${color}55)`,
          position: 'absolute',
          top: '15%',
          left: '15%',
        }}
        animate={{
          scale: [1.2, 1, 1.2],
          rotate: [360, 180, 0],
        }}
        transition={{
          duration: 2,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
      />
    </Box>
  );
};

// 3D card flip effect
export const Card3D: React.FC<{
  front: React.ReactNode;
  back: React.ReactNode;
  width?: string;
  height?: string;
}> = ({ front, back, width = '300px', height = '200px' }) => {
  const [isFlipped, setIsFlipped] = useState(false);

  return (
    <Box
      width={width}
      height={height}
      style={{ perspective: "1000px" }}
      cursor="pointer"
      onClick={() => setIsFlipped(!isFlipped)}
    >
      <motion.div
        style={{
          width: '100%',
          height: '100%',
          position: 'relative',
          transformStyle: 'preserve-3d',
        }}
        animate={{ rotateY: isFlipped ? 180 : 0 }}
        transition={{ duration: 0.6, ease: 'easeInOut' }}
      >
        {/* Front */}
        <Box
          position="absolute"
          width="100%"
          height="100%"
          borderRadius="lg"
          boxShadow="lg"
          style={{ backfaceVisibility: "hidden" }}
        >
          {front}
        </Box>
        
        {/* Back */}
        <Box
          position="absolute"
          width="100%"
          height="100%"
          borderRadius="lg"
          boxShadow="lg"
          style={{ 
            backfaceVisibility: "hidden",
            transform: "rotateY(180deg)"
          }}
        >
          {back}
        </Box>
      </motion.div>
    </Box>
  );
};

// Ultimate polish container that combines multiple effects
export const UltimatePolishContainer: React.FC<{
  children: React.ReactNode;
  enableParticles?: boolean;
  enableGradient?: boolean;
  enableParallax?: boolean;
  theme?: 'medical' | 'tech' | 'elegant';
}> = ({ 
  children, 
  enableParticles = true, 
  enableGradient = true, 
  enableParallax = false,
  theme = 'medical'
}) => {
  const getThemeColors = () => {
    switch (theme) {
      case 'medical':
        return ['#4facfe', '#00f2fe', '#43e97b', '#38f9d7'];
      case 'tech':
        return ['#667eea', '#764ba2', '#f093fb', '#f5576c'];
      case 'elegant':
        return ['#ffecd2', '#fcb69f', '#ff9a9e', '#fecfef'];
      default:
        return ['#667eea', '764ba2'];
    }
  };

  const content = enableParallax ? (
    <ParallaxSection>{children}</ParallaxSection>
  ) : children;

  if (enableGradient) {
    return (
      <AnimatedGradientBackground colors={getThemeColors()}>
        {content}
      </AnimatedGradientBackground>
    );
  }

  return (
    <Box position="relative" minHeight="100vh">
      {enableParticles && <ParticleSystem />}
      {content}
    </Box>
  );
};

export default UltimatePolishContainer; 