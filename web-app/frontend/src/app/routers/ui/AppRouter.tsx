import { Suspense, useCallback } from 'react';
import { Route, Routes } from 'react-router-dom';

import { Layout } from '~/widgets/layout';

import { RequireAuth } from './RequireAuth.tsx';
import { CheckAuth } from './CheckAuth.tsx';

import { AppRouteProps, routeConfig } from '../routeConfig.tsx';

export const AppRouter = () => {
  const renderWithWrapper = useCallback(
    ({ element, path, authOnly }: AppRouteProps) => {
      const Element = (
        <Suspense>
          <Layout>{element}</Layout>
        </Suspense>
      );

      return (
        <Route
          path={path}
          element={
            authOnly ? (
              <RequireAuth>{Element}</RequireAuth>
            ) : (
              <CheckAuth currentPath={path}>{Element}</CheckAuth>
            )
          }
          key={path}
        />
      );
    },
    [],
  );

  return <Routes>{Object.values(routeConfig).map(renderWithWrapper)}</Routes>;
};
