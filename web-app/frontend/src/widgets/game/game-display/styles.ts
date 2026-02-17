import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES, COLORS_VALUES } from '~/shared/config';

export const playerInfoStyles = {
  container: { justifyContent: 'space-between', width: '100%' },
  text: { fontSize: 16 },
  titleText: { fontWeight: 'bold', fontSize: 23 },
  scoreText: { fontSize: 23, color: COLORS_VALUES.PRIMARY },
};

export const gameDisplayStyles = css`
  position: absolute;
  top: -25px;
  bottom: 0;
  right: 0;
  left: 250px;
  width: 357px;
  border-color: #16141c;
  border-radius: 12px;
  background: ${COLORS_VALUES.LIGHT_BEIGE};
  height: 48px;
  text-align: center;
  display: flex;
  place-content: center;
  align-items: center;

  .ant-card-body {
    padding: 0;
  }
`;

export const gameDisplayCardWrapperStyles = css`
  position: relative;
  border-color: #16141c;
  border-radius: 12px;
  width: 864px;
  height: 148px;
  background: ${COLORS_VALUES.LIGHT_BEIGE};

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    height: 135px;
  }
`;

export const gameDisplayWrapperStyles = css`
  gap: 20px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    gap: 15px;
  }
`;
