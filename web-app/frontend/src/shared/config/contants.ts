export const enum BREAKPOINTS_VALUES {
  // TODO: Добавить больше экранов
  // MAX_TABLET_HEIGHT = 950,
  MAX_DESKTOP_HEIGHT = 1300,
  MAX_DESKTOP_WIDTH = 1440,
}

export const enum COLORS_VALUES {
  PRIMARY = '#2FBEAD',
  TEXT = '#3F3F46',
  SECOND_TEXT = '#71717a',
  TITLE_TEXT = '#d4d4d8',
  BORDER = '#e8d5c4',
  PARAGRAPH_TEXT = '#52525b',
  BACKGROUND = '#faf6f2',
  LIGHT_BEIGE = '#f2eee9',
  CARD_ACTIVE_BACKGROUND = '#FFFFFF',
  LIGHT_GRAY = '#A1A1AA',
  ALMOND = '#E8D5C4',
}

export enum LanguageEnum {
  RU = 'ru',
  EN = 'en',
}

export enum HostNameEnum {
  'localhost' = 'localhost',
  '89.232.161.237' = '89.232.161.237',
}

export const LanguageByHostNameEnum: Record<
  HostNameEnum,
  { lang: LanguageEnum }
> = {
  [HostNameEnum.localhost]: { lang: LanguageEnum.EN },
  [HostNameEnum['89.232.161.237']]: { lang: LanguageEnum.EN },
};

export const TOKEN_AUTH_LOCALSTORAGE_KEY = 'token-auth';
export const LANGUAGE_LOCALSTORAGE_KEY = 'i18nextLng';
export const IS_FOOTER = import.meta.env.VITE_IS_FOOTER === 'true';

const currentProtocol = window.location.protocol;
const currentHost = window.location.host;
const defaultWebSocketUrl = `${currentProtocol === 'https:' ? 'wss://' : 'ws://'}${currentHost}/api/games/play/`;
const defaultApiUrl = `${currentProtocol}//${currentHost}/api/`;

export const BASE_PLAY_GAME_WEBSOCKET_URL =
  import.meta.env.VITE_BASE_PLAY_GAME_WEBSOCKET_URL &&
  import.meta.env.VITE_BASE_PLAY_GAME_WEBSOCKET_URL.trim()
    ? import.meta.env.VITE_BASE_PLAY_GAME_WEBSOCKET_URL
    : defaultWebSocketUrl;

export const BASE_API_URL =
  import.meta.env.VITE_BASE_API_URL && import.meta.env.VITE_BASE_API_URL.trim()
    ? import.meta.env.VITE_BASE_API_URL
    : defaultApiUrl;

export const enum QueryParamEnum {
  isEmotion = 'is_emotion',
  lang = 'lang',
}
