import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '~/shared/config';

export const cardStyles = css`
  border-radius: 16px;
  height: 510px;
  width: 528px;
  padding: 61px 36px;

  .ant-card-body {
    padding: 0 !important;
  }

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    width: 500px;
    height: 450px;

    img {
      width: 250px;
      height: 150px;
    }
  }
`;
