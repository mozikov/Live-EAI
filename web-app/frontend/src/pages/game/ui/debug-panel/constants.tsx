import { ColumnProps } from 'antd/es/table';

import { GameDebugType } from '~/entities/game';

import { getFormatDate } from './lib/getFormatDate.ts';

export const gameDebugColumns: ColumnProps<GameDebugType>[] = [
  {
    title: 'Название игры',
    dataIndex: 'name',
    key: 'name',
  },
  {
    title: 'Game WS: ID',
    dataIndex: 'game_ws_id',
    key: 'game_ws_id',
  },
  {
    title: 'Игрок A: ID',
    dataIndex: 'player_a_id',
    key: 'player_a_id',
  },
  {
    title: 'Email: игрока A',
    dataIndex: 'player_a_email',
    key: 'player_a_email',
  },
  {
    title: 'Игрок B: ID',
    dataIndex: 'player_b_id',
    key: 'player_b_id',
  },
  {
    title: 'Email: игрока B',
    dataIndex: 'player_b_email',
    key: 'player_b_email',
  },
  {
    title: 'Начало матча',
    dataIndex: 'start_time',
    key: 'start_time',
    render: (dateString: string) => <span>{getFormatDate(dateString)}</span>,
  },
  {
    title: 'Конец матча',
    dataIndex: 'end_time',
    key: 'end_time',
    render: (dateString: string) => <span>{getFormatDate(dateString)}</span>,
  },
];
