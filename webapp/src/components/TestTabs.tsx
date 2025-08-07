import React, { useState } from 'react';
import {
  Box,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Text,
  VStack,
} from '@chakra-ui/react';

const TestTabs: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);

  return (
    <Box p={6}>
      <Text fontSize="lg" fontWeight="bold" mb={4}>
        Test Tabs - Active Tab: {activeTab}
      </Text>
      
      <Tabs index={activeTab} onChange={setActiveTab}>
        <TabList>
          <Tab>Tab 1</Tab>
          <Tab>Tab 2</Tab>
        </TabList>
        
        <TabPanels>
          <TabPanel>
            <VStack spacing={4}>
              <Text>This is Tab 1 content</Text>
              <Box p={4} bg="blue.50" borderRadius="lg">
                <Text>Blue background test</Text>
              </Box>
            </VStack>
          </TabPanel>
          
          <TabPanel>
            <VStack spacing={4}>
              <Text>This is Tab 2 content</Text>
              <Box p={4} bg="green.50" borderRadius="lg">
                <Text>Green background test</Text>
              </Box>
            </VStack>
          </TabPanel>
        </TabPanels>
      </Tabs>
    </Box>
  );
};

export default TestTabs; 