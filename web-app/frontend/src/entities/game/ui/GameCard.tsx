import { useEffect } from 'react';

import { useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';

import { Card, Flex } from 'antd';

import { GAME_THEME_VIEW } from '~/entities/game';

import { Title, DefaultButton } from '~/shared/ui';
import { usePreserveQueryParamsNavigate } from '~/shared/lib';

import { useFindGameMutation } from '../api/gamesApi.ts';
import { type GameInfoType, type GameType } from '../model/types.ts';
import { gameActions } from '../model/slice.ts';

import { cardStyles } from './styles.ts';

type GameCardProps = {
  currentGame: GameType;
  gameInfo: GameInfoType;
};

export const GameCard = (props: GameCardProps) => {
  const { currentGame, gameInfo } = props;

  const { sessionToken } = gameInfo;

  const { t } = useTranslation('games');

  const navigate = usePreserveQueryParamsNavigate();
  const dispatch = useDispatch();

  const [getSession, { isLoading, isSuccess }] = useFindGameMutation();

  const onClickFindGameHandle = async () => {
    const { data } = await getSession(currentGame.name);

    if (data) {
      dispatch(
        gameActions.setGameInfo({
          sessionToken: data,
        }),
      );
    }
  };

  useEffect(() => {
    if (isSuccess && sessionToken) {
      dispatch(
        gameActions.setGameInfo({
          current: currentGame,
        }),
      );
      navigate(`/games/${currentGame.name}/${sessionToken}`);
    }
  }, [isSuccess, sessionToken]);

  return (
    <Card css={cardStyles}>
      <Flex vertical align={'center'} gap={40}>
        <Title>{currentGame.title}</Title>
        <img
          src={GAME_THEME_VIEW[currentGame.name].coverImage}
          alt={currentGame.name}
        />
        <DefaultButton loading={isLoading} onClick={onClickFindGameHandle}>
          {t('button.play.title')}
        </DefaultButton>
      </Flex>
    </Card>
  );
};
