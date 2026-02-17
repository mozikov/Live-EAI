import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES, COLORS_VALUES } from '~/shared/config';

export const tabsStyles = css`
  .ant-tabs-nav-wrap {
    margin-bottom: -1px;
    z-index: 1000;
  }
  .ant-tabs-nav {
    margin: 0;
  }
  .ant-tabs-nav::before {
    border-bottom: none;
  }
  .ant-tabs-tab {
    font-size: 20px;
    border-radius: 16px 16px 0 0 !important;

    @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
      (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
      font-size: 16px;
    }
  }
  .ant-tabs-content,
  .ant-tabs-tabpane {
    height: 100%;
  }
  .ant-tabs-tab-active {
    border-color: ${COLORS_VALUES.BORDER} !important;
    border-bottom: none !important;
  }
  .ant-tabs-nav,
  .ant-tabs-tab {
    border-bottom-color: ${COLORS_VALUES.BORDER} !important;
  }
`;

export const cardWrapperStyles = css`
  width: 528px;
  border-radius: 0 0 16px 16px;
  border-color: ${COLORS_VALUES.BORDER};
  .ant-card-body {
    padding: 36px;
  }
`;

export const formWrapperStyles = css`
  .ant-input {
    font-size: 16px;

    //TODO: Уточнить дизайн placeholder в input
    &::placeholder {
      //color: ${COLORS_VALUES.TEXT};
    }
  }
`;

export const checkboxStyles = css`
  align-items: normal;

  .ant-typography {
    font-size: 16px;
  }

  .ant-checkbox {
    align-self: baseline;
  }
  .ant-checkbox-inner {
    width: 20px;
    height: 20px;

    &::after {
      width: 8px;
      height: 12px;
    }
  }

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    .ant-checkbox-inner {
      width: 16px;
      height: 16px;

      &::after {
        width: 8px;
        height: 8px;
      }
    }
  }
`;

export const radioStyles = css`
  .ant-radio-wrapper {
    font-size: 14px;
  }

  .ant-form-item-label label {
    font-size: 16px;
  }
`;

export const formSecondWrapperStyles = css`
  gap: 56px;
`;

export const formThirdWrapperStyles = css`
  gap: 20px;
`;

export const formFourthWrapperStyles = css`
  gap: 36px;
`;
