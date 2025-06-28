import React from 'react';
import { Box, Text, Button } from '@chakra-ui/react';

export const TestComponent: React.FC = () => {
  const [count, setCount] = React.useState(0);

  const handleClick = () => {
    try {
      setCount(prev => prev + 1);
    } catch (error) {
      console.error('Error in test component:', error);
    }
  };

  return (
    <Box p={4} border="1px solid" borderColor="gray.200" borderRadius="md">
      <Text>Test Component - Count: {count}</Text>
      <Button onClick={handleClick} mt={2}>
        Increment
      </Button>
    </Box>
  );
}; 