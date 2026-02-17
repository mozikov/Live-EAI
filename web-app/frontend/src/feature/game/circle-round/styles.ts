import { css } from '@emotion/react';

import { GAME_THEME_VIEW, GameNameEnum } from '~/entities/game';

export const circleStyles = css`
  width: 220px;
  position: absolute;
  left: 0;
  right: 0;
  margin-left: auto;
  margin-right: auto;
  z-index: 1;
`;

export const currentRoundStyles = (name?: GameNameEnum) => css`
  font-family: 'Nunito', sans-serif;
  text-align: center;
  font-size: 170px;
  font-weight: bold;
  color: ${name
    ? GAME_THEME_VIEW[name].titleColor
    : GAME_THEME_VIEW.default.titleColor};
  transition: transform 0.5s ease-in-out;
  transform: scale(${Math.random() * 0.1 + 1});
`;
