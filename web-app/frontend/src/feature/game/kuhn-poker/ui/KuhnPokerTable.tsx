import { useTranslation } from 'react-i18next';
import { Flex, Typography } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { KuhnPokerCardType } from '~/entities/game';

import { PlayingCard } from './PlayingCard';

type KuhnPokerTableProps = {
  playerCard: KuhnPokerCardType | null;
  opponentCard?: KuhnPokerCardType | null;
  pot: number;
  playerBet: number;
  opponentBet: number;
  showOpponentCard?: boolean;
  winner?: 'player' | 'opponent' | null;
};

const tableStyles = css`
  background: linear-gradient(145deg, #1e5631 0%, #2d7a47 50%, #1e5631 100%);
  border-radius: 80px;
  padding: 20px 32px;
  border: 6px solid #5d4037;
  box-shadow:
    inset 0 0 50px rgba(0, 0, 0, 0.3),
    0 6px 24px rgba(0, 0, 0, 0.4);
  width: 100%;
  max-width: 380px;
  position: relative;

  &::before {
    content: '';
    position: absolute;
    top: 8px;
    left: 8px;
    right: 8px;
    bottom: 8px;
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 72px;
    pointer-events: none;
  }
`;

const potContainerStyles = css`
  background: rgba(0, 0, 0, 0.3);
  border-radius: 10px;
  padding: 6px 16px;
  margin-bottom: 12px;
`;

const potTextStyles = css`
  color: #ffd700 !important;
  font-size: 1.2rem !important;
  font-weight: 700 !important;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  margin: 0 !important;
`;

const chipStyles = css`
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: linear-gradient(145deg, #ffd700 0%, #ffb300 100%);
  border: 2px dashed #ff8f00;
  margin-right: 8px;
`;

const playerAreaStyles = css`
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
`;

const betLabelStyles = css`
  color: rgba(255, 255, 255, 0.9) !important;
  font-size: 0.8rem !important;
  background: rgba(0, 0, 0, 0.3);
  padding: 3px 10px;
  border-radius: 6px;
`;

const winnerBadgeStyles = css`
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%);
  color: white;
  padding: 3px 10px;
  border-radius: 10px;
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

export const KuhnPokerTable = ({
  playerCard,
  opponentCard,
  pot,
  playerBet,
  opponentBet,
  showOpponentCard = false,
  winner,
}: KuhnPokerTableProps) => {
  const { t } = useTranslation('games');

  return (
    <Flex vertical align="center" css={tableStyles}>
      {/* Pot display */}
      <motion.div
        css={potContainerStyles}
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.3 }}
      >
        <Flex align="center" justify="center">
          <div css={chipStyles} />
          <Typography.Text css={potTextStyles}>
            {t('game.kuhn_poker.pot', { pot })}
          </Typography.Text>
        </Flex>
      </motion.div>

      {/* Cards area */}
      <Flex justify="space-between" gap={40} style={{ width: '100%' }}>
        {/* Opponent side */}
        <div css={playerAreaStyles}>
          <Typography.Text css={betLabelStyles}>
            {t('game.kuhn_poker.opponent_bet', { bet: opponentBet })}
          </Typography.Text>
          <PlayingCard
            card={opponentCard || null}
            isHidden={!showOpponentCard}
            size="medium"
            isWinner={winner === 'opponent'}
          />
          {winner === 'opponent' && (
            <motion.span
              css={winnerBadgeStyles}
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.3, type: 'spring' }}
            >
              Winner
            </motion.span>
          )}
        </div>

        {/* Player side */}
        <div css={playerAreaStyles}>
          <Typography.Text css={betLabelStyles}>
            {t('game.kuhn_poker.your_bet', { bet: playerBet })}
          </Typography.Text>
          <PlayingCard
            card={playerCard}
            size="medium"
            isWinner={winner === 'player'}
          />
          {winner === 'player' && (
            <motion.span
              css={winnerBadgeStyles}
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.3, type: 'spring' }}
            >
              Winner
            </motion.span>
          )}
        </div>
      </Flex>
    </Flex>
  );
};
