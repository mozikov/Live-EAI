import { createSlice, PayloadAction } from '@reduxjs/toolkit';

import { UserType, UserSchemaType } from '~/entities/user';
import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';

import { RoutePath } from '~/app/routers/routeConfig.tsx';

const initialState: UserSchemaType = {
  _inited: false,
  isAuth: false,
};

export const slice = createSlice({
  name: 'user',
  initialState,
  reducers: {
    setAuthData: (state, action: PayloadAction<UserType>) => {
      state.user = action.payload;

      state._inited = true;
      state.isAuth = true;
    },
    initAuthData: state => {
      const tokenAuth = localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY);

      if (tokenAuth) {
        state.isAuth = true;
      }

      state._inited = true;
    },
    logout: state => {
      state.user = undefined;
      state.isAuth = false;

      localStorage.removeItem(TOKEN_AUTH_LOCALSTORAGE_KEY);
      window.location.replace(RoutePath.AUTH);
    },
  },
});

export const { actions: userActions, reducer: userReducer } = slice;
