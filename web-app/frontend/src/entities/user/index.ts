export {
  type UserSchemaType,
  type UserAuthDataType,
  type UserAuthType,
  type UserRegistrationDataType,
  type UserType,
} from './model/types.ts';

export { userReducer, userActions } from './model/slice.ts';
export { getUserInited } from './model/selectors/getUserInited.ts';
export { getCurrentUserInfo } from './model/selectors/getCurrentUserInfo.ts';
export { getIsAuth } from './model/selectors/getIsAuth.ts';

export {
  userApi,
  useGetCurrentUserQuery,
  useGetAccessTokenMutation,
  useCreateUserMutation,
  useResendActivationMutation,
  useGetActivateTokenQuery,
} from './api/userApi.ts';

export { UserInfo } from './ui/UserInfo.tsx';
