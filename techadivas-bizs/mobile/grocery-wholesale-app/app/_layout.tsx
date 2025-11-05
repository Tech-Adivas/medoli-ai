import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

export default function RootLayout() {
  return (
    <>
      <Stack>
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="routes" options={{ title: 'Delivery Routes' }} />
      </Stack>
      <StatusBar style="light" />
    </>
  );
}
