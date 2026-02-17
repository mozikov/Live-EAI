import axios, { AxiosError, AxiosRequestConfig } from 'axios';
import { BaseQueryFn } from '@reduxjs/toolkit/query';
import { getI18n } from 'react-i18next';

import {
  BASE_API_URL,
  TOKEN_AUTH_LOCALSTORAGE_KEY,
} from '../config/contants.ts';

type axiosBaseQueryArgs = { baseUrl: string };

export const axiosBaseQuery =
  (
    { baseUrl }: axiosBaseQueryArgs = { baseUrl: BASE_API_URL },
  ): BaseQueryFn<
    {
      url: string;
      method?: AxiosRequestConfig['method'];
      data?: AxiosRequestConfig['data'];
      params?: AxiosRequestConfig['params'];
      headers?: AxiosRequestConfig['headers'];
    },
    unknown,
    unknown
  > =>
  async ({ url, method, data, params, headers }) => {
    try {
      const result = await axios({
        url: baseUrl + url,
        method,
        data,
        params,
        headers: {
          authorization: `Bearer ${localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY) || ''}`,
          'accept-language': getI18n()?.language,
          ...headers,
        },
      });
      return { data: result.data };
    } catch (axiosError) {
      const err = axiosError as AxiosError;
      return {
        error: {
          status: err.response?.status,
          data: err.response?.data || err.message,
        },
      };
    }
  };
