import { Modal, Flex } from 'antd';
import { useTranslation } from 'react-i18next';
import { useState } from 'react';

import { EmotionEnum, StrategyEnum } from '~/entities/game';
import { DefaultButton } from '~/shared/ui';

import { SAMScale } from './SAMScale';
import { mapSamToEmotion, SamResponse } from './mapSamToEmotion';
import { SAM_IMAGES } from '~/shared/assets/sam/samImages';

export type SAMModalProps = {
  open: boolean;
  strategy: StrategyEnum | null;
  onClose: () => void;
  onSubmit: (emotion: EmotionEnum) => void;
};

export const SAMModal = ({ open, strategy, onClose, onSubmit }: SAMModalProps) => {
  const { t } = useTranslation('games');

  const [samResponse, setSamResponse] = useState<SamResponse>({
    pleasure: 5,
    arousal: 5,
    dominance: 5,
  });

  const handleConfirm = () => {
    if (!strategy) return;
    const emotion = mapSamToEmotion(samResponse);
    onSubmit(emotion);
    onClose();
  };

  return (
    <Modal
      open={open}
      onCancel={onClose}
      title={t('game.select.emotion.via.sam')}
      footer={null}
      centered
      width={600}
    >
      <Flex vertical gap={20}>
        <SAMScale
          title={t('game.sam.happiness')}
          currentValue={samResponse.pleasure}
          options={[
            { image: SAM_IMAGES.pleasure[0], value: 0 },
            { image: SAM_IMAGES.pleasure[2], value: 2 },
            { image: SAM_IMAGES.pleasure[5], value: 5 },
            { image: SAM_IMAGES.pleasure[8], value: 8 },
            { image: SAM_IMAGES.pleasure[10], value: 10 },
          ]}
          onChange={(v) => setSamResponse(prev => ({ ...prev, pleasure: v }))}
        />

        <SAMScale
          title={t('game.sam.excitement')}
          currentValue={samResponse.arousal}
          options={[
            { image: SAM_IMAGES.arousal[0], value: 0 },
            { image: SAM_IMAGES.arousal[2], value: 2 },
            { image: SAM_IMAGES.arousal[5], value: 5 },
            { image: SAM_IMAGES.arousal[8], value: 8 },
            { image: SAM_IMAGES.arousal[10], value: 10 },
          ]}
          onChange={(v) => setSamResponse(prev => ({ ...prev, arousal: v }))}
        />

        <SAMScale
          title={t('game.sam.confidence')}
          currentValue={samResponse.dominance}
          options={[
            { image: SAM_IMAGES.dominance[0], value: 0 },
            { image: SAM_IMAGES.dominance[2], value: 2 },
            { image: SAM_IMAGES.dominance[5], value: 5 },
            { image: SAM_IMAGES.dominance[8], value: 8 },
            { image: SAM_IMAGES.dominance[10], value: 10 },
          ]}
          onChange={(v) => setSamResponse(prev => ({ ...prev, dominance: v }))}
        />

        <DefaultButton
          type="primary"
          onClick={handleConfirm}
          style={{ marginTop: 20, alignSelf: 'flex-end' }}
        >
          {t('game.common.submit')}
        </DefaultButton>
      </Flex>
    </Modal>
  );
};