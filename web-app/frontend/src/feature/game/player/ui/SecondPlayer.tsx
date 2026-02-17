import { useEffect } from 'react';

import { useTranslation } from 'react-i18next';

import { Flex, Typography } from 'antd';
import { motion } from 'framer-motion';
import { css } from '@emotion/react';

import {
  // GAME_THEME_VIEW,
  GameMoveType,
  GameOpponentTypeEnum,
  GameResultType,
  GameType,
} from '~/entities/game';

import { Title } from '~/shared/ui';
import { COLORS_VALUES } from '~/shared/config';
import defaultEmotionUrl from '~/shared/assets/robot-emotions/neutral.mp4';

import { secondPlayerCardStyles } from '../styles.ts';

import { AnimatedAvatar } from './AnimatedAvatar.tsx';
import { useValues } from '~/shared/lib';

type SecondPlayerValuesType = {
  videoUrl: string;
  isLoopVideo: boolean;
};

type SecondPlayerProps = {
  currentGame: GameType | null;
  currentMove: GameMoveType | undefined;
  roundResult: GameResultType | null;
};

export const SecondPlayer = (props: SecondPlayerProps) => {
  const { currentGame, currentMove, roundResult } = props;

  const { t } = useTranslation('games');

  const {
    values: { videoUrl, isLoopVideo },
    updateValues,
  } = useValues<SecondPlayerValuesType>({
    videoUrl: defaultEmotionUrl,
    isLoopVideo: true,
  });

  const isPlayWithAINotNone = currentMove?.is_play_with_ai !== undefined;

  const handleVideoEnded = () => {
    updateValues({
      videoUrl: defaultEmotionUrl,
      isLoopVideo: true,
    });
  };

  useEffect(() => {
    if (roundResult?.avatar_url) {
      updateValues({
        videoUrl: roundResult?.avatar_url,
        isLoopVideo: false,
      });
    }
  }, [roundResult]);

  return (
    <Flex vertical css={secondPlayerCardStyles} align={'flex-end'}>
      <Title
        cssStyles={css`
          color: ${COLORS_VALUES.LIGHT_GRAY} !important;
        `}
      >
        {currentGame?.name
          ? t(`game.${currentGame?.name}.second.player`)
          : t('game.second.player.title')}
      </Title>
      <AnimatedAvatar
        isLoop={isLoopVideo}
        videoUrl={videoUrl}
        onVideoEnded={handleVideoEnded}
        // posterUrl={
        //   currentGame?.name
        //     ? GAME_THEME_VIEW[currentGame.name].secondPlayerImage
        //     : GAME_THEME_VIEW.default.secondPlayerImage
        // }
      />
      {/*<img*/}
      {/*  src={*/}
      {/*    currentGame?.name*/}
      {/*      ? GAME_THEME_VIEW[currentGame.name].secondPlayerImage*/}
      {/*      : GAME_THEME_VIEW.default.secondPlayerImage*/}
      {/*  }*/}
      {/*  alt={'second-player'}*/}
      {/*  css={imageStyles}*/}
      {/*/>*/}
      <Flex
        vertical
        justify="end"
        style={{
          flexGrow: 1,
        }}
      >
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{
            opacity: isPlayWithAINotNone ? 1 : 0,
            y: isPlayWithAINotNone ? 0 : 10,
          }}
          transition={{ duration: 0.4 }}
        >
          {isPlayWithAINotNone && (
            <Typography.Text
              code
              style={{
                fontSize: '2rem',
              }}
            >
              {(() => {
                switch (true) {
                  case (currentMove?.opponent_type ===
                    GameOpponentTypeEnum.Any ||
                    currentMove?.opponent_type ===
                      GameOpponentTypeEnum.Human) &&
                    currentMove.need_imitate_human:
                    return t('game.player.human');
                  case currentMove?.is_play_with_ai:
                    return t('game.player.ai');
                  default:
                    return t('game.player.human');
                }
              })()}
            </Typography.Text>
          )}
        </motion.div>
      </Flex>
    </Flex>
  );
};
