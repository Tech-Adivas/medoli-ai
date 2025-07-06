import React from 'react';
import { Box, Flex, Container } from '@chakra-ui/react';

interface LayoutProps {
  children: React.ReactNode;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string } | null;
  onLogout?: () => void;
  onNavigate?: (view: string) => void;
  currentView?: string;
}

const Layout: React.FC<LayoutProps> = ({ 
  children, 
  user, 
  onLogout, 
  onNavigate, 
  currentView = 'dashboard' 
}) => {
  return (
    <Flex direction="column" minH="100vh">
      <Box as="header" bg="blue.500" color="white" p={4}>
        <Container maxW="container.xl">
          <Box>
            Medoli AI - Healthcare Assistant
          </Box>
        </Container>
      </Box>
      
      <Box flex={1} bg="gray.50">
        <Container maxW="container.xl" py={6}>
          {children}
        </Container>
      </Box>
    </Flex>
  );
};

export default Layout;