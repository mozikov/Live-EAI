import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

import Backend from 'i18next-http-backend';
import LanguageDetector from 'i18next-browser-languagedetector';

import { LanguageByHostNameEnum } from './contants.ts';

const isDev = process.env.NODE_ENV === 'development';

const HOSTNAME_LANG = import.meta.env.VITE_HOSTNAME_LANG_VALUES
  ? JSON.parse(import.meta.env.VITE_HOSTNAME_LANG_VALUES)
  : LanguageByHostNameEnum;

i18n
  .use(Backend)
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    fallbackLng: 'ru',
    lng:
      !localStorage.getItem('i18nextLng') &&
      HOSTNAME_LANG[window.location.hostname]?.lang
        ? HOSTNAME_LANG[window.location.hostname].lang
        : !localStorage.getItem('i18nextLng') &&
            !HOSTNAME_LANG[window.location.hostname]?.lang
          ? 'ru'
          : undefined,

    debug: isDev,
    interpolation: {
      escapeValue: false,
    },

    backend: {
      loadPath: '/locales/{{lng}}/{{ns}}.json',
    },
  });

export default i18n;
