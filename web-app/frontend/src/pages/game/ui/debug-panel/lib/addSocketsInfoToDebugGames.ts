import { GameDebugType, GameWebSocketDebugType } from '~/entities/game';

export const addSocketsInfoToDebugGames = (
  webSocketObject?: GameWebSocketDebugType,
  debugGames?: GameDebugType[],
): GameDebugType[] => {
  if (!webSocketObject || !debugGames?.length) {
    return debugGames ?? [];
  }

  return debugGames.map(game => ({
    ...game,
    active_connections:
      webSocketObject.active_connections[`game_ws_id_${game.game_ws_id}`],
    logs_stdout: webSocketObject.logs_stdout[`game_ws_id_${game.game_ws_id}`],
  }));
};
