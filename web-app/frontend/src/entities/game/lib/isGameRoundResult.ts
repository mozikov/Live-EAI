import {
  GameMessageType,
  GameRoundResultType,
} from '../model/types.ts';

export const isGameRoundResult = (
  content: GameMessageType['content'],
): content is GameRoundResultType => {
  return (
    typeof content === 'object' &&
    content !== null &&
    'round_results' in content
  );
};
