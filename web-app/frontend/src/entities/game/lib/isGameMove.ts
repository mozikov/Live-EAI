import {
  GameMessageType,
  GameMoveType,
} from '../model/types.ts';

export const isGameMove = (
  content: GameMessageType['content'],
): content is GameMoveType => {
  return (
    typeof content === 'object' &&
    content !== null &&
    'current_round_number' in content
  );
};
