import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES, COLORS_VALUES } from '~/shared/config';

export const cardStyles = css`
  height: fit-content;
  width: 752px;
  .ant-card-body {
    padding: 48px 40px;

    @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
      (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
      padding: 28px 20px;
    }
  }
`;

export const titleStyles = css`
  margin: 0 !important;
  font-size: 36px !important;
  font-weight: 700;
  letter-spacing: 0.25px;
  color: ${COLORS_VALUES.PARAGRAPH_TEXT};

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 30px !important;
  }
`;

export const paragraphTextStyles = css`
  font-size: 16px;
  font-weight: 500;
  color: ${COLORS_VALUES.PARAGRAPH_TEXT};

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 16px;
  }
`;
