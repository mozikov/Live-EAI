import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { KuhnPokerCardType } from '~/entities/game';

type PlayingCardProps = {
  card: KuhnPokerCardType | null;
  isHidden?: boolean;
  size?: 'small' | 'medium' | 'large';
  isWinner?: boolean;
};

const cardConfig: Record<KuhnPokerCardType, { symbol: string; name: string }> = {
  J: { symbol: 'J', name: 'Jack' },
  Q: { symbol: 'Q', name: 'Queen' },
  K: { symbol: 'K', name: 'King' },
};

const sizeConfig = {
  small: { width: 50, height: 70, fontSize: '1.5rem' },
  medium: { width: 80, height: 112, fontSize: '2.5rem' },
  large: { width: 120, height: 168, fontSize: '4rem' },
};

export const PlayingCard = ({
  card,
  isHidden = false,
  size = 'medium',
  isWinner = false,
}: PlayingCardProps) => {
  const { width, height, fontSize } = sizeConfig[size];

  const cardStyles = css`
    width: ${width}px;
    height: ${height}px;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-size: ${fontSize};
    font-weight: bold;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    position: relative;
    cursor: default;
    user-select: none;

    ${isHidden
      ? `
      background: linear-gradient(135deg, #1a365d 0%, #2d3748 100%);
      border: 2px solid #4a5568;

      &::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 60%;
        height: 70%;
        background: repeating-linear-gradient(
          45deg,
          #2d3748,
          #2d3748 4px,
          #1a365d 4px,
          #1a365d 8px
        );
        border-radius: 4px;
        opacity: 0.5;
      }
    `
      : `
      background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
      border: 2px solid ${isWinner ? '#48bb78' : '#e2e8f0'};
      color: ${card === 'J' || card === 'Q' || card === 'K' ? '#c53030' : '#2d3748'};

      ${isWinner ? `
        box-shadow: 0 0 20px rgba(72, 187, 120, 0.5);
      ` : ''}
    `}
  `;

  const suitStyles = css`
    font-size: calc(${fontSize} * 0.5);
    color: #c53030;
    position: absolute;
    top: 4px;
    left: 6px;
  `;

  const suitBottomStyles = css`
    font-size: calc(${fontSize} * 0.5);
    color: #c53030;
    position: absolute;
    bottom: 4px;
    right: 6px;
    transform: rotate(180deg);
  `;

  return (
    <motion.div
      css={cardStyles}
      initial={{ rotateY: 180, opacity: 0 }}
      animate={{ rotateY: 0, opacity: 1 }}
      transition={{ duration: 0.4 }}
    >
      {!isHidden && card && (
        <>
          <span css={suitStyles}>♠</span>
          <span>{cardConfig[card].symbol}</span>
          <span css={suitBottomStyles}>♠</span>
        </>
      )}
    </motion.div>
  );
};
