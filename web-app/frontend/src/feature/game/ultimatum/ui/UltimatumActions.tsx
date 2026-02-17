import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Flex, Button, Slider, Typography, InputNumber } from 'antd';
import { css } from '@emotion/react';
import { motion } from 'framer-motion';

type UltimatumActionsProps = {
  isProposer: boolean;
  totalSum: number;
  onPropose: (amountToKeep: number, amountToGive: number) => void;
  onRespond: (agree: boolean) => void;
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

const proposeButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #4a90d9 0%, #357abd 100%) !important;
  border-color: #2a5f9e !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #5da0e9 0%, #4a90d9 100%) !important;
  }

  &:disabled {
    background: linear-gradient(145deg, #718096 0%, #4a5568 100%) !important;
    border-color: #2d3748 !important;
  }
`;

const acceptButtonStyles = css`
  ${actionButtonStyles}
  background: linear-gradient(145deg, #48bb78 0%, #38a169 100%) !important;
  border-color: #2f855a !important;
  color: white !important;

  &:hover:not(:disabled) {
    background: linear-gradient(145deg, #68d391 0%, #48bb78 100%) !important;
  }
`;

const rejectButtonStyles = css`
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
  padding: 20px;
  width: 100%;
  max-width: 380px;
`;

const labelStyles = css`
  color: rgba(255, 255, 255, 0.8) !important;
  font-size: 0.9rem !important;
  margin-bottom: 8px !important;
`;

const amountDisplayStyles = css`
  background: rgba(0, 0, 0, 0.3);
  border-radius: 8px;
  padding: 12px 20px;
  text-align: center;
`;

const amountTextStyles = css`
  color: #ffd700 !important;
  font-size: 1.5rem !important;
  font-weight: 700 !important;
`;

const sliderContainerStyles = css`
  .ant-slider {
    .ant-slider-rail {
      background: rgba(255, 255, 255, 0.2);
    }
    .ant-slider-track {
      background: linear-gradient(90deg, #4a90d9 0%, #ffd700 100%);
    }
    .ant-slider-handle {
      border-color: #4a90d9;
      background: #ffd700;
      width: 20px;
      height: 20px;
      margin-top: -8px;

      &:hover, &:focus {
        border-color: #357abd;
      }
    }
  }
`;

export const UltimatumActions = ({
  isProposer,
  totalSum,
  onPropose,
  onRespond,
  disabled = false,
}: UltimatumActionsProps) => {
  const { t } = useTranslation('games');

  const [amountToKeep, setAmountToKeep] = useState(Math.floor(totalSum / 2));
  const amountToGive = totalSum - amountToKeep;

  const handleSliderChange = (value: number) => {
    setAmountToKeep(value);
  };

  const handleInputChange = (value: number | null) => {
    if (value !== null && value >= 0 && value <= totalSum) {
      setAmountToKeep(value);
    }
  };

  const handlePropose = () => {
    onPropose(amountToKeep, amountToGive);
  };

  if (isProposer) {
    return (
      <motion.div
        css={selectorContainerStyles}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <Flex vertical gap={16}>
          <Typography.Text css={labelStyles}>
            {t('game.ultimatum.choose_split')}
          </Typography.Text>

          {/* Amount display */}
          <Flex justify="space-between" gap={16}>
            <div css={amountDisplayStyles} style={{ flex: 1 }}>
              <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.6)', fontSize: '0.75rem', display: 'block' }}>
                {t('game.ultimatum.you_keep')}
              </Typography.Text>
              <Typography.Text css={amountTextStyles}>
                {amountToKeep}
              </Typography.Text>
            </div>
            <div css={amountDisplayStyles} style={{ flex: 1 }}>
              <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.6)', fontSize: '0.75rem', display: 'block' }}>
                {t('game.ultimatum.they_get')}
              </Typography.Text>
              <Typography.Text css={amountTextStyles}>
                {amountToGive}
              </Typography.Text>
            </div>
          </Flex>

          {/* Slider */}
          <div css={sliderContainerStyles}>
            <Slider
              min={0}
              max={totalSum}
              value={amountToKeep}
              onChange={handleSliderChange}
              disabled={disabled}
              tooltip={{ formatter: (value) => `${value} / ${totalSum - (value || 0)}` }}
            />
          </div>

          {/* Direct input */}
          <Flex justify="center" gap={8} align="center">
            <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
              {t('game.ultimatum.keep_amount')}:
            </Typography.Text>
            <InputNumber
              min={0}
              max={totalSum}
              value={amountToKeep}
              onChange={handleInputChange}
              disabled={disabled}
              style={{ width: 80 }}
            />
          </Flex>

          {/* Propose button */}
          <Button
            css={proposeButtonStyles}
            onClick={handlePropose}
            disabled={disabled}
            block
          >
            {t('game.ultimatum.move.propose')}
          </Button>
        </Flex>
      </motion.div>
    );
  }

  // Responder actions
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <Flex vertical gap={16} align="center">
        <Typography.Text css={labelStyles}>
          {t('game.ultimatum.respond_prompt')}
        </Typography.Text>

        <Flex gap={16}>
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              css={acceptButtonStyles}
              onClick={() => onRespond(true)}
              disabled={disabled}
            >
              {t('game.ultimatum.move.accept')}
            </Button>
          </motion.div>

          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              css={rejectButtonStyles}
              onClick={() => onRespond(false)}
              disabled={disabled}
            >
              {t('game.ultimatum.move.reject')}
            </Button>
          </motion.div>
        </Flex>

        <Typography.Text style={{ color: 'rgba(255, 255, 255, 0.5)', fontSize: '0.8rem', textAlign: 'center' }}>
          {t('game.ultimatum.reject_warning')}
        </Typography.Text>
      </Flex>
    </motion.div>
  );
};
