import {
  GameMessageType,
  GameEmotionType,
} from '../model/types.ts';

export const isGameEmotion = (
  content: GameMessageType['content'],
): content is GameEmotionType[] => {
  return (
    typeof content === 'object' &&
    content !== null &&
    Array.isArray(content) &&
    !!content.length &&
    'type' in content[0]
  );
};
