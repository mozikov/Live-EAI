import { SerializedError } from '@reduxjs/toolkit';
import { BaseQueryError } from '@reduxjs/toolkit/query';

import i18n from 'i18next';

import { ResponseErrorType } from '../model/types.ts';

export const getErrorMessage = (
  payload: ResponseErrorType | SerializedError | BaseQueryError<any>,
) => {
  if ('data' in payload && 'detail' in payload.data) {
    return payload.data.detail;
  }
  return i18n.t('common:default.error.message');
};
