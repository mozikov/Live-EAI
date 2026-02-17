import {
  GameMessageType,
  GameTotalResultType,
} from '../model/types.ts';

export const isGameTotalResult = (
  content: GameMessageType['content'],
): content is GameTotalResultType => {
  return (
    typeof content === 'object' &&
    content !== null &&
    'playerA_payoff' in content
  );
};
