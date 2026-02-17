import { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';

import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';

import { RoutePath } from '../routeConfig.tsx';

type CheckAuthProps = {
  currentPath?: string;
  children: ReactNode;
};

export const CheckAuth = (props: CheckAuthProps) => {
  const { currentPath, children } = props;

  const location = useLocation();

  const tokenAuth = localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY);

  if (currentPath === RoutePath.AUTH && tokenAuth) {
    return <Navigate to={RoutePath.GAMES} state={{ from: location }} replace />;
  }

  return children;
};
