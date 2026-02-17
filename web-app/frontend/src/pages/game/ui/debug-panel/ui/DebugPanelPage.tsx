import { Alert, Flex, Spin } from 'antd';

import {
  useDebugGameQuery,
  useDebugGameSocketsConnectionQuery,
} from '~/entities/game';

import { DebugView } from './DebugView.tsx';

import { addSocketsInfoToDebugGames } from '../lib/addSocketsInfoToDebugGames.ts';

export const DebugPanelPage = () => {
  const { data, isLoading, isError } = useDebugGameQuery(undefined, {
    pollingInterval: 10000,
  });

  const { data: sockets } = useDebugGameSocketsConnectionQuery(undefined, {
    pollingInterval: 10000,
  });

  const gameDebugList = addSocketsInfoToDebugGames(sockets, data);

  if (isError) {
    return (
      <div
        style={{
          width: '50%',
          height: 50,
        }}
      >
        <Alert message="Ошибка при загрузке данных" type="error" showIcon />
      </div>
    );
  }

  if (!gameDebugList?.length && !isLoading) {
    return (
      <div
        style={{
          width: '50%',
          height: 50,
        }}
      >
        <Alert message="Список пуст" type="warning" showIcon />{' '}
      </div>
    );
  }

  return (
    <Flex vertical>
      <Spin size="large" spinning={isLoading}>
        <div
          style={{
            height: '80dvh',
            overflowY: 'auto',
            width: '80dvw',
            overflowX: 'auto',
          }}
        >
          <div
            style={{
              width: 'fit-content',
            }}
          >
            {gameDebugList?.map(debugData => (
              <DebugView
                debugData={debugData}
                key={debugData.game_ws_id}
                isLoading={isLoading}
              />
            ))}
          </div>
        </div>
      </Spin>
    </Flex>
  );
};
