import { Typography } from 'antd';

import { playerInfoStyles } from '../styles.ts';

type TotalScoreProps = {
  totalScore: string;
};

export const TotalScore = (props: TotalScoreProps) => {
  const { totalScore } = props;

  return (
    <Typography.Text style={playerInfoStyles.scoreText}>
      {totalScore}
    </Typography.Text>
  );
};
