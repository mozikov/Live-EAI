import { createApi } from '@reduxjs/toolkit/query/react';

import { userActions } from '~/entities/user';

import { axiosBaseQuery } from '~/shared/api';
import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';

import {
  UserAuthDataType,
  UserRegistrationDataType,
  UserAuthType,
  UserType,
} from '../model/types.ts';

export const userApi = createApi({
  reducerPath: 'userApi',
  baseQuery: axiosBaseQuery(),
  endpoints: build => ({
    getAccessToken: build.mutation<string, UserAuthDataType>({
      query: data => ({
        url: 'login/access-token',
        method: 'POST',
        data: new URLSearchParams(data),
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      }),
      transformResponse: ({ access_token }: UserAuthType) => {
        localStorage.setItem(TOKEN_AUTH_LOCALSTORAGE_KEY, access_token);

        return access_token;
      },
    }),
    getActivateToken: build.query<void, string | undefined>({
      query: token => ({
        url: `activate/${token}`,
      }),
    }),
    createUser: build.mutation<string, UserRegistrationDataType>({
      query: data => ({
        url: 'users',
        method: 'POST',
        data,
      }),
    }),
    resendActivation: build.mutation<string, { email: string }>({
      query: data => ({
        url: 'users/resend-activation',
        method: 'POST',
        data,
      }),
    }),
    getCurrentUser: build.query<UserType, void>({
      query: () => ({
        url: 'users/current-user',
      }),
      async onQueryStarted(_, { dispatch, queryFulfilled }) {
        try {
          const { data } = await queryFulfilled;

          dispatch(userActions.setAuthData(data));
        } catch (error) {
          dispatch(userActions.logout());

          console.error(error);
        }
      },
    }),
  }),
});

export const {
  useGetAccessTokenMutation,
  useCreateUserMutation,
  useResendActivationMutation,
  useGetActivateTokenQuery,
  useGetCurrentUserQuery,
} = userApi;
