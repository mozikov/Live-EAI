import { useEffect } from 'react';
import useWebSocket, { ReadyState } from 'react-use-websocket';
import { useSelector } from 'react-redux';

import {
  GameMessageType,
  GameResultType,
  GameStateEnum,
  GameMoveType,
  GameEmotionType,
  GameTotalResultType,
  isGameRoundResult,
  isGameTotalResult,
  isGameMove,
  isGameEmotion,
} from '~/entities/game';
import { getCurrentUserInfo } from '~/entities/user';

import { useValues } from '~/shared/lib';
import { BASE_PLAY_GAME_WEBSOCKET_URL } from '~/shared/config';

import { useGameTimer } from './useGameTimer.ts';

type GameStatusValuesType = {
  roundResult: GameResultType | null;
  totalResult: GameTotalResultType | null;
  isErrorModalOpen: boolean;
  errorMessage?: string | null;
  currentMove?: GameMoveType;
  currentMessage?: GameMessageType;
  currentEmotion?: GameEmotionType[];
};

type UseGameWebsocketArgs = {
  sessionToken: string;
  isPauseTimer: boolean;
};

export const useGameWebsocket = (args: UseGameWebsocketArgs) => {
  const { sessionToken, isPauseTimer } = args;

  const currentUser = useSelector(getCurrentUserInfo);

  const onTimeOutHandle = () => {
    updateValues({
      isErrorModalOpen: true,
      errorMessage: null,
    });
  };

  const { timeoutRef, resetTimer } = useGameTimer({
    onTimeOutHandle,
    isPauseTimer,
  });

  const { sendJsonMessage, lastJsonMessage, readyState, getWebSocket } =
    useWebSocket<GameMessageType>(
      `${BASE_PLAY_GAME_WEBSOCKET_URL}${sessionToken}/${currentUser?.id}`,
      {
        shouldReconnect: () => true,
        // Don't connect until we have user ID
        ...(currentUser?.id ? {} : { shouldReconnect: () => false }),
      },
      !!currentUser?.id, // connect only when user ID is available
    );

  useEffect(() => {
    return () => {
      getWebSocket()?.close();
    };
  }, []);

  const {
    values: {
      roundResult,
      totalResult,
      isErrorModalOpen,
      errorMessage,
      currentMove,
      currentMessage,
      currentEmotion,
    },
    updateValues,
  } = useValues<GameStatusValuesType>({
    roundResult: null,
    totalResult: null,
    isErrorModalOpen: false,
  });

  useEffect(() => {
    if (lastJsonMessage?.type !== GameStateEnum.Heartbeat) {
      resetTimer();
      updateValues({
        currentMessage: lastJsonMessage,
      });
    }

    return () => {
      if (timeoutRef.current) {
        return clearTimeout(timeoutRef.current);
      }
    };
  }, [lastJsonMessage]);

  useEffect(() => {
    switch (lastJsonMessage?.type) {
      case GameStateEnum.Emotion:
        if (isGameEmotion(lastJsonMessage.content)) {
          updateValues({
            currentEmotion: lastJsonMessage.content,
          });
        }
        break;
      case GameStateEnum.Heartbeat:
        sendJsonMessage({ heartbeat: 'pong' });
        break;
      case GameStateEnum.Move:
        if (isGameMove(lastJsonMessage.content)) {
          updateValues({
            currentMove: lastJsonMessage.content,
          });
        }
        break;
      case GameStateEnum.Results:
        if (isGameRoundResult(lastJsonMessage.content)) {
          updateValues({
            roundResult: lastJsonMessage.content.round_results,
          });
        }
        break;
      case GameStateEnum.GameOver:
        if (isGameTotalResult(lastJsonMessage.content)) {
          updateValues({
            totalResult: lastJsonMessage.content,
          });
        }
        clearTimeout(timeoutRef.current ?? 0);
        break;
      case GameStateEnum.Error:
        updateValues({
          isErrorModalOpen: true,
          errorMessage:
            typeof lastJsonMessage.content === 'string'
              ? lastJsonMessage.content
              : null,
        });
        break;
      case GameStateEnum.Disconnected:
        updateValues({
          isErrorModalOpen: true,
          errorMessage:
            typeof lastJsonMessage.content === 'string'
              ? lastJsonMessage.content
              : null,
        });
        break;
      default:
        if (readyState === ReadyState.CLOSED && !totalResult) {
          updateValues({
            isErrorModalOpen: true,
            errorMessage: null,
          });
        }
    }
  }, [currentUser?.id, lastJsonMessage, readyState]);

  return {
    resetTimer,
    roundResult,
    totalResult,
    currentMove,
    currentEmotion,
    currentMessage,
    sendJsonMessage,
    isErrorModalOpen,
    errorMessage,
  };
};
