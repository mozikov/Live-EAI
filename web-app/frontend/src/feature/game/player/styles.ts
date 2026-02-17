import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES, COLORS_VALUES } from '~/shared/config';

export const firstPlayerCardStyles = (isActive: boolean) => css`
  height: 100%;
  padding: 20px;
  width: 640px;
  gap: 30px;
  border-radius: 16px;
  background-color: ${isActive
    ? COLORS_VALUES.CARD_ACTIVE_BACKGROUND
    : COLORS_VALUES.LIGHT_BEIGE};
  transition: background-color 0.5s ease-in-out;

  position: relative;
  overflow: hidden;

  ::before {
    content: '';
    position: absolute;
    top: 50%;
    right: -135px;
    transform: translateY(-50%);
    width: 250px;
    height: 250px;
    background-color: #faf6f2;
    border-radius: 50%;
  }

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    width: 500px;
    gap: 10px;
  }
`;

export const secondPlayerCardStyles = css`
  height: 100%;
  padding: 20px;
  width: 640px;
  border-radius: 16px;
  gap: 40px;
  background-color: ${COLORS_VALUES.LIGHT_BEIGE};
  position: relative;
  overflow: hidden;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    width: 500px;
    gap: 20px;
  }
  ::before {
    content: '';
    position: absolute;
    top: 50%;
    left: -135px;
    transform: translateY(-50%);
    width: 250px;
    height: 250px;
    background-color: #faf6f2;
    border-radius: 50%;
  }
`;

export const gameTextStyles = css`
  width: 280px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 20px !important;
  }
`;

export const imageStyles = css`
  width: 418px;
  max-height: 276px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    gap: 20px;
    width: 300px;
    max-height: 190px;
  }
`;

export const loadingTextStyles = css`
  font-size: 20px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 16px;
  }
`;

export const avatarVideoStyles = css`
  border-radius: 50%;
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 5% top;
  transition: opacity 0.5s ease;
`;

export const avatarVideoWrapperStyles = css`
  position: relative;
  width: 300px;
  height: 300px;

  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    width: 250px;
    height: 250px;
  }
`;
