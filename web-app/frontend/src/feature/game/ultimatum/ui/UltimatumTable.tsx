import { useTranslation } from 'react-i18next';
import { Flex, Typography } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { UltimatumPhaseEnum, UltimatumResponseEnum } from '~/entities/game';

type UltimatumTableProps = {
  totalSum: number;
  proposerKeeps: number | null;
  responderGets: number | null;
  isProposer: boolean;
  phase: UltimatumPhaseEnum;
  response?: UltimatumResponseEnum;
  proposerPayoff?: number;
  responderPayoff?: number;
};

const tableStyles = css`
  background: linear-gradient(145deg, #1e3a5f 0%, #2d5a87 50%, #1e3a5f 100%);
  border-radius: 20px;
  padding: 24px;
  border: 4px solid #4a90d9;
  box-shadow:
    inset 0 0 50px rgba(0, 0, 0, 0.3),
    0 6px 24px rgba(0, 0, 0, 0.4);
  width: 100%;
  max-width: 420px;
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

const amountStyles = css`
  color: #ffd700 !important;
  font-size: 2rem !important;
  font-weight: 700 !important;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  margin: 0 !important;
`;

const totalSumStyles = css`
  color: #fff !important;
  font-size: 1.2rem !important;
  font-weight: 600 !important;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
`;

const coinIcon = css`
  font-size: 1.5rem;
  margin-right: 8px;
`;

const acceptedStyles = css`
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%);
  color: white;
  padding: 8px 20px;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const rejectedStyles = css`
  background: linear-gradient(145deg, #f56565 0%, #c53030 100%);
  color: white;
  padding: 8px 20px;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const dividerStyles = css`
  width: 60px;
  height: 3px;
  background: rgba(255, 215, 0, 0.5);
  border-radius: 2px;
`;

export const UltimatumTable = ({
  totalSum,
  proposerKeeps,
  responderGets,
  isProposer,
  phase,
  response,
  proposerPayoff,
  responderPayoff,
}: UltimatumTableProps) => {
  const { t } = useTranslation('games');

  const showProposal = proposerKeeps !== null && responderGets !== null;
  const showResult = phase === UltimatumPhaseEnum.Finished && response;

  return (
    <Flex vertical align="center" gap={16} css={tableStyles}>
      {/* Total sum display */}
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.3 }}
      >
        <Flex align="center" justify="center">
          <span css={coinIcon}>💰</span>
          <Typography.Text css={totalSumStyles}>
            {t('game.ultimatum.total_sum', { amount: totalSum })}
          </Typography.Text>
        </Flex>
      </motion.div>

      {/* Proposal display */}
      {showProposal && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          style={{ width: '100%' }}
        >
          <Flex vertical gap={16}>
            {/* Proposer section */}
            <div css={sectionStyles}>
              <Flex vertical align="center" gap={8}>
                <Typography.Text css={labelStyles}>
                  {isProposer
                    ? t('game.ultimatum.you_keep')
                    : t('game.ultimatum.proposer_keeps')}
                </Typography.Text>
                <Typography.Text css={amountStyles}>
                  {proposerKeeps}
                </Typography.Text>
              </Flex>
            </div>

            <Flex justify="center">
              <div css={dividerStyles} />
            </Flex>

            {/* Responder section */}
            <div css={sectionStyles}>
              <Flex vertical align="center" gap={8}>
                <Typography.Text css={labelStyles}>
                  {!isProposer
                    ? t('game.ultimatum.you_get')
                    : t('game.ultimatum.responder_gets')}
                </Typography.Text>
                <Typography.Text css={amountStyles}>
                  {responderGets}
                </Typography.Text>
              </Flex>
            </div>
          </Flex>
        </motion.div>
      )}

      {/* Waiting for proposal */}
      {!showProposal && phase === UltimatumPhaseEnum.Proposal && !isProposer && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          css={css`
            padding: 20px;
            text-align: center;
          `}
        >
          <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.7)', fontStyle: 'italic' }}>
            {t('game.ultimatum.waiting_proposal')}
          </Typography.Text>
        </motion.div>
      )}

      {/* Result display */}
      {showResult && (
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.3, type: 'spring' }}
        >
          <span css={response === UltimatumResponseEnum.Accept ? acceptedStyles : rejectedStyles}>
            {response === UltimatumResponseEnum.Accept
              ? t('game.ultimatum.accepted')
              : t('game.ultimatum.rejected')}
          </span>
        </motion.div>
      )}

      {/* Payoffs */}
      {showResult && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          css={css`
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
            padding: 12px 20px;
            width: 100%;
          `}
        >
          <Flex justify="space-around">
            <Flex vertical align="center">
              <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.6)', fontSize: '0.75rem' }}>
                {t('game.ultimatum.proposer_payoff')}
              </Typography.Text>
              <Typography.Text style={{ color: '#ffd700', fontSize: '1.2rem', fontWeight: 600 }}>
                {proposerPayoff ?? 0}
              </Typography.Text>
            </Flex>
            <Flex vertical align="center">
              <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.6)', fontSize: '0.75rem' }}>
                {t('game.ultimatum.responder_payoff')}
              </Typography.Text>
              <Typography.Text style={{ color: '#ffd700', fontSize: '1.2rem', fontWeight: 600 }}>
                {responderPayoff ?? 0}
              </Typography.Text>
            </Flex>
          </Flex>
        </motion.div>
      )}
    </Flex>
  );
};
