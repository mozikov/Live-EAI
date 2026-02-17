import { Suspense, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';

import {
  getUserInited,
  useGetCurrentUserQuery,
  userActions,
} from '~/entities/user';

import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';

import { AppRouter } from './routers';
import { GlobalStyles } from './styles/global';

function App() {
  const dispatch = useDispatch();

  useGetCurrentUserQuery(undefined, {
    skip: !localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY),
  });

  const init = useSelector(getUserInited);

  useEffect(() => {
    dispatch(userActions.initAuthData());
  }, [dispatch]);

  return (
    <Suspense fallback={null}>
      <GlobalStyles />
      {init && <AppRouter />}
    </Suspense>
  );
}

export default App;
