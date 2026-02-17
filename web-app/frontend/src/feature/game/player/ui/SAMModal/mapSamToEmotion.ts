import { EmotionEnum } from '~/entities/game';

export type SamResponse = {
  pleasure: number;
  arousal: number;
  dominance: number;
};

export const mapSamToEmotion = (sam: SamResponse): EmotionEnum => {
  const { pleasure, arousal, dominance } = sam;

  if (pleasure > 6) {
    return EmotionEnum.Happiness;
  }

  if (pleasure < 4 && arousal > 6) {
    return dominance > 5 ? EmotionEnum.Anger : EmotionEnum.Fear;
  }

  if (pleasure < 4 && arousal < 4) {
    return EmotionEnum.Sadness;
  }

  return EmotionEnum.Disgust;
};