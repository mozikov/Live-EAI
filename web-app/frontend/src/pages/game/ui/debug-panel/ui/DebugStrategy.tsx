import { Tag, Typography } from 'antd';

import { StrategyType } from '~/entities/game';

type DebugStrategyProps = {
  playerName: string;
  strategy: StrategyType | null;
};

export const DebugStrategy = (props: DebugStrategyProps) => {
  const { playerName, strategy } = props;
  return (
    <>
      <Typography.Text>{`${playerName} стратегия:`}</Typography.Text>{' '}
      {strategy ? (
        <Tag color="purple">{strategy}</Tag>
      ) : (
        <Tag color="red">Не указана</Tag>
      )}
    </>
  );
};
