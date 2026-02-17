import { useTranslation } from 'react-i18next';
import { Flex, Button } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { KuhnPokerActionEnum } from '~/entities/game';

type KuhnPokerActionsProps = {
  availableActions: KuhnPokerActionEnum[];
  onAction: (action: KuhnPokerActionEnum) => void;
  disabled?: boolean;
};

const actionButtonStyles = css`
  min-width: 100px;
  height: 48px;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 8px;
  text-transform: uppercase;
  letter-spacing: 1px;
  transition: all 0.2s ease;

  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  &:active:not(:disabled) {
    transform: translateY(0);
  }
`;

const checkButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #4299e1 0%, #3182ce 100%) !important;
  border-color: #2b6cb0 !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #63b3ed 0%, #4299e1 100%) !important;
  }
`;

const betButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%) !important;
  border-color: #2f855a !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #68d391 0%, #48bb78 100%) !important;
  }
`;

const callButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #ed8936 0%, #dd6b20 100%) !important;
  border-color: #c05621 !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #f6ad55 0%, #ed8936 100%) !important;
  }
`;

const foldButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #718096 0%, #4a5568 100%) !important;
  border-color: #2d3748 !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #a0aec0 0%, #718096 100%) !important;
  }
`;

const actionConfig: Record<
  KuhnPokerActionEnum,
  { styles: ReturnType<typeof css>; order: number }
> = {
  [KuhnPokerActionEnum.Check]: { styles: checkButtonStyles, order: 1 },
  [KuhnPokerActionEnum.Bet]: { styles: betButtonStyles, order: 2 },
  [KuhnPokerActionEnum.Call]: { styles: callButtonStyles, order: 3 },
  [KuhnPokerActionEnum.Fold]: { styles: foldButtonStyles, order: 4 },
};

export const KuhnPokerActions = ({
  availableActions,
  onAction,
  disabled = false,
}: KuhnPokerActionsProps) => {
  const { t } = useTranslation('games');

  // Sort actions by order
  const sortedActions = [...availableActions].sort(
    (a, b) => actionConfig[a].order - actionConfig[b].order
  );

  return (
    <Flex gap={16} wrap="wrap" justify="center">
      {sortedActions.map((action, index) => (
        <motion.div
          key={action}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.1, duration: 0.3 }}
        >
          <Button
            css={actionConfig[action].styles}
            onClick={() => onAction(action)}
            disabled={disabled}
          >
            {t(`game.kuhn_poker.move.${action.toLowerCase()}`)}
          </Button>
        </motion.div>
      ))}
    </Flex>
  );
};
