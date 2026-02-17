import { StateSchema } from '~/app/providers/StoreProvider';

export const getGameInfo = ({ game }: StateSchema) => game.gameInfo;
