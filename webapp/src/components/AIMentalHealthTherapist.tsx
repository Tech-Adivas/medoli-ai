import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Textarea, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Alert, AlertIcon
} from '@chakra-ui/react';
import { FaBrain, FaComments, FaHeartbeat, FaExclamationTriangle, FaCheckCircle, FaUserMd, FaRobot } from 'react-icons/fa';

interface TherapyMessage {
  sender: 'user' | 'ai';
  text: string;
  timestamp: string;
}

interface CrisisAlert {
  detected: boolean;
  message: string;
}

export const AIMentalHealthTherapist: React.FC<{ onBack?: () => void }> = ({ onBack }) => {
  const [messages, setMessages] = useState<TherapyMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [crisis, setCrisis] = useState<CrisisAlert | null>(null);
  const toast = useToast();

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMsg: TherapyMessage = {
      sender: 'user',
      text: input,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    setCrisis(null);
    try {
      // Send to AI backend for therapy response and crisis detection
      const res = await fetch('/api/mental-health/therapy', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMsg.text }),
      });
      if (!res.ok) throw new Error('Therapy session failed');
      const data = await res.json();
      setMessages((prev) => [...prev, { sender: 'ai', text: data.response, timestamp: new Date().toISOString() }]);
      if (data.crisis && data.crisis.detected) {
        setCrisis(data.crisis);
        toast({ title: 'Crisis Detected', description: data.crisis.message, status: 'error', duration: 6000 });
      }
    } catch (err: any) {
      toast({ title: 'Error', description: err.message, status: 'error' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box p={6} maxW="700px" mx="auto">
      <HStack mb={4} justify="space-between">
        <Heading size="lg">AI Mental Health Therapist</Heading>
        {onBack && <Button onClick={onBack} variant="outline">Back</Button>}
      </HStack>
      <Text mb={4} color="gray.600">Confidential, evidence-based therapy sessions with real-time crisis detection and support.</Text>
      <Card mb={6}>
        <CardBody>
          <VStack spacing={4} align="stretch">
            <Box maxH="300px" overflowY="auto" bg="gray.50" borderRadius="md" p={3} borderWidth={1} mb={2}>
              {messages.length === 0 && <Text color="gray.400">Start your session by typing a message below.</Text>}
              {messages.map((msg, i) => (
                <HStack key={i} align="start" mb={2}>
                  <Box as={msg.sender === 'user' ? FaUserMd : FaRobot} color={msg.sender === 'user' ? 'blue.400' : 'purple.400'} mt={1} />
                  <Box bg={msg.sender === 'user' ? 'blue.50' : 'purple.50'} borderRadius="md" p={2} minW={0} flex={1}>
                    <Text fontSize="sm" color="gray.800">{msg.text}</Text>
                    <Text fontSize="xs" color="gray.400" mt={1}>{new Date(msg.timestamp).toLocaleTimeString()}</Text>
                  </Box>
                </HStack>
              ))}
            </Box>
            {crisis && crisis.detected && (
              <Alert status="error" mb={2}>
                <AlertIcon />
                <Text fontWeight="bold">Crisis Detected: {crisis.message}</Text>
              </Alert>
            )}
            <Textarea
              placeholder="Type your message..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } }}
              isDisabled={loading}
              minH="60px"
            />
            <Button colorScheme="purple" onClick={sendMessage} isLoading={loading} leftIcon={<FaComments />}>Send</Button>
          </VStack>
        </CardBody>
      </Card>
    </Box>
  );
};

export default AIMentalHealthTherapist; 