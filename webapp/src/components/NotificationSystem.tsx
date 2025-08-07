import React, { createContext, useContext, useCallback, useState } from 'react';
import { Box, useToast, Portal, VStack, Text, IconButton, Flex } from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import { FiX, FiInfo, FiCheck, FiAlertTriangle, FiAlertOctagon } from 'react-icons/fi';

interface Notification {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
  duration?: number;
  isClosable?: boolean;
  position?: 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';
  onClose?: () => void;
}

interface NotificationContextType {
  showNotification: (notification: Omit<Notification, 'id'>) => string;
  removeNotification: (id: string) => void;
  clearAllNotifications: () => void;
}

const NotificationContext = createContext<NotificationContextType | undefined>(undefined);

export const useNotification = () => {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotification must be used within a NotificationProvider');
  }
  return context;
};

const getNotificationIcon = (type: Notification['type']) => {
  switch (type) {
    case 'info':
      return FiInfo;
    case 'success':
      return FiCheck;
    case 'warning':
      return FiAlertTriangle;
    case 'error':
      return FiAlertOctagon;
    default:
      return FiInfo;
  }
};

const getNotificationColor = (type: Notification['type']) => {
  switch (type) {
    case 'info':
      return 'blue';
    case 'success':
      return 'green';
    case 'warning':
      return 'orange';
    case 'error':
      return 'red';
    default:
      return 'blue';
  }
};

const NotificationItem: React.FC<{
  notification: Notification;
  onRemove: (id: string) => void;
}> = ({ notification, onRemove }) => {
  const Icon = getNotificationIcon(notification.type);
  const color = getNotificationColor(notification.type);

  return (
    <motion.div
      initial={{ opacity: 0, x: 50 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 50 }}
      transition={{ duration: 0.2 }}
    >
      <Box
        bg="white"
        borderRadius="lg"
        boxShadow="lg"
        p={4}
        mb={4}
        maxW="sm"
        borderLeft="4px"
        borderLeftColor={`${color}.500`}
      >
        <Flex alignItems="flex-start">
          <Box color={`${color}.500`} mr={3} mt={1}>
            <Icon size={20} />
          </Box>
          <Box flex={1}>
            <Text fontWeight="bold" fontSize="sm">
              {notification.title}
            </Text>
            <Text fontSize="sm" color="gray.600" mt={1}>
              {notification.message}
            </Text>
          </Box>
          {notification.isClosable && (
            <IconButton
              icon={<FiX />}
              aria-label="Close notification"
              size="sm"
              variant="ghost"
              onClick={() => onRemove(notification.id)}
            />
          )}
        </Flex>
      </Box>
    </motion.div>
  );
};

export const NotificationProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const toast = useToast();

  const showNotification = useCallback((notification: Omit<Notification, 'id'>) => {
    const id = Math.random().toString(36).substr(2, 9);
    const newNotification = {
      ...notification,
      id,
      isClosable: notification.isClosable ?? true,
      duration: notification.duration ?? 5000,
      position: notification.position ?? 'top-right'
    };

    setNotifications(prev => [...prev, newNotification]);

    if (newNotification.duration > 0) {
      setTimeout(() => {
        removeNotification(id);
      }, newNotification.duration);
    }

    // Also show as toast for accessibility
    toast({
      title: notification.title,
      description: notification.message,
      status: notification.type,
      duration: notification.duration,
      isClosable: notification.isClosable,
      position: notification.position
    });

    return id;
  }, [toast]);

  const removeNotification = useCallback((id: string) => {
    setNotifications(prev => prev.filter(notification => notification.id !== id));
  }, []);

  const clearAllNotifications = useCallback(() => {
    setNotifications([]);
  }, []);

  const value = {
    showNotification,
    removeNotification,
    clearAllNotifications
  };

  const getPositionStyle = (position: string) => {
    switch (position) {
      case 'top-right':
        return { top: 4, right: 4 };
      case 'top-left':
        return { top: 4, left: 4 };
      case 'bottom-right':
        return { bottom: 4, right: 4 };
      case 'bottom-left':
        return { bottom: 4, left: 4 };
      default:
        return { top: 4, right: 4 };
    }
  };

  return (
    <NotificationContext.Provider value={value}>
      {children}
      <Portal>
        {['top-right', 'top-left', 'bottom-right', 'bottom-left'].map(position => (
          <Box
            key={position}
            position="fixed"
            zIndex={9999}
            {...getPositionStyle(position)}
            maxW="sm"
          >
            <AnimatePresence>
              {notifications
                .filter(n => n.position === position)
                .map(notification => (
                  <NotificationItem
                    key={notification.id}
                    notification={notification}
                    onRemove={removeNotification}
                  />
                ))}
            </AnimatePresence>
          </Box>
        ))}
      </Portal>
    </NotificationContext.Provider>
  );
};

// Example usage:
// const { showNotification } = useNotification();
// showNotification({
//   type: 'success',
//   title: 'Success!',
//   message: 'Operation completed successfully.',
//   duration: 5000,
//   isClosable: true,
//   position: 'top-right'
// }); 