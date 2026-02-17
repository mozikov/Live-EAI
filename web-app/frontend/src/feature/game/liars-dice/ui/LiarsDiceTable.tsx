import { useTranslation } from 'react-i18next';
import { Flex, Typography } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { Dice } from './Dice';

type LiarsDiceTableProps = {
  playerDice: number[];
  opponentDiceCount: number;
  currentBid: { quantity: number; face_value: number } | null;
  bidder: string | null;
  isPlayerA: boolean;
  showAllDice?: boolean;
  opponentDice?: number[];
  challengeResult?: {
    winner: string;
    loser: string;
    actual_count: number;
  };
};

const tableStyles = css`
  background: linear-gradient(145deg, #2d1f1f 0%, #4a2c2c 50%, #2d1f1f 100%);
  border-radius: 20px;
  padding: 24px;
  border: 4px solid #8b4513;
  box-shadow:
    inset 0 0 50px rgba(0, 0, 0, 0.4),
    0 6px 24px rgba(0, 0, 0, 0.5);
  width: 100%;
  min-width: 320px;
  position: relative;
`;

const sectionStyles = css`
  background: rgba(0, 0, 0, 0.2);
  border-radius: 12px;
  padding: 16px;
  width: 100%;
`;

const labelStyles = css`
  color: rgba(255, 255, 255, 0.8) !important;
  font-size: 0.85rem !important;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 8px !important;
`;

const bidContainerStyles = css`
  background: linear-gradient(145deg, #1a1a1a 0%, #2d2d2d 100%);
  border-radius: 12px;
  padding: 12px 20px;
  border: 2px solid #ffd700;
  box-shadow: 0 0 10px rgba(255, 215, 0, 0.3);
`;

const bidTextStyles = css`
  color: #ffd700 !important;
  font-size: 1.3rem !important;
  font-weight: 700 !important;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  margin: 0 !important;
`;

const noBidStyles = css`
  color: rgba(255, 255, 255, 0.5) !important;
  font-size: 1rem !important;
  font-style: italic;
`;

const winnerBadgeStyles = css`
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const loserBadgeStyles = css`
  background: linear-gradient(145deg, #f56565 0%, #c53030 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

export const LiarsDiceTable = ({
  playerDice,
  opponentDiceCount,
  currentBid,
  bidder,
  isPlayerA,
  showAllDice = false,
  opponentDice = [],
  challengeResult,
}: LiarsDiceTableProps) => {
  const { t } = useTranslation('games');

  const playerName = isPlayerA ? 'player_a' : 'player_b';
  const isPlayerWinner = challengeResult?.winner === playerName;
  const isPlayerLoser = challengeResult?.loser === playerName;
  const isOpponentWinner = challengeResult?.winner !== playerName && challengeResult?.winner;
  const isOpponentLoser = challengeResult?.loser !== playerName && challengeResult?.loser;

  return (
    <Flex vertical align="center" gap={16} css={tableStyles}>
      {/* Opponent section */}
      <div css={sectionStyles}>
        <Flex vertical align="center" gap={8}>
          <Flex align="center" gap={8}>
            <Typography.Text css={labelStyles}>
              {t('game.liars_dice.opponent_dice', { count: opponentDiceCount })}
            </Typography.Text>
            {isOpponentWinner && (
              <motion.span
                css={winnerBadgeStyles}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              >
                Winner
              </motion.span>
            )}
            {isOpponentLoser && (
              <motion.span
                css={loserBadgeStyles}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              >
                -1
              </motion.span>
            )}
          </Flex>
          <Flex gap={8} justify="center">
            {showAllDice && opponentDice.length > 0 ? (
              opponentDice.map((value, index) => (
                <motion.div
                  key={index}
                  initial={{ rotateY: 180 }}
                  animate={{ rotateY: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <Dice value={value} size="medium" />
                </motion.div>
              ))
            ) : (
              Array.from({ length: opponentDiceCount }).map((_, index) => (
                <Dice key={index} value={1} size="medium" isHidden />
              ))
            )}
          </Flex>
        </Flex>
      </div>

      {/* Current bid display */}
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.3 }}
      >
        {currentBid ? (
          <div css={bidContainerStyles}>
            <Flex align="center" gap={12}>
              <Typography.Text css={bidTextStyles}>
                {currentBid.quantity}x
              </Typography.Text>
              <Dice value={currentBid.face_value} size="small" />
              {bidder && (
                <Typography.Text
                  style={{
                    color: 'rgba(255, 255, 255, 0.6)',
                    fontSize: '0.75rem',
                    marginLeft: 8,
                  }}
                >
                  ({bidder === (isPlayerA ? 'player_a' : 'player_b')
                    ? t('game.liars_dice.you')
                    : t('game.liars_dice.opponent')})
                </Typography.Text>
              )}
            </Flex>
          </div>
        ) : (
          <Typography.Text css={noBidStyles}>
            {t('game.liars_dice.no_bid')}
          </Typography.Text>
        )}
      </motion.div>

      {/* Challenge result */}
      {challengeResult && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          css={css`
            background: rgba(0, 0, 0, 0.4);
            border-radius: 8px;
            padding: 8px 16px;
          `}
        >
          <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.8)' }}>
            {t('game.liars_dice.actual_count', { count: challengeResult.actual_count })}
          </Typography.Text>
        </motion.div>
      )}

      {/* Player section */}
      <div css={sectionStyles}>
        <Flex vertical align="center" gap={8}>
          <Flex align="center" gap={8}>
            <Typography.Text css={labelStyles}>
              {t('game.liars_dice.your_dice')}
            </Typography.Text>
            {isPlayerWinner && (
              <motion.span
                css={winnerBadgeStyles}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              >
                Winner
              </motion.span>
            )}
            {isPlayerLoser && (
              <motion.span
                css={loserBadgeStyles}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              >
                -1
              </motion.span>
            )}
          </Flex>
          <Flex gap={8} justify="center">
            {playerDice.map((value, index) => (
              <motion.div
                key={index}
                initial={{ scale: 0, rotate: -180 }}
                animate={{ scale: 1, rotate: 0 }}
                transition={{ delay: index * 0.1, type: 'spring' }}
              >
                <Dice value={value} size="medium" />
              </motion.div>
            ))}
          </Flex>
        </Flex>
      </div>
    </Flex>
  );
};
