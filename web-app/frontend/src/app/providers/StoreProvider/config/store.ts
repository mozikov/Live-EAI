import { configureStore, isRejected, Middleware } from '@reduxjs/toolkit';
import { notification } from 'antd';

import { userApi, userReducer } from '~/entities/user';
import { gamesApi, gameReducer } from '~/entities/game';

import { getErrorMessage } from '~/shared/lib';

export const rtkQueryErrorLogger: Middleware = () => next => action => {
  if (isRejected(action)) {
    notification.error({ message: getErrorMessage(action.payload) });
  }
  return next(action);
};

export const store = configureStore({
  reducer: {
    user: userReducer,
    game: gameReducer,
    [userApi.reducerPath]: userApi.reducer,
    [gamesApi.reducerPath]: gamesApi.reducer,
  },
  middleware: getDefaultMiddleware =>
    getDefaultMiddleware().concat(
      userApi.middleware,
      gamesApi.middleware,
      rtkQueryErrorLogger,
    ),
});
