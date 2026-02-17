import { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';

import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';

import { RoutePath } from '../routeConfig.tsx';

type RequireAuthProps = {
  children: ReactNode;
};

export const RequireAuth = (props: RequireAuthProps) => {
  const { children } = props;

  const location = useLocation();

  const tokenAuth = localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY);

  if (!tokenAuth) {
    return <Navigate to={RoutePath.AUTH} state={{ from: location }} replace />;
  }

  return children;
};
