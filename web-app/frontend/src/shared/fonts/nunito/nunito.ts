import { css } from '@emotion/react';
import nunitoFont from './Nunito.ttf';

export const nunitoFontStyle = css`
  @font-face {
    font-family: 'Nunito';
    src: url(${nunitoFont}) format('truetype');
  }
`;
