import { Card, Collapse, Flex, Table, Tag, Typography } from 'antd';

import { GameDebugType } from '~/entities/game';

import { DebugRound } from './DebugRound.tsx';

import { gameDebugColumns } from '../constants.tsx';

type DebugViewProps = {
  debugData: GameDebugType;
  isLoading: boolean;
};

export const DebugView = (props: DebugViewProps) => {
  const { debugData, isLoading } = props;

  return (
    <Card
      style={{
        marginBottom: 15,
        width: '100%',
      }}
    >
      <Table
        loading={isLoading}
        columns={gameDebugColumns}
        dataSource={[{ ...debugData }]}
        pagination={false}
        style={{
          marginBottom: 10,
        }}
      />
      <DebugRound debugData={debugData} />
      {debugData.logs_stdout && (
        <Collapse
          style={{
            marginTop: 10,
          }}
        >
          <Collapse.Panel
            key="logs"
            header={<Typography.Text strong>Логи</Typography.Text>}
            showArrow
          >
            <Flex justify={'space-between'}>
              {!!debugData.logs_stdout[debugData.player_a_email]?.length && (
                <Flex
                  vertical
                  style={{
                    marginTop: 15,
                  }}
                >
                  <Typography.Text strong>
                    {debugData.player_a_email}
                  </Typography.Text>
                  {debugData.logs_stdout[debugData.player_a_email].map(
                    (log, index) => (
                      <Tag
                        key={index}
                        bordered={false}
                        color="geekblue"
                        style={{
                          fontSize: 12,
                          margin: 10,
                        }}
                      >
                        {index}. {log}
                      </Tag>
                    ),
                  )}
                </Flex>
              )}
              {
                <Flex
                  vertical
                  style={{
                    marginTop: 15,
                  }}
                >
                  <Typography.Text strong>
                    {debugData.player_b_email}
                  </Typography.Text>
                  {!!debugData.logs_stdout[debugData.player_b_email]?.length &&
                    debugData?.logs_stdout[debugData.player_b_email].map(
                      (log, index) => (
                        <Tag
                          key={index}
                          bordered={false}
                          color="red"
                          style={{
                            fontSize: 12,
                            margin: 10,
                          }}
                        >
                          {index}. {log}
                        </Tag>
                      ),
                    )}
                </Flex>
              }
            </Flex>
          </Collapse.Panel>
        </Collapse>
      )}

      {!!debugData.active_connections?.length && (
        <div
          style={{
            marginTop: 15,
          }}
        >
          <Typography.Text strong>Активные соединения: </Typography.Text>

          {debugData.active_connections.map(socket => (
            <Tag
              key={socket}
              bordered={false}
              color="processing"
              style={{
                fontSize: 14,
              }}
            >
              {socket}
            </Tag>
          ))}
        </div>
      )}
    </Card>
  );
};
