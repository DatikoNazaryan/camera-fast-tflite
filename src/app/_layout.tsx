import '@/src/locales/i18n';
import React from 'react';
import {
  Stack,
  DarkTheme,
  DefaultTheme,
  ThemeProvider,
} from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import * as SplashScreen from 'expo-splash-screen';
import 'react-native-reanimated';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { BottomSheetModalProvider } from '@gorhom/bottom-sheet';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { Provider } from 'react-redux';
import FilePickerModal from '@src/components/modals/FilePickerModal';
import { useColorScheme } from '@/src/hooks/use-color-scheme';
import { store, useAppSelector } from '@src/store';

SplashScreen.setOptions({ duration: 400, fade: true });

function AppContent() {
  const colorScheme = useColorScheme();

  const token = useAppSelector((state) => state.AuthenticationReduce.token,);


  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <BottomSheetModalProvider>
        <SafeAreaProvider>
          <ThemeProvider
            value={
              colorScheme === 'dark'
                ? DarkTheme
                : DefaultTheme
            }
          >
            <Stack screenOptions={{ headerShown: false }}>
              <Stack.Protected guard={!!token}>
                <Stack.Screen name="(tabs)" />
                <Stack.Screen name="camera" />
                <Stack.Screen name="single-hystory" />
              </Stack.Protected>
              <Stack.Protected guard={!token}>
                <Stack.Screen name="registration" />
              </Stack.Protected>
            </Stack>
            <FilePickerModal/>
            <StatusBar style="auto"/>
          </ThemeProvider>
        </SafeAreaProvider>
      </BottomSheetModalProvider>
    </GestureHandlerRootView>
  );
}

export default function RootLayout() {
  return (
    <Provider store={store}>
      <AppContent/>
    </Provider>
  );
}
