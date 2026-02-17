import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '~/shared/config';

export const signInWrapperStyles = css`
  height: 510px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    height: 450px;
    width: 1100px;
  }
`;
