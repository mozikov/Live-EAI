import { css, Global } from '@emotion/react';

import { COLORS_VALUES } from '~/shared/config';

const globalStyles = css`
  body {
    font-family: 'Inter', sans-serif;
    background-color: ${COLORS_VALUES.BACKGROUND};
    font-style: normal;
    line-height: 150%;
    font-weight: 400;
    font-size: 12px;
    margin: 0;

    min-height: 100%;
    scroll-behavior: smooth;
    text-rendering: optimizeSpeed;

    overflow-x: hidden;
  }

  body,
  html,
  #root {
    height: 100%;
  }

  *,
  *::before,
  *::after {
    box-sizing: border-box;
  }
`;

export const GlobalStyles = () => <Global styles={globalStyles} />;
