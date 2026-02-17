import { ReactNode } from 'react';

import { Flex, Typography } from 'antd';

type PlayerInfoProps = {
  title: string;
  strategy?: string;
  payoff: ReactNode;
};

export const PlayerInfo = (props: PlayerInfoProps) => {
  const { title, strategy, payoff } = props;

  return (
    <Flex vertical>
      <Typography.Text style={{ fontWeight: 'bold', fontSize: 23 }}>
        {title}
      </Typography.Text>
      <Typography.Text style={{ fontSize: 16 }}>{strategy}</Typography.Text>
      <Typography.Text style={{ fontSize: 16 }}>{payoff}</Typography.Text>
    </Flex>
  );
};
