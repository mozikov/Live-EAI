import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';

import ReactPlayer from 'react-player';

import { Flex, Typography } from 'antd';

import { GameEmotionType } from '~/entities/game';

import { DefaultButton, BasedModal } from '~/shared/ui';

import { EmotionModalStyles } from '../styles.ts';

type EmotionModalProps = {
  toggleEmotionModal: () => void;
  isOpenModal: boolean;
  currentEmotion: GameEmotionType[] | undefined;
};

export const EmotionModal = (props: EmotionModalProps) => {
  const { t } = useTranslation('games');

  const { isOpenModal, toggleEmotionModal, currentEmotion } = props;

  const videoEmotionUrl = useMemo(() => {
    const videoEmotion = currentEmotion?.find(item => item.type === 'video');

    return videoEmotion?.content;
  }, [currentEmotion]);

  const textEmotionContent = useMemo(() => {
    const videoEmotion = currentEmotion?.find(item => item.type === 'text');

    return videoEmotion?.content ?? '';
  }, [currentEmotion]);

  return (
    <BasedModal
      title={
        videoEmotionUrl ? t('emotion.video.title') : t('emotion.text.title')
      }
      cssStyle={EmotionModalStyles}
      content={
        videoEmotionUrl ? (
          <ReactPlayer url={videoEmotionUrl} controls />
        ) : (
          <Typography.Text
            style={{
              fontSize: 16,
            }}
          >
            <div
              dangerouslySetInnerHTML={{
                __html: textEmotionContent,
              }}
            ></div>
          </Typography.Text>
        )
      }
      isOpenModal={isOpenModal}
      onClickOkHandle={toggleEmotionModal}
      footerContent={
        <Flex
          justify="flex-end"
          style={{
            width: '100%',
          }}
        >
          <DefaultButton
            type={'primary'}
            onClick={toggleEmotionModal}
            style={{
              marginRight: 20,
            }}
          >
            {videoEmotionUrl
              ? t('emotion.video.button.watch')
              : t('emotion.text.button.read')}
          </DefaultButton>
          {/* TODO: Пока скрываем */}
          {/*<DefaultButton type={'primary'} onClick={toggleEmotionModal}>*/}
          {/*  {videoEmotionUrl*/}
          {/*    ? t('emotion.video.button.no.watch')*/}
          {/*    : t('emotion.text.button.no.read')}*/}
          {/*</DefaultButton>*/}
        </Flex>
      }
    />
  );
};
