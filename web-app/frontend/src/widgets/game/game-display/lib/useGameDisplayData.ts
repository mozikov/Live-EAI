import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';

import {
  GameMessageType,
  GameMoveType,
  GameResultType,
  GameStateEnum,
  GameTotalResultType,
  MIN_ROUND_NUMBER,
  UserPositionEnum,
} from '~/entities/game';

type UseGameDisplayDataArgs = {
  currentMessage?: GameMessageType;
  roundResult: GameResultType | null;
  totalResult: GameTotalResultType | null;
  currentMove?: GameMoveType;
};

export const useGameDisplayData = (args: UseGameDisplayDataArgs) => {
  const { currentMessage, roundResult, totalResult, currentMove } = args;
  const { t } = useTranslation('games');

  const title =
    currentMessage?.type === GameStateEnum.GameOver
      ? t('game.over.title')
      : t('game.round.result.title', {
          round: roundResult?.round_number ?? MIN_ROUND_NUMBER,
        });

  const playerData = useMemo(() => {
    if (!roundResult || !currentMove || totalResult) return null;

    const {
      playerA_strategy,
      playerB_strategy,
      playerA_payoff,
      playerB_payoff,
    } = roundResult;

    const { user_position } = currentMove;

    const userPositionDataPlay = {
      player_a: {
        strategy: playerA_strategy,
        payoff: playerA_payoff,
      },
      player_b: {
        strategy: playerB_strategy,
        payoff: playerB_payoff,
      },
    };

    const currentPlayer =
      userPositionDataPlay[
        user_position === UserPositionEnum.playerA
          ? UserPositionEnum.playerA
          : UserPositionEnum.playerB
      ];
    const secondPlayer =
      userPositionDataPlay[
        user_position === UserPositionEnum.playerA
          ? UserPositionEnum.playerB
          : UserPositionEnum.playerA
      ];

    return [
      {
        id: UserPositionEnum.playerA,
        title: t('game.first.player.title'),
        strategy: currentPlayer.strategy,
        payoff: currentPlayer.payoff,
      },
      {
        id: UserPositionEnum.playerB,
        title: t('game.second.player.title'),
        strategy: secondPlayer.strategy,
        payoff: secondPlayer.payoff,
      },
    ];
  }, [roundResult, totalResult, t]);

  const totalPlayerData = useMemo(() => {
    if (!totalResult || !currentMove) return null;

    const { playerA_payoff, playerB_payoff } = totalResult;

    const { user_position } = currentMove;

    const payoffTotalPlayerA =
      user_position === UserPositionEnum.playerA
        ? playerA_payoff
        : playerB_payoff;

    const payoffTotalPlayerB =
      user_position === UserPositionEnum.playerB
        ? playerA_payoff
        : playerB_payoff;

    return [
      {
        id: UserPositionEnum.playerA,
        title: t('game.first.player.title'),
        payoff: payoffTotalPlayerA,
      },
      {
        id: UserPositionEnum.playerB,
        title: t('game.second.player.title'),
        payoff: payoffTotalPlayerB,
      },
    ];
  }, [totalResult, t]);

  return { title, playerData, totalPlayerData };
};
