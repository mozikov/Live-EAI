import { StateSchema } from '~/app/providers/StoreProvider';

export const getCurrentUserInfo = (state: StateSchema) => state.user.user;
