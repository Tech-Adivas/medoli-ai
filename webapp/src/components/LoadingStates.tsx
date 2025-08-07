import React from 'react';
import { Box, Flex, Text, useColorModeValue } from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import { LiquidLoading, ShimmerEffect } from './UltimateUIPolish';

interface LoadingProps {
  type?: 'spinner' | 'shimmer' | 'liquid' | 'skeleton';
  text?: string;
  size?: 'sm' | 'md' | 'lg';
  fullscreen?: boolean;
}

interface SkeletonProps {
  type: 'text' | 'image' | 'card' | 'list';
  count?: number;
  height?: string | number;
  width?: string | number;
}

const getSize = (size: string) => {
  switch (size) {
    case 'sm': return { width: '30px', height: '30px' };
    case 'lg': return { width: '60px', height: '60px' };
    default: return { width: '40px', height: '40px' };
  }
};

export const LoadingSpinner: React.FC<LoadingProps> = ({
  type = 'spinner',
  text = 'Loading...',
  size = 'md',
  fullscreen = false
}) => {
  const bgColor = useColorModeValue('white', 'gray.800');
  const textColor = useColorModeValue('gray.600', 'gray.300');

  const Container = ({ children }: { children: React.ReactNode }) => (
    fullscreen ? (
      <Flex
        position="fixed"
        top={0}
        left={0}
        right={0}
        bottom={0}
        bg={bgColor}
        zIndex={9999}
        alignItems="center"
        justifyContent="center"
        flexDirection="column"
      >
        {children}
      </Flex>
    ) : (
      <Flex
        alignItems="center"
        justifyContent="center"
        flexDirection="column"
        p={4}
      >
        {children}
      </Flex>
    )
  );

  return (
    <AnimatePresence>
      <Container>
        {type === 'liquid' && (
          <LiquidLoading size={parseInt(getSize(size).width)} color="#667eea" />
        )}
        {type === 'shimmer' && (
          <ShimmerEffect width={getSize(size).width} height={getSize(size).height} />
        )}
        {type === 'spinner' && (
          <motion.div
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 1, rotate: 360 }}
            exit={{ opacity: 0, scale: 0.5 }}
            style={{
              ...getSize(size),
              border: '4px solid rgba(0, 0, 0, 0.1)',
              borderTopColor: '#667eea',
              borderRadius: '50%',
            }}
            transition={{
              duration: 1,
              repeat: Infinity,
              ease: 'linear',
            }}
          />
        )}
        <Text
          mt={2}
          color={textColor}
          fontSize={size === 'sm' ? 'sm' : 'md'}
          fontWeight="medium"
        >
          {text}
        </Text>
      </Container>
    </AnimatePresence>
  );
};

export const Skeleton: React.FC<SkeletonProps> = ({
  type,
  count = 1,
  height,
  width
}) => {
  const getSkeletonStyle = (): { height: string; width: string } => {
    switch (type) {
      case 'text':
        return { height: '20px', width: '100%' };
      case 'image':
        return { height: '200px', width: '100%' };
      case 'card':
        return { height: '300px', width: '100%' };
      case 'list':
        return { height: '40px', width: '100%' };
      default:
        return { 
          height: typeof height === 'number' ? `${height}px` : (height?.toString() || '20px'), 
          width: typeof width === 'number' ? `${width}px` : (width?.toString() || '100%') 
        };
    }
  };

  return (
    <Box>
      {Array.from({ length: count }).map((_, i) => (
        <Box key={i} mb={2}>
          <ShimmerEffect {...getSkeletonStyle()} />
        </Box>
      ))}
    </Box>
  );
};

export const LoadingOverlay: React.FC<{ isLoading: boolean; children: React.ReactNode }> = ({
  isLoading,
  children
}) => {
  return (
    <Box position="relative">
      {isLoading && (
        <Flex
          position="absolute"
          top={0}
          left={0}
          right={0}
          bottom={0}
          bg="rgba(255, 255, 255, 0.8)"
          zIndex={999}
          alignItems="center"
          justifyContent="center"
        >
          <LoadingSpinner />
        </Flex>
      )}
      {children}
    </Box>
  );
}; 