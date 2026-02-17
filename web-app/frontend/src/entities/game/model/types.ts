import {
  GameNameEnum,
  GameOpponentTypeEnum,
  GameStateEnum,
  KuhnPokerActionEnum,
  LiarsDiceActionEnum,
  UltimatumPhaseEnum,
  UltimatumResponseEnum,
  StrategyEnum,
  EmotionEnum,
  UserPositionEnum,
} from '../config/constants.ts';

// Kuhn Poker specific types
export type KuhnPokerCardType = 'J' | 'Q' | 'K';

export type KuhnPokerMoveDataType = {
  user_position: UserPositionEnum;
  is_play_with_ai: boolean;
  current_round_number: number;
  opponent_type: GameOpponentTypeEnum;
  need_imitate_human: boolean;
  // Kuhn Poker specific fields
  card: KuhnPokerCardType;
  pot: number;
  player_bet: number;
  opponent_bet: number;
  available_actions: KuhnPokerActionEnum[];
};

export type KuhnPokerResultType = {
  round_number: number;
  player_card: KuhnPokerCardType;
  opponent_card: KuhnPokerCardType;
  player_actions: KuhnPokerActionEnum[];
  opponent_actions: KuhnPokerActionEnum[];
  winner: 'player' | 'opponent';
  player_winnings: number;
  pot: number;
  total_score_player_a: number;
  total_score_player_b: number;
};

// Liar's Dice specific types
export type LiarsDiceBidType = {
  quantity: number;
  face_value: number;
};

export type LiarsDiceMoveDataType = {
  user_position: UserPositionEnum;
  is_play_with_ai: boolean;
  current_round_number: number;
  opponent_type: GameOpponentTypeEnum;
  need_imitate_human: boolean;
  // Liar's Dice specific fields
  player_dice: number[];
  player_dice_count: number;
  opponent_dice_count: number;
  total_dice: number;
  current_bid: LiarsDiceBidType | null;
  bidder: string | null;
  available_actions: LiarsDiceActionEnum[];
};

export type LiarsDiceChallengeResultType = {
  actual_count: number;
  bid_quantity: number;
  bid_face_value: number;
  winner: string;
  loser: string;
  all_dice: number[];
  player_a_dice: number[];
  player_b_dice: number[];
};

export type LiarsDiceResultType = {
  round_number: number;
  challenge_result: LiarsDiceChallengeResultType;
  total_dice_player_a: number;
  total_dice_player_b: number;
  is_game_over: boolean;
  avatar_url?: string;
  playerB_emotion?: string;
};

// Ultimatum game specific types
export type UltimatumMoveDataType = {
  user_position: UserPositionEnum;
  is_play_with_ai: boolean;
  current_round_number: number;
  opponent_type: GameOpponentTypeEnum;
  need_imitate_human: boolean;
  // Ultimatum specific fields
  phase: UltimatumPhaseEnum;
  total_sum: number;
  proposer_keeps: number | null;
  responder_gets: number | null;
  is_proposer: boolean;
};

export type UltimatumResultType = {
  round_number: number;
  response: UltimatumResponseEnum;
  proposer_keeps: number;
  responder_gets: number;
  proposer_payoff: number;
  responder_payoff: number;
  total_score_proposer: number;
  total_score_responder: number;
  avatar_url?: string;
  playerB_emotion?: string;
};

export type GameType = {
  /*example: 3fa85f64-5717-4562-b3fc-2c963f66afa6*/
  id: string;
  title: string;
  description: string | null;
  name: GameNameEnum;
};

export type GameResponseListType = {
  data: GameType[];
};

export type GameInfoType = {
  current: GameType | null;
  sessionToken: string | null;
};

export type GameSchemaType = {
  gameInfo: GameInfoType;
};

export type StrategyType = 'Cooperate' | 'Defect';

export type GameResultType = {
  avatar_url: string | null;
  round_number: number;
  playerA_strategy: StrategyType;
  playerB_strategy: StrategyType;
  playerA_payoff: number;
  playerB_payoff: number;
  playerA_emotion: string | null;
  playerB_emotion: string | null;
  playerA_decision_scratchpad: string | null;
  playerB_decision_scratchpad: string | null;
  total_score_player_a: number;
  total_score_player_b: number;
};

export type GameRoundResultType = {
  round_results: GameResultType;
  game_history: GameResultType[];
};

export type PlayerMoveDataType = {
  strategy?: StrategyEnum;
  emotion?: EmotionEnum;
  action?: KuhnPokerActionEnum;
  // Liar's Dice specific
  action_type?: LiarsDiceActionEnum;
  quantity?: number;
  face_value?: number;
  // Ultimatum specific
  amount_to_keep?: number;
  amount_to_give?: number;
  agree?: boolean;
};

export type GameTotalResultType = {
  playerA_payoff: number;
  playerB_payoff: number;
};

export type GameMoveType = {
  user_position: UserPositionEnum;
  is_play_with_ai: boolean;
  current_round_number: number;
  opponent_type: GameOpponentTypeEnum;
  need_imitate_human: boolean;
};

export type GameEmotionType = {
  content: string;
  type: 'video' | 'text' | 'audio';
};

export type GameMessageType = {
  type: GameStateEnum;
  content:
    | string
    | GameRoundResultType
    | GameTotalResultType
    | GameMoveType
    | KuhnPokerMoveDataType
    | KuhnPokerResultType
    | LiarsDiceMoveDataType
    | LiarsDiceResultType
    | UltimatumMoveDataType
    | UltimatumResultType
    | GameEmotionType[];
};

export type GameThemeConfigType = {
  titleColor: string;
  backgroundImage: string;
  firstPlayerImage: string;
  secondPlayerImage: string;
  circleImage: string;
  rulesImage: string;
  coverImage: string;
};

export type RoundDebugType = {
  id: string;
  playerA_strategy: StrategyType | null;
  playerB_strategy: StrategyType | null;
  round_number: number;
};

export type GameDebugType = {
  name: string;
  game_ws_id: string;
  player_a_id: string;
  player_a_email: string;
  player_b_id: string;
  player_b_email: string;
  start_time: string;
  end_time: string;
  rounds: RoundDebugType[];
  active_connections?: string[];
  logs_stdout?: Record<string, string[]>;
};

export type GameWebSocketDebugType = {
  active_connections: Record<string, string[]>;
  logs_stdout: Record<string, Record<string, string[]>>;
};
