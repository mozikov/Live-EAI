import { useTranslation } from 'react-i18next';
import { Card, Flex, Typography } from 'antd';

import { RoutePath } from '~/app/routers/routeConfig.tsx';
import {
  GameMessageType,
  GameMoveType,
  GameResultType,
  GameStateEnum,
  GameTotalResultType,
} from '~/entities/game';

import { DefaultButton } from '~/shared/ui';
import { usePreserveQueryParamsNavigate } from '~/shared/lib';

import { PlayerInfo } from './PlayerInfo.tsx';
import { TotalScore } from './TotalScore.tsx';

import { useGameDisplayData } from '../lib/useGameDisplayData.ts';

import {
  gameDisplayCardWrapperStyles,
  gameDisplayStyles,
  gameDisplayWrapperStyles,
  playerInfoStyles,
} from '../styles.ts';

type GameDisplayProps = {
  currentMove?: GameMoveType;
  currentMessage?: GameMessageType;
  roundResult: GameResultType | null;
  totalResult: GameTotalResultType | null;
};

export const GameDisplay = (props: GameDisplayProps) => {
  const { currentMessage } = props;

  const { title, playerData, totalPlayerData } = useGameDisplayData(props);

  const { t } = useTranslation('games');

  const navigate = usePreserveQueryParamsNavigate();

  const onClickBackToMenuHandle = () => {
    navigate(RoutePath.GAMES, { replace: true });
  };

  if (!playerData && !totalPlayerData) {
    return null;
  }

  return (
    <Flex vertical align={'center'} css={gameDisplayWrapperStyles}>
      <Card css={gameDisplayCardWrapperStyles}>
        <Card css={gameDisplayStyles}>
          <Typography.Title style={{ fontSize: 23, margin: 0 }}>
            {title}
          </Typography.Title>
        </Card>

        {(() => {
          switch (true) {
            case !!playerData:
              return (
                <Flex style={playerInfoStyles.container}>
                  {playerData.map(({ title, strategy, payoff, id }) => (
                    <PlayerInfo
                      key={id}
                      title={title}
                      strategy={t('game.strategy.result', {
                        strategy: t(`game.strategy.${strategy}`),
                      })}
                      payoff={t('game.payoff.result', { payoff })}
                    />
                  ))}
                </Flex>
              );

            case !!totalPlayerData:
              return (
                <Flex style={playerInfoStyles.container}>
                  {totalPlayerData.map(({ id, payoff, title }) => (
                    <PlayerInfo
                      key={id}
                      title={title}
                      payoff={
                        <TotalScore
                          totalScore={t('game.total.score.text', { payoff })}
                        />
                      }
                    />
                  ))}
                </Flex>
              );
            default:
              return null;
          }
        })()}
      </Card>

      {currentMessage?.type === GameStateEnum.GameOver && (
        <DefaultButton onClick={onClickBackToMenuHandle}>
          {t('game.back.to.menu.title')}
        </DefaultButton>
      )}
    </Flex>
  );
};
