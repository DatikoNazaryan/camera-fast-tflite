import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import { getLocales } from 'expo-localization';
import secureStorage from '@/src/utils/secureStorage';

const deviceLanguage =
  secureStorage.getString('language') ||
  getLocales()[0]?.languageCode ||
  'hy';

if (!i18n.isInitialized) {
  i18n
    .use(initReactI18next)
    .init({
      lng: ['en', 'hy', 'ru'].includes(deviceLanguage)
        ? deviceLanguage
        : 'hy',

      fallbackLng: 'hy',

      resources: {
        en: {
          translation: require('./en.json'),
        },
        hy: {
          translation: require('./hy.json'),
        },
        ru: {
          translation: require('./ru.json'),
        },
      },

      interpolation: {
        escapeValue: false,
      },
    })
    .catch(console.error);

  i18n.on('languageChanged', (language: string) => {
    secureStorage.setString('language', language);
  });
}

// Switch in place: reloading the JS runtime crashes on iOS
// (vision-camera-resize-plugin frees buffers of the destroyed runtime).
export function changeLanguage(language: string) {
  secureStorage.setString('language', language);
  return i18n.changeLanguage(language).catch(console.error);
}

export const { t } = i18n;

export default i18n;
