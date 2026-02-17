import { createSlice, PayloadAction } from '@reduxjs/toolkit';

import { GameSchemaType, GameInfoType } from '../model/types.ts';

const initialState: GameSchemaType = {
  gameInfo: {
    current: null,
    sessionToken: null,
  },
};

export const gameSlice = createSlice({
  name: 'game',
  initialState,
  reducers: {
    setGameInfo: (state, action: PayloadAction<Partial<GameInfoType>>) => {
      state.gameInfo = { ...state.gameInfo, ...action.payload };
    },
  },
});

export const { actions: gameActions, reducer: gameReducer } = gameSlice;
