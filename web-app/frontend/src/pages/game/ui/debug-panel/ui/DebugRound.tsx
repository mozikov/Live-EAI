import { Collapse, Space, Typography } from 'antd';

import { GameDebugType } from '~/entities/game/model/types.ts';

import { DebugStrategy } from './DebugStrategy.tsx';

const { Panel } = Collapse;

type DebugRoundProps = {
  debugData: GameDebugType;
};

export const DebugRound = (props: DebugRoundProps) => {
  const { debugData } = props;

  return (
    <Collapse defaultActiveKey={['0']}>
      {debugData.rounds.map(round => (
        <Panel header={`Раунд ${round.round_number}`} key={round.id}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            <Typography.Text>
              ID раунда: <Typography.Text strong>{round.id}</Typography.Text>
            </Typography.Text>

            <DebugStrategy
              playerName={'Игрок A'}
              strategy={round.playerA_strategy}
            />
            <DebugStrategy
              playerName={'Игрок B'}
              strategy={round.playerB_strategy}
            />
          </Space>
        </Panel>
      ))}
    </Collapse>
  );
};
