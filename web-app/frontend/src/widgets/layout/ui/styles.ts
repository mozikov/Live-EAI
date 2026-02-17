import { css } from '@emotion/react';

import { GAME_THEME_VIEW, GameNameEnum } from '~/entities/game';
import { BREAKPOINTS_VALUES } from '~/shared/config';

export const headerTitleStyles = (name?: GameNameEnum) => css`
  font-family: 'Nunito', sans-serif;
  color: ${name
    ? GAME_THEME_VIEW[name].titleColor
    : GAME_THEME_VIEW.default.titleColor};
  font-size: 125px;
  text-align: center;
  font-style: normal;
  font-weight: 900;
  line-height: 100%;
  text-transform: uppercase;
  width: max-content;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 70px;
  }
`;

export const headerInfoStyle = css`
  width: 100px;
  position: absolute;
  top: 0;
`;

export const layoutWrapperStyles = css`
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100dvh;
  gap: 38px;
`;

export const contentWrapperStyles = css`
  display: flex;
  flex-direction: column;
  place-content: center;
  height: 100%;
  gap: 40px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    gap: 20px;
  }
`;

export const mainWrapperStyles = (name?: GameNameEnum) => css`
    {/* TODO: Добавить правило в prettier для возможности добавления двойных кавычек */}
    {/* prettier-ignore */}
  background-image: url("${
    name
      ? GAME_THEME_VIEW[name].backgroundImage
      : GAME_THEME_VIEW.default.backgroundImage
  }");
  background-position: center;
  background-repeat: no-repeat;
  background-size: cover;
  display: flex;
  justify-content: center;
  flex-grow: 1;
  height: 100dvh;
  overflow: auto;
`;
