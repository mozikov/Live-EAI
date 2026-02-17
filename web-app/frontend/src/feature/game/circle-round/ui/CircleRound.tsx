import {
  GAME_THEME_VIEW,
  GameMoveType,
  GameTotalResultType,
  GameType,
} from '~/entities/game';

import { circleStyles, currentRoundStyles } from '../styles.ts';

type CircleRoundProps = {
  currentMove: GameMoveType | undefined;
  totalResult: GameTotalResultType | null;
  currentGame: GameType | null;
};

export const CircleRound = (props: CircleRoundProps) => {
  const { currentGame, currentMove, totalResult } = props;
  return (
    <>
      {currentMove && !totalResult ? (
        <div css={[circleStyles, currentRoundStyles(currentGame?.name)]}>
          {currentMove.current_round_number}
        </div>
      ) : (
        <img
          src={
            currentGame?.name
              ? GAME_THEME_VIEW[currentGame.name].circleImage
              : GAME_THEME_VIEW.default.circleImage
          }
          alt={'circle'}
          css={circleStyles}
        />
      )}
    </>
  );
};
