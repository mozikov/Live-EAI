import { useEffect } from 'react';
import { useSelector } from 'react-redux';

import { RoutePath } from '~/app/routers/routeConfig.tsx';

import { getGameInfo } from '~/entities/game';
import { usePreserveQueryParamsNavigate } from '~/shared/lib';

import { GamePlay } from './GamePlay.tsx';

export const GamePage = () => {
  const { sessionToken } = useSelector(getGameInfo);

  const navigate = usePreserveQueryParamsNavigate();

  useEffect(() => {
    if (!sessionToken) {
      navigate(RoutePath.GAMES, { replace: true });
    }
  }, [sessionToken]);

  return <>{sessionToken && <GamePlay sessionToken={sessionToken} />}</>;
};
