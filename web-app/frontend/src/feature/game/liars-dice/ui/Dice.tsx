import { css } from '@emotion/react';
import { motion } from 'framer-motion';

type DiceProps = {
  value: number;
  size?: 'small' | 'medium' | 'large';
  isHidden?: boolean;
  isWild?: boolean;
  isWinner?: boolean;
};

const getDiceSize = (size: 'small' | 'medium' | 'large') => {
  switch (size) {
    case 'small':
      return 32;
    case 'medium':
      return 48;
    case 'large':
      return 64;
  }
};

const getDotSize = (size: 'small' | 'medium' | 'large') => {
  switch (size) {
    case 'small':
      return 5;
    case 'medium':
      return 7;
    case 'large':
      return 10;
  }
};

const diceStyles = (size: number, isWinner: boolean, isWild: boolean) => css`
  width: ${size}px;
  height: ${size}px;
  background: ${isWild
    ? 'linear-gradient(145deg, #ffd700 0%, #ffb300 100%)'
    : 'linear-gradient(145deg, #ffffff 0%, #e0e0e0 100%)'};
  border-radius: ${size * 0.15}px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(3, 1fr);
  padding: ${size * 0.1}px;
  box-shadow: ${isWinner
    ? '0 0 12px #22c55e, 0 2px 8px rgba(0, 0, 0, 0.3)'
    : '0 2px 8px rgba(0, 0, 0, 0.3)'};
  border: ${isWinner ? '2px solid #22c55e' : '2px solid rgba(0, 0, 0, 0.1)'};
`;

const hiddenDiceStyles = (size: number) => css`
  width: ${size}px;
  height: ${size}px;
  background: linear-gradient(145deg, #4a5568 0%, #2d3748 100%);
  border-radius: ${size * 0.15}px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  border: 2px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  color: rgba(255, 255, 255, 0.3);
  font-size: ${size * 0.4}px;
  font-weight: bold;
`;

const dotStyles = (dotSize: number, isWild: boolean) => css`
  width: ${dotSize}px;
  height: ${dotSize}px;
  background: ${isWild ? '#8b4513' : '#1a1a1a'};
  border-radius: 50%;
  margin: auto;
`;

// Define dot positions for each face value (using grid positions)
const dotPositions: Record<number, number[]> = {
  1: [5], // Center
  2: [1, 9], // Top-left, bottom-right
  3: [1, 5, 9], // Top-left, center, bottom-right
  4: [1, 3, 7, 9], // Four corners
  5: [1, 3, 5, 7, 9], // Four corners + center
  6: [1, 3, 4, 6, 7, 9], // Two columns of three
};

export const Dice = ({
  value,
  size = 'medium',
  isHidden = false,
  isWild = false,
  isWinner = false,
}: DiceProps) => {
  const diceSize = getDiceSize(size);
  const dotSize = getDotSize(size);

  if (isHidden) {
    return (
      <motion.div
        css={hiddenDiceStyles(diceSize)}
        initial={{ rotateY: 0 }}
        animate={{ rotateY: 0 }}
        whileHover={{ scale: 1.05 }}
      >
        ?
      </motion.div>
    );
  }

  const positions = dotPositions[value] || [];

  return (
    <motion.div
      css={diceStyles(diceSize, isWinner, isWild || value === 6)}
      initial={{ scale: 0, rotate: -180 }}
      animate={{ scale: 1, rotate: 0 }}
      transition={{ type: 'spring', stiffness: 200, damping: 15 }}
      whileHover={{ scale: 1.05 }}
    >
      {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((pos) => (
        <div key={pos}>
          {positions.includes(pos) && (
            <motion.div
              css={dotStyles(dotSize, isWild || value === 6)}
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2 + pos * 0.02 }}
            />
          )}
        </div>
      ))}
    </motion.div>
  );
};
