import { createApi } from '@reduxjs/toolkit/query/react';

import { axiosBaseQuery } from '~/shared/api';

import {
  GameType,
  GameResponseListType,
  GameDebugType,
  GameWebSocketDebugType,
} from '../model/types.ts';

export const gamesApi = createApi({
  baseQuery: axiosBaseQuery(),
  reducerPath: 'gamesApi',
  endpoints: build => ({
    getGames: build.query<GameType[], string>({
      query: () => ({
        url: 'games/',
      }),
      transformResponse: ({ data }: GameResponseListType) => data,
    }),
    findGame: build.mutation<string, string>({
      query: game => ({
        url: `games/find/${game}`,
        method: 'GET',
      }),
    }),
    debugGame: build.query<GameDebugType[], void>({
      query: () => ({
        url: 'games/debug-game',
      }),
    }),
    debugGameSocketsConnection: build.query<GameWebSocketDebugType, void>({
      query: () => ({
        url: 'games/debug-socket-connections',
      }),
    }),
  }),
});

export const {
  useGetGamesQuery,
  useFindGameMutation,
  useDebugGameQuery,
  useDebugGameSocketsConnectionQuery,
} = gamesApi;
