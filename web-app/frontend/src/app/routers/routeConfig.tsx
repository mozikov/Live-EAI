import { RouteProps } from 'react-router-dom';

import { DebugPanelPage, GamePage, GameListPage } from '~/pages/game';
import { AuthPage, ActivatePage } from '~/pages/auth';

export type AppRouteProps = RouteProps & {
  authOnly?: boolean;
};

export enum AppRoutes {
  AUTH = 'AUTH',
  GAMES = 'GAMES',
  ACTIVATE = 'ACTIVATE',
  GAME = 'GAME',
  DEBUG = 'DEBUG',

  NOT_FOUND = 'NOT_FOUND',
}

export const RoutePath: Record<AppRoutes, string> = {
  [AppRoutes.GAMES]: '/games',
  [AppRoutes.GAME]: '/games/:name/:gameWsId',
  [AppRoutes.AUTH]: '/auth',
  [AppRoutes.ACTIVATE]: '/activate/:token',
  [AppRoutes.DEBUG]: '/debug',

  [AppRoutes.NOT_FOUND]: '*',
};

export const routeConfig: Record<AppRoutes, AppRouteProps> = {
  [AppRoutes.GAMES]: {
    path: RoutePath.GAMES,
    element: <GameListPage />,
    authOnly: true,
  },
  [AppRoutes.GAME]: {
    path: RoutePath.GAME,
    element: <GamePage />,
    authOnly: true,
  },
  [AppRoutes.AUTH]: {
    path: RoutePath.AUTH,
    element: <AuthPage />,
  },
  [AppRoutes.NOT_FOUND]: {
    path: RoutePath.NOT_FOUND,
    element: <GameListPage />,
    authOnly: true,
  },
  [AppRoutes.DEBUG]: {
    path: RoutePath.DEBUG,
    element: <DebugPanelPage />,
    authOnly: true,
  },
  [AppRoutes.ACTIVATE]: {
    path: RoutePath.ACTIVATE,
    element: <ActivatePage />,
  },
};
