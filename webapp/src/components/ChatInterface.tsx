import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Input,
  Button,
  IconButton,
  useColorModeValue,
  Flex,
  Avatar,
  Badge,
  Spinner,
  useToast,
  Card,
  CardBody,
  Divider,
  Textarea,
  Tooltip,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Image,
  Progress,
} from '@chakra-ui/react';
import {
  FaMicrophone,
  FaMicrophoneSlash,
  FaPaperPlane,
  FaCamera,
  FaImage,
  FaFileUpload,
  FaTimes,
  FaPlay,
  FaPause,
  FaVolumeUp,
  FaVolumeMute,
  FaDownload,
  FaShare,
  FaHeart,
  FaRegHeart,
} from 'react-icons/fa';

interface ChatMessage {
  id: string;
  text: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  type: 'text' | 'voice' | 'image' | 'file';
  metadata?: {
    fileName?: string;
    fileSize?: string;
    imageUrl?: string;
    voiceUrl?: string;
    duration?: number;
  };
  isStreaming?: boolean;
}

interface ChatInterfaceProps {
  messages: ChatMessage[];
  onSendMessage: (message: string, type: 'text' | 'voice' | 'image' | 'file') => void;
  onVoiceInput: () => void;
  isListening: boolean;
  isLoading: boolean;
  isStreaming?: boolean;
  streamingMessage?: string;
  onFileUpload?: (file: File) => void;
  onImageCapture?: () => void;
  onToggleVoiceOutput?: () => void;
  isVoiceOutputEnabled?: boolean;
  className?: string;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  onSendMessage,
  onVoiceInput,
  isListening,
  isLoading,
  isStreaming = false,
  streamingMessage = '',
  onFileUpload,
  onImageCapture,
  onToggleVoiceOutput,
  isVoiceOutputEnabled = false,
  className,
}) => {
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();
  const { isOpen: isImageModalOpen, onOpen: onImageModalOpen, onClose: onImageModalClose } = useDisclosure();

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const inputBgColor = useColorModeValue('gray.50', 'gray.700');
  const messageBgColor = useColorModeValue('gray.100', 'gray.700');
  const aiMessageBgColor = useColorModeValue('health.50', 'health.900');

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingMessage]);

  const handleSendMessage = () => {
    if (inputMessage.trim() && !isLoading) {
      onSendMessage(inputMessage.trim(), 'text');
      setInputMessage('');
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && onFileUpload) {
      onFileUpload(file);
    }
  };

  const handleImageCapture = () => {
    if (onImageCapture) {
      onImageCapture();
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const renderMessage = (message: ChatMessage) => {
    const isUser = message.sender === 'user';
    const isStreamingMsg = message.isStreaming || (isStreaming && message.id === messages[messages.length - 1]?.id);

    return (
      <Flex
        key={message.id}
        justify={isUser ? 'flex-end' : 'flex-start'}
        mb={4}
        px={[2, 4]}
      >
        <Box
          maxW={['85%', '70%']}
          bg={isUser ? messageBgColor : aiMessageBgColor}
          borderRadius="xl"
          p={[3, 4]}
          position="relative"
          boxShadow="sm"
        >
          {/* Message Header */}
          <HStack justify="space-between" mb={2} align="center">
            <HStack spacing={2}>
              <Avatar
                size="xs"
                name={isUser ? 'You' : 'Medoli AI'}
                src={isUser ? undefined : '/ai-avatar.png'}
                bg={isUser ? 'health.500' : 'brand.500'}
              />
              <Text fontSize="sm" fontWeight="medium" color={useColorModeValue('gray.600', 'gray.300')}>
                {isUser ? 'You' : 'Medoli AI'}
              </Text>
            </HStack>
            <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
              {formatTime(message.timestamp)}
            </Text>
          </HStack>

          {/* Message Content */}
          <Box>
            {message.type === 'text' && (
              <Text fontSize={['sm', 'md']} lineHeight="1.6">
                {message.text}
                {isStreamingMsg && <Spinner size="xs" ml={2} />}
              </Text>
            )}

            {message.type === 'voice' && (
              <HStack spacing={3}>
                <IconButton
                  icon={<FaPlay />}
                  aria-label="Play voice message"
                  size="sm"
                  variant="ghost"
                  colorScheme="health"
                />
                <Text fontSize="sm" color={useColorModeValue('gray.600', 'gray.300')}>
                  Voice message
                </Text>
                {message.metadata?.duration && (
                  <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
                    {Math.round(message.metadata.duration)}s
                  </Text>
                )}
              </HStack>
            )}

            {message.type === 'image' && (
              <VStack spacing={2} align="stretch">
                <Image
                  src={message.metadata?.imageUrl}
                  alt="Uploaded image"
                  borderRadius="lg"
                  maxH="200px"
                  objectFit="cover"
                  cursor="pointer"
                  onClick={onImageModalOpen}
                />
                <Text fontSize="sm" color={useColorModeValue('gray.600', 'gray.300')}>
                  Image uploaded
                </Text>
              </VStack>
            )}

            {message.type === 'file' && (
              <HStack spacing={3} p={3} bg={useColorModeValue('gray.50', 'gray.600')} borderRadius="md">
                <FaFileUpload />
                <VStack align="start" spacing={1} flex="1">
                  <Text fontSize="sm" fontWeight="medium">
                    {message.metadata?.fileName}
                  </Text>
                  <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
                    {message.metadata?.fileSize}
                  </Text>
                </VStack>
                <IconButton
                  icon={<FaDownload />}
                  aria-label="Download file"
                  size="sm"
                  variant="ghost"
                />
              </HStack>
            )}
          </Box>

          {/* Message Actions */}
          <HStack justify="flex-end" mt={2} spacing={1}>
            {!isUser && (
              <>
                <IconButton
                  icon={<FaRegHeart />}
                  aria-label="Like message"
                  size="xs"
                  variant="ghost"
                  colorScheme="red"
                />
                <IconButton
                  icon={<FaShare />}
                  aria-label="Share message"
                  size="xs"
                  variant="ghost"
                />
              </>
            )}
          </HStack>
        </Box>
      </Flex>
    );
  };

  return (
    <Box className={className} h="100vh" display="flex" flexDirection="column">
      {/* Messages Area */}
      <Box
        flex="1"
        overflowY="auto"
        bg={useColorModeValue('gray.50', 'gray.900')}
        px={[2, 4]}
        py={4}
      >
        <VStack spacing={0} align="stretch">
          {messages.map(renderMessage)}
          
          {/* Streaming Message */}
          {isStreaming && streamingMessage && (
            <Flex justify="flex-start" mb={4} px={[2, 4]}>
              <Box
                maxW={['85%', '70%']}
                bg={aiMessageBgColor}
                borderRadius="xl"
                p={[3, 4]}
                boxShadow="sm"
              >
                <HStack justify="space-between" mb={2}>
                  <HStack spacing={2}>
                    <Avatar size="xs" name="Medoli AI" bg="brand.500" />
                    <Text fontSize="sm" fontWeight="medium" color={useColorModeValue('gray.600', 'gray.300')}>
                      Medoli AI
                    </Text>
                  </HStack>
                  <Spinner size="xs" />
                </HStack>
                <Text fontSize={['sm', 'md']} lineHeight="1.6">
                  {streamingMessage}
                </Text>
              </Box>
            </Flex>
          )}
          
          <div ref={messagesEndRef} />
        </VStack>
      </Box>

      {/* Connection Status */}
      {!isLoading && messages.length === 0 && (
        <Alert status="info" mx={[2, 4]} mb={4}>
          <AlertIcon />
          <Box>
            <AlertTitle>Welcome to Medoli AI!</AlertTitle>
            <AlertDescription>
              Start a conversation by typing a message or using voice input.
            </AlertDescription>
          </Box>
        </Alert>
      )}

      {/* Input Area */}
      <Box
        bg={bgColor}
        borderTop="1px solid"
        borderColor={borderColor}
        p={[3, 4]}
        position="sticky"
        bottom={0}
      >
        <VStack spacing={3}>
          {/* Voice Output Toggle */}
          {onToggleVoiceOutput && (
            <HStack justify="center" w="full">
              <Button
                leftIcon={isVoiceOutputEnabled ? <FaVolumeUp /> : <FaVolumeMute />}
                variant="ghost"
                size="sm"
                onClick={onToggleVoiceOutput}
                colorScheme={isVoiceOutputEnabled ? 'health' : 'gray'}
              >
                {isVoiceOutputEnabled ? 'Voice On' : 'Voice Off'}
              </Button>
            </HStack>
          )}

          {/* Main Input */}
          <HStack spacing={[2, 3]} w="full">
            {/* Voice Input */}
            <IconButton
              icon={isListening ? <FaMicrophoneSlash /> : <FaMicrophone />}
              aria-label="Voice input"
              colorScheme={isListening ? 'red' : 'health'}
              variant={isListening ? 'solid' : 'ghost'}
              size="lg"
              onClick={onVoiceInput}
              isLoading={isListening}
            />

            {/* Text Input */}
            <Box flex="1" position="relative">
              <Textarea
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message..."
                resize="none"
                rows={1}
                minH="44px"
                maxH="120px"
                bg={inputBgColor}
                border="1px solid"
                borderColor={borderColor}
                _focus={{
                  borderColor: 'health.500',
                  boxShadow: '0 0 0 1px var(--chakra-colors-health-500)',
                }}
                pr="80px"
              />
              
              {/* Send Button */}
              <IconButton
                icon={<FaPaperPlane />}
                aria-label="Send message"
                colorScheme="health"
                size="sm"
                position="absolute"
                right={2}
                bottom={2}
                onClick={handleSendMessage}
                isDisabled={!inputMessage.trim() || isLoading}
                isLoading={isLoading}
              />
            </Box>

            {/* File Upload */}
            {onFileUpload && (
              <IconButton
                icon={<FaFileUpload />}
                aria-label="Upload file"
                variant="ghost"
                size="lg"
                onClick={() => fileInputRef.current?.click()}
                isDisabled={isLoading}
              />
            )}

            {/* Image Capture */}
            {onImageCapture && (
              <IconButton
                icon={<FaCamera />}
                aria-label="Take photo"
                variant="ghost"
                size="lg"
                onClick={handleImageCapture}
                isDisabled={isLoading}
              />
            )}
          </HStack>

          {/* File Input (Hidden) */}
          <input
            ref={fileInputRef}
            type="file"
            onChange={handleFileUpload}
            style={{ display: 'none' }}
            accept="image/*,.pdf,.doc,.docx,.txt"
          />
        </VStack>
      </Box>

      {/* Image Modal */}
      <Modal isOpen={isImageModalOpen} onClose={onImageModalClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Image Preview</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            <Image
              src={messages.find(m => m.type === 'image')?.metadata?.imageUrl}
              alt="Full size image"
              borderRadius="lg"
              w="full"
            />
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
}; 