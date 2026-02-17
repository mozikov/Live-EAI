import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '~/shared/config';

export const gameWrapperStyles = css`
  height: 700px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    height: 450px;
  }
`;
