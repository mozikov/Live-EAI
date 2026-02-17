import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '~/shared/config';

export const ruleModalStyles = css`
  max-width: 80rem;
  img {
    max-width: 600px;
    max-height: 200px;
  }
  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    gap: 10px !important;

    img {
      max-width: 420px;
    }

    .modal-text-rule {
      width: auto !important;
    }
  }
`;
