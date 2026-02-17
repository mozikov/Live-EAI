import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Flex, Button, InputNumber, Typography } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

import { Dice } from './Dice';

type LiarsDiceActionsProps = {
  availableActions: string[];
  currentBid: { quantity: number; face_value: number } | null;
  totalDice: number;
  onBid: (quantity: number, faceValue: number) => void;
  onChallenge: () => void;
  disabled?: boolean;
};

const actionButtonStyles = css`
  min-width: 120px;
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

const bidButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%) !important;
  border-color: #2f855a !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #68d391 0%, #48bb78 100%) !important;
  }

  &:disabled {
    background: linear-gradient(145deg, #718096 0%, #4a5568 100%) !important;
    border-color: #2d3748 !important;
  }
`;

const challengeButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #f56565 0%, #c53030 100%) !important;
  border-color: #9b2c2c !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #fc8181 0%, #f56565 100%) !important;
  }
`;

const selectorContainerStyles = css`
  background: rgba(0, 0, 0, 0.2);
  border-radius: 12px;
  padding: 16px;
`;

const labelStyles = css`
  color: rgba(255, 255, 255, 0.8) !important;
  font-size: 0.85rem !important;
  margin-bottom: 8px !important;
`;

const quantityInputStyles = css`
  .ant-input-number {
    background: rgba(255, 255, 255, 0.1) !important;
    border-color: rgba(255, 255, 255, 0.3) !important;
    color: white !important;

    .ant-input-number-input {
      color: white !important;
      font-size: 1.2rem !important;
      text-align: center !important;
    }

    .ant-input-number-handler-wrap {
      background: rgba(255, 255, 255, 0.1) !important;
      border-color: rgba(255, 255, 255, 0.2) !important;

      .ant-input-number-handler {
        border-color: rgba(255, 255, 255, 0.2) !important;
        color: white !important;

        &:hover {
          color: #48bb78 !important;
        }
      }
    }
  }
`;

const faceValueButtonStyles = (selected: boolean) => css`
  width: 48px;
  height: 48px;
  padding: 4px;
  border-radius: 8px;
  border: 2px solid ${selected ? '#48bb78' : 'rgba(255, 255, 255, 0.2)'};
  background: ${selected ? 'rgba(72, 187, 120, 0.2)' : 'rgba(255, 255, 255, 0.05)'};
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;

  &:hover {
    border-color: #48bb78;
    background: rgba(72, 187, 120, 0.1);
  }
`;

export const LiarsDiceActions = ({
  availableActions,
  currentBid,
  totalDice,
  onBid,
  onChallenge,
  disabled = false,
}: LiarsDiceActionsProps) => {
  const { t } = useTranslation('games');

  const minQuantity = currentBid ? currentBid.quantity : 1;
  const minFaceValue = currentBid?.quantity === minQuantity ? (currentBid?.face_value || 0) + 1 : 1;

  const [quantity, setQuantity] = useState(minQuantity);
  const [faceValue, setFaceValue] = useState(
    minFaceValue > 6 ? 1 : Math.max(1, minFaceValue)
  );

  // Auto-adjust when current bid changes
  useEffect(() => {
    if (currentBid) {
      // Start with same quantity but higher face value, or higher quantity
      if (currentBid.face_value < 6) {
        setQuantity(currentBid.quantity);
        setFaceValue(currentBid.face_value + 1);
      } else {
        setQuantity(currentBid.quantity + 1);
        setFaceValue(1);
      }
    } else {
      setQuantity(1);
      setFaceValue(1);
    }
  }, [currentBid]);

  const isValidBid = () => {
    if (!currentBid) return quantity >= 1 && faceValue >= 1 && faceValue <= 6;

    if (quantity > currentBid.quantity) return true;
    if (quantity === currentBid.quantity && faceValue > currentBid.face_value) return true;
    return false;
  };

  const canBid = availableActions.includes('bid');
  const canChallenge = availableActions.includes('challenge');

  return (
    <Flex vertical gap={16} align="center">
      {/* Bid controls */}
      {canBid && (
        <motion.div
          css={selectorContainerStyles}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Flex vertical gap={12}>
            {/* Quantity selector */}
            <Flex vertical align="center" gap={4}>
              <Typography.Text css={labelStyles}>
                {t('game.liars_dice.quantity')}
              </Typography.Text>
              <div css={quantityInputStyles}>
                <InputNumber
                  min={1}
                  max={totalDice}
                  value={quantity}
                  onChange={(val) => setQuantity(val || 1)}
                  disabled={disabled}
                  size="large"
                  style={{ width: 80 }}
                />
              </div>
            </Flex>

            {/* Face value selector */}
            <Flex vertical align="center" gap={4}>
              <Typography.Text css={labelStyles}>
                {t('game.liars_dice.face_value')}
              </Typography.Text>
              <Flex gap={8}>
                {[1, 2, 3, 4, 5, 6].map((value) => (
                  <motion.button
                    key={value}
                    css={faceValueButtonStyles(faceValue === value)}
                    onClick={() => setFaceValue(value)}
                    disabled={disabled}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Dice value={value} size="small" />
                  </motion.button>
                ))}
              </Flex>
            </Flex>

            {/* Bid button */}
            <Button
              css={bidButtonStyles}
              onClick={() => onBid(quantity, faceValue)}
              disabled={disabled || !isValidBid()}
            >
              {t('game.liars_dice.move.bid')} {quantity}x{faceValue}
            </Button>
          </Flex>
        </motion.div>
      )}

      {/* Challenge button */}
      {canChallenge && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <Button
            css={challengeButtonStyles}
            onClick={onChallenge}
            disabled={disabled}
          >
            {t('game.liars_dice.move.challenge')}
          </Button>
        </motion.div>
      )}
    </Flex>
  );
};
