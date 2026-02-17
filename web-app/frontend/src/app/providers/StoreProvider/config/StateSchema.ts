import { UserSchemaType } from '~/entities/user';
import { GameSchemaType } from '~/entities/game';

export type StateSchema = {
  user: UserSchemaType;
  game: GameSchemaType;
};
