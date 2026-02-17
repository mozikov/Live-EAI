// import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { BrowserRouter } from 'react-router-dom';

import { MainProviders, StoreProvider } from '~/app/providers';

import App from './app/App.tsx';

import '~/shared/config/i18n.ts';

createRoot(document.getElementById('root')!).render(
  <BrowserRouter>
    <StoreProvider>
      <MainProviders>
        {/*<StrictMode>*/}
        <App />
        {/*</StrictMode>*/}
      </MainProviders>
    </StoreProvider>
  </BrowserRouter>,
);
