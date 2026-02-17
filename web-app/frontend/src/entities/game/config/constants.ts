import { COLORS_VALUES } from '~/shared/config';

import prisonerBackgroundImage from '~/shared/assets/prisoner-background.svg';
import prisonerFirstPlayerImage from '~/shared/assets/prisoner-first-player.svg';
import prisonerSecondPlayerImage from '~/shared/assets/prisoner-second-player.svg';
import defaultCircleImage from '~/shared/assets/default-circle.svg';
import prisonerRulesImage from '~/shared/assets/prisoner-rules.png';
import prisonerCoverImage from '~/shared/assets/prisoner-cover.svg';
import bosBackgroundImage from '~/shared/assets/bos-background.svg';
import bosFirstPlayerImage from '~/shared/assets/bos-first-player.svg';
import bosSecondPlayerImage from '~/shared/assets/bos-second-player.svg';
import bosCircleImage from '~/shared/assets/bos-circle.svg';
import bosRulesImage from '~/shared/assets/bos-rules.png';
import bosCoverImage from '~/shared/assets/bos-cover.svg';
import defaultBackgroundImage from '~/shared/assets/background-default.svg';
import defaultFirstPlayerImage from '~/shared/assets/default-first-player.svg';
import defaultSecondPlayerImage from '~/shared/assets/default-second-player.svg';
import kuhnPokerBackgroundImage from '~/shared/assets/kuhn-poker-background.svg';
import kuhnPokerFirstPlayerImage from '~/shared/assets/kuhn-poker-first-player.svg';
import kuhnPokerSecondPlayerImage from '~/shared/assets/kuhn-poker-second-player.svg';
import kuhnPokerCircleImage from '~/shared/assets/kuhn-poker-circle.svg';
import kuhnPokerCoverImage from '~/shared/assets/kuhn-poker-cover.svg';

import { GameThemeConfigType } from '../model/types.ts';

export const MIN_ROUND_NUMBER = 1;

export const enum StrategyEnum {
  Cooperate = 'Cooperate',
  Defect = 'Defect',
}

export const enum EmotionEnum {
  Anger = 'anger',
  Disgust = 'disgust',
  Fear = 'fear',
  Happiness = 'happiness',
  Sadness = 'sadness',
}

// Kuhn Poker specific actions
export const enum KuhnPokerActionEnum {
  Check = 'check',
  Bet = 'bet',
  Fold = 'fold',
  Call = 'call',
}

// Liar's Dice specific actions
export const enum LiarsDiceActionEnum {
  Bid = 'bid',
  Challenge = 'challenge',
}

// Ultimatum game specific
export const enum UltimatumPhaseEnum {
  Proposal = 'proposal',
  Response = 'response',
  Finished = 'finished',
}

export const enum UltimatumResponseEnum {
  Accept = 'accept',
  Reject = 'reject',
}

export const enum GameStateEnum {
  Wait = 'wait',
  Move = 'move',
  Results = 'results',
  GameOver = 'game_over',
  Error = 'error',
  WaitPlayers = 'wait_players',
  Disconnected = 'disconnected',
  Heartbeat = 'heartbeat',
  Emotion = 'emotion',
}

export const enum GameNameEnum {
  'prisoners_dilemma' = 'prisoners_dilemma',
  'battle_of_sexes' = 'battle_of_sexes',
  'kuhn_poker' = 'kuhn_poker',
  'liars_dice' = 'liars_dice',
  'ultimatum' = 'ultimatum',
  'default' = 'default',
}

export const enum UserPositionEnum {
  playerA = 'player_a',
  playerB = 'player_b',
}

export enum GameOpponentTypeEnum {
  AI = 'ai',
  Human = 'human',
  Any = 'any',
}

export const GAME_THEME_VIEW: Record<GameNameEnum, GameThemeConfigType> = {
  [GameNameEnum.prisoners_dilemma]: {
    titleColor: COLORS_VALUES.ALMOND,
    backgroundImage: prisonerBackgroundImage,
    firstPlayerImage: prisonerFirstPlayerImage,
    secondPlayerImage: prisonerSecondPlayerImage,
    circleImage: defaultCircleImage,
    rulesImage: prisonerRulesImage,
    coverImage: prisonerCoverImage,
  },
  [GameNameEnum.battle_of_sexes]: {
    titleColor: COLORS_VALUES.TITLE_TEXT,
    backgroundImage: bosBackgroundImage,
    firstPlayerImage: bosFirstPlayerImage,
    secondPlayerImage: bosSecondPlayerImage,
    circleImage: bosCircleImage,
    rulesImage: bosRulesImage,
    coverImage: bosCoverImage,
  },
  [GameNameEnum.kuhn_poker]: {
    titleColor: COLORS_VALUES.TITLE_TEXT,
    backgroundImage: kuhnPokerBackgroundImage,
    firstPlayerImage: kuhnPokerFirstPlayerImage,
    secondPlayerImage: kuhnPokerSecondPlayerImage,
    circleImage: kuhnPokerCircleImage,
    rulesImage: prisonerRulesImage,  // TODO: Add kuhn poker rules image
    coverImage: kuhnPokerCoverImage,
  },
  [GameNameEnum.liars_dice]: {
    titleColor: '#8B4513',  // Brown color for dice theme
    backgroundImage: defaultBackgroundImage,  // TODO: Add liars dice background
    firstPlayerImage: defaultFirstPlayerImage,  // TODO: Add liars dice player images
    secondPlayerImage: defaultSecondPlayerImage,
    circleImage: defaultCircleImage,
    rulesImage: prisonerRulesImage,  // TODO: Add liars dice rules image
    coverImage: prisonerCoverImage,  // TODO: Add liars dice cover image
  },
  [GameNameEnum.ultimatum]: {
    titleColor: '#1E3A5F',  // Blue color for ultimatum theme
    backgroundImage: defaultBackgroundImage,  // TODO: Add ultimatum background
    firstPlayerImage: defaultFirstPlayerImage,  // TODO: Add ultimatum player images
    secondPlayerImage: defaultSecondPlayerImage,
    circleImage: defaultCircleImage,
    rulesImage: prisonerRulesImage,  // TODO: Add ultimatum rules image
    coverImage: prisonerCoverImage,  // TODO: Add ultimatum cover image
  },
  [GameNameEnum.default]: {
    titleColor: COLORS_VALUES.TITLE_TEXT,
    backgroundImage: defaultBackgroundImage,
    firstPlayerImage: defaultFirstPlayerImage,
    secondPlayerImage: defaultSecondPlayerImage,
    circleImage: defaultCircleImage,
    rulesImage: prisonerRulesImage,
    coverImage: prisonerCoverImage,
  },
};
