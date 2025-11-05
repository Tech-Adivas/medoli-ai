import { Tabs } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { Ionicons } from '@expo/vector-icons';

export default function RootLayout() {
  return (
    <>
      <Tabs
        screenOptions={{
          headerShown: false,
          tabBarActiveTintColor: '#38BDF8'
        }}
      >
        <Tabs.Screen
          name="index"
          options={{
            title: 'Home',
            tabBarIcon: ({ color, size }) => <Ionicons name="grid-outline" color={color} size={size} />
          }}
        />
        <Tabs.Screen
          name="wholesale"
          options={{
            title: 'Wholesale',
            tabBarIcon: ({ color, size }) => (
              <Ionicons name="business-outline" color={color} size={size} />
            )
          }}
        />
        <Tabs.Screen
          name="retail"
          options={{
            title: 'Retail',
            tabBarIcon: ({ color, size }) => <Ionicons name="cart-outline" color={color} size={size} />
          }}
        />
      </Tabs>
      <StatusBar style="light" />
    </>
  );
}
