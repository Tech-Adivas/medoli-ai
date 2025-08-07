import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Box, HStack, VStack, Text, Circle } from '@chakra-ui/react';
import { keyframes } from '@emotion/react';

// Typing animation keyframes
const typingDots = keyframes`
  0%, 60%, 100% { 
    opacity: 0.3; 
    transform: scale(0.8);
  }
  30% { 
    opacity: 1; 
    transform: scale(1.2);
  }
`;

const typingPulse = keyframes`
  0%, 100% { 
    opacity: 0.6; 
    transform: scale(1);
  }
  50% { 
    opacity: 1; 
    transform: scale(1.1);
  }
`;

const messageSlideIn = keyframes`
  0% { 
    transform: scale(0.8) translateY(20px); 
    opacity: 0; 
  }
  50% { 
    transform: scale(1.05) translateY(-5px); 
    opacity: 0.8; 
  }
  100% { 
    transform: scale(1) translateY(0px); 
    opacity: 1; 
  }
`;

const bubbleFloat = keyframes`
  0%, 100% { 
    transform: translateY(0px); 
  }
  50% { 
    transform: translateY(-3px); 
  }
`;

const readReceiptPop = keyframes`
  0% { 
    transform: scale(0); 
    opacity: 0; 
  }
  50% { 
    transform: scale(1.3); 
    opacity: 1; 
  }
  100% { 
    transform: scale(1); 
    opacity: 1; 
  }
`;

const heartbeat = keyframes`
  0%, 100% { 
    transform: scale(1); 
  }
  50% { 
    transform: scale(1.15); 
  }
`;

const voiceWave = keyframes`
  0%, 100% { 
    transform: scaleY(1); 
  }
  50% { 
    transform: scaleY(1.8); 
  }
`;

const personalityGlow = keyframes`
  0%, 100% { 
    box-shadow: 0 0 20px rgba(59, 130, 246, 0.3); 
  }
  50% { 
    box-shadow: 0 0 30px rgba(59, 130, 246, 0.6); 
  }
`;

const thinkingAnimation = keyframes`
  0% { 
    transform: rotate(0deg); 
  }
  100% { 
    transform: rotate(360deg); 
  }
`;

// Motion components
const MotionBox = motion(Box);
const MotionHStack = motion(HStack);
const MotionVStack = motion(VStack);
const MotionText = motion(Text);
const MotionCircle = motion(Circle);

// Typing indicator component
interface TypingIndicatorProps {
  isVisible: boolean;
  username?: string;
  color?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const TypingIndicator: React.FC<TypingIndicatorProps> = ({
  isVisible,
  username = 'Someone',
  color = 'blue.500',
  size = 'md'
}) => {
  const dotSize = size === 'sm' ? '3px' : size === 'md' ? '4px' : '5px';
  const containerHeight = size === 'sm' ? '20px' : size === 'md' ? '24px' : '28px';

  return (
    <AnimatePresence>
      {isVisible && (
        <MotionBox
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          transition={{ duration: 0.3 }}
          mb={2}
        >
          <HStack spacing={2} align="center" h={containerHeight}>
            <Text fontSize="sm" color="gray.500" fontStyle="italic">
              {username} is typing
            </Text>
            <HStack spacing={1}>
              {[0, 1, 2].map((i) => (
                <Box
                  key={i}
                  w={dotSize}
                  h={dotSize}
                  bg={color}
                  borderRadius="full"
                  animation={`${typingDots} 1.4s ease-in-out infinite`}
                  style={{
                    animationDelay: `${i * 0.16}s`,
                  }}
                />
              ))}
            </HStack>
          </HStack>
        </MotionBox>
      )}
    </AnimatePresence>
  );
};

// Message bubble component
interface MessageBubbleProps {
  children: React.ReactNode;
  isUser?: boolean;
  isStreaming?: boolean;
  hasReactions?: boolean;
  delay?: number;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  children,
  isUser = false,
  isStreaming = false,
  hasReactions = false,
  delay = 0
}) => {
  return (
    <MotionBox
      initial={{ 
        opacity: 0, 
        scale: 0.8, 
        y: 20,
        x: isUser ? 20 : -20
      }}
      animate={{ 
        opacity: 1, 
        scale: 1, 
        y: 0,
        x: 0
      }}
      transition={{ 
        duration: 0.4, 
        delay,
        ease: "easeOut",
        type: "spring",
        stiffness: 300,
        damping: 25
      }}
      whileHover={{ 
        y: -2,
        transition: { duration: 0.2 }
      }}
      animation={isStreaming ? `${bubbleFloat} 2s ease-in-out infinite` : undefined}
    >
      <Box
        bg={isUser ? 'blue.500' : 'gray.100'}
        color={isUser ? 'white' : 'gray.800'}
        borderRadius="18px"
        borderBottomLeftRadius={isUser ? "18px" : "6px"}
        borderBottomRightRadius={isUser ? "6px" : "18px"}
        p={4}
        maxW="70%"
        boxShadow="md"
        position="relative"
        _hover={{
          boxShadow: "lg",
        }}
      >
        {children}
        
        {/* Reaction indicator */}
        {hasReactions && (
          <Box
            position="absolute"
            bottom="-8px"
            right="8px"
            animation={`${readReceiptPop} 0.5s ease-out`}
          >
            <Circle size="16px" bg="red.500" color="white" fontSize="10px">
              ❤️
            </Circle>
          </Box>
        )}
        
        {/* Streaming indicator */}
        {isStreaming && (
          <Box
            position="absolute"
            bottom="4px"
            right="8px"
            opacity={0.7}
          >
            <HStack spacing={1}>
              {[0, 1, 2].map((i) => (
                <Box
                  key={i}
                  w="2px"
                  h="2px"
                  bg="currentColor"
                  borderRadius="full"
                  animation={`${typingDots} 1.2s ease-in-out infinite`}
                  style={{
                    animationDelay: `${i * 0.2}s`,
                  }}
                />
              ))}
            </HStack>
          </Box>
        )}
      </Box>
    </MotionBox>
  );
};

// Read receipt component
interface ReadReceiptProps {
  status: 'sent' | 'delivered' | 'read' | 'processing';
  timestamp?: Date;
  isVisible?: boolean;
}

export const ReadReceipt: React.FC<ReadReceiptProps> = ({
  status,
  timestamp,
  isVisible = true
}) => {
  const getStatusColor = () => {
    switch (status) {
      case 'sent': return 'gray.400';
      case 'delivered': return 'blue.400';
      case 'read': return 'green.400';
      case 'processing': return 'orange.400';
      default: return 'gray.400';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'sent': return '✓';
      case 'delivered': return '✓✓';
      case 'read': return '✓✓';
      case 'processing': return '⏳';
      default: return '✓';
    }
  };

  return (
    <AnimatePresence>
      {isVisible && (
        <MotionBox
          initial={{ opacity: 0, scale: 0 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0 }}
          transition={{ duration: 0.3 }}
          animation={status === 'read' ? `${readReceiptPop} 0.5s ease-out` : undefined}
        >
          <HStack spacing={1} align="center" fontSize="xs" color={getStatusColor()}>
            <Text>{getStatusIcon()}</Text>
            <Text textTransform="capitalize">{status}</Text>
            {timestamp && (
              <Text opacity={0.7}>
                {timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </Text>
            )}
          </HStack>
        </MotionBox>
      )}
    </AnimatePresence>
  );
};

// AI personality indicator
interface PersonalityIndicatorProps {
  personality: 'empathetic' | 'professional' | 'friendly' | 'clinical' | 'caring';
  emotion: 'calm' | 'concerned' | 'happy' | 'focused' | 'understanding';
  isActive?: boolean;
}

export const PersonalityIndicator: React.FC<PersonalityIndicatorProps> = ({
  personality,
  emotion,
  isActive = false
}) => {
  const getPersonalityColor = () => {
    switch (personality) {
      case 'empathetic': return 'blue.500';
      case 'professional': return 'gray.600';
      case 'friendly': return 'green.500';
      case 'clinical': return 'purple.600';
      case 'caring': return 'pink.500';
      default: return 'blue.500';
    }
  };

  const getEmotionEmoji = () => {
    switch (emotion) {
      case 'calm': return '😌';
      case 'concerned': return '😟';
      case 'happy': return '😊';
      case 'focused': return '🤔';
      case 'understanding': return '💙';
      default: return '😌';
    }
  };

  return (
    <MotionBox
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      animation={isActive ? `${personalityGlow} 2s ease-in-out infinite` : undefined}
    >
      <HStack spacing={2} align="center">
        <Box
          w="8px"
          h="8px"
          bg={getPersonalityColor()}
          borderRadius="full"
          animation={emotion === 'concerned' ? `${heartbeat} 1.5s ease-in-out infinite` : undefined}
        />
        <Text fontSize="xs" color="gray.600">
          {getEmotionEmoji()}
        </Text>
      </HStack>
    </MotionBox>
  );
};

// Voice wave animation
interface VoiceWaveProps {
  isActive: boolean;
  level?: number;
  color?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const VoiceWave: React.FC<VoiceWaveProps> = ({
  isActive,
  level = 0.5,
  color = 'blue.500',
  size = 'md'
}) => {
  const barCount = size === 'sm' ? 3 : size === 'md' ? 5 : 7;
  const barWidth = size === 'sm' ? '2px' : size === 'md' ? '3px' : '4px';
  const barHeight = size === 'sm' ? '16px' : size === 'md' ? '20px' : '24px';

  return (
    <HStack spacing={1} align="center" h={barHeight}>
      {Array.from({ length: barCount }, (_, i) => (
        <Box
          key={i}
          w={barWidth}
          h={barHeight}
          bg={color}
          borderRadius="full"
          transformOrigin="bottom"
          animation={isActive ? `${voiceWave} ${0.5 + i * 0.1}s ease-in-out infinite` : undefined}
          transform={isActive ? undefined : 'scaleY(0.2)'}
          transition="transform 0.2s ease-out"
          opacity={isActive ? 1 : 0.3}
        />
      ))}
    </HStack>
  );
};

// Thinking animation
interface ThinkingAnimationProps {
  isVisible: boolean;
  text?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const ThinkingAnimation: React.FC<ThinkingAnimationProps> = ({
  isVisible,
  text = "Thinking...",
  size = 'md'
}) => {
  const dotSize = size === 'sm' ? '12px' : size === 'md' ? '16px' : '20px';

  return (
    <AnimatePresence>
      {isVisible && (
        <MotionBox
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.8 }}
          transition={{ duration: 0.3 }}
        >
          <HStack spacing={3} align="center" p={3} bg="gray.50" borderRadius="lg">
            <Box
              w={dotSize}
              h={dotSize}
              border="2px solid"
              borderColor="blue.500"
              borderTopColor="transparent"
              borderRadius="full"
              animation={`${thinkingAnimation} 1s linear infinite`}
            />
            <Text fontSize="sm" color="gray.600" fontStyle="italic">
              {text}
            </Text>
          </HStack>
        </MotionBox>
      )}
    </AnimatePresence>
  );
};

// Conversation flow indicator
interface ConversationFlowProps {
  currentStep: 'greeting' | 'assessment' | 'analysis' | 'recommendations' | 'followup' | 'summary';
  totalSteps?: number;
}

export const ConversationFlow: React.FC<ConversationFlowProps> = ({
  currentStep,
  totalSteps = 6
}) => {
  const steps = ['greeting', 'assessment', 'analysis', 'recommendations', 'followup', 'summary'];
  const currentIndex = steps.indexOf(currentStep);

  return (
    <MotionBox
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <HStack spacing={2} align="center" p={2} bg="gray.50" borderRadius="lg">
        {steps.map((step, index) => (
          <Box
            key={step}
            w="8px"
            h="8px"
            bg={index <= currentIndex ? 'blue.500' : 'gray.300'}
            borderRadius="full"
            transition="background-color 0.3s ease"
            animation={index === currentIndex ? `${typingPulse} 2s ease-in-out infinite` : undefined}
          />
        ))}
        <Text fontSize="xs" color="gray.600" ml={2} textTransform="capitalize">
          {currentStep}
        </Text>
      </HStack>
    </MotionBox>
  );
};

// Message reactions
interface MessageReactionsProps {
  reactions: { [key: string]: number };
  onReactionClick?: (reaction: string) => void;
  isVisible?: boolean;
}

export const MessageReactions: React.FC<MessageReactionsProps> = ({
  reactions,
  onReactionClick,
  isVisible = true
}) => {
  const reactionEmojis: { [key: string]: string } = {
    like: '👍',
    love: '❤️',
    laugh: '😂',
    wow: '😮',
    sad: '😢',
    angry: '😠',
    helpful: '💡',
    bookmark: '🔖',
  };

  return (
    <AnimatePresence>
      {isVisible && Object.keys(reactions).length > 0 && (
        <MotionBox
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.8 }}
          transition={{ duration: 0.3 }}
        >
          <HStack spacing={1} mt={2} flexWrap="wrap">
            {Object.entries(reactions).map(([reaction, count]) => (
              <Box
                key={reaction}
                bg="gray.100"
                borderRadius="full"
                px={2}
                py={1}
                fontSize="xs"
                cursor="pointer"
                _hover={{ bg: "gray.200" }}
                onClick={() => onReactionClick?.(reaction)}
                animation={`${readReceiptPop} 0.3s ease-out`}
              >
                <HStack spacing={1}>
                  <Text>{reactionEmojis[reaction] || '👍'}</Text>
                  <Text fontWeight="medium">{count}</Text>
                </HStack>
              </Box>
            ))}
          </HStack>
        </MotionBox>
      )}
    </AnimatePresence>
  );
};

// Staggered message animation
interface StaggeredMessagesProps {
  children: React.ReactNode[];
  staggerDelay?: number;
}

export const StaggeredMessages: React.FC<StaggeredMessagesProps> = ({
  children,
  staggerDelay = 0.1
}) => {
  return (
    <VStack spacing={4} align="stretch">
      {children.map((child, index) => (
        <MotionBox
          key={index}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ 
            duration: 0.5,
            delay: index * staggerDelay,
            ease: "easeOut"
          }}
        >
          {child}
        </MotionBox>
      ))}
    </VStack>
  );
};

// Export animation keyframes for external use
export const conversationAnimations = {
  typingDots,
  typingPulse,
  messageSlideIn,
  bubbleFloat,
  readReceiptPop,
  heartbeat,
  voiceWave,
  personalityGlow,
  thinkingAnimation,
};

export default {
  TypingIndicator,
  MessageBubble,
  ReadReceipt,
  PersonalityIndicator,
  VoiceWave,
  ThinkingAnimation,
  ConversationFlow,
  MessageReactions,
  StaggeredMessages,
  conversationAnimations,
}; 