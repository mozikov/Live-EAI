import { ReactNode } from 'react';

import { IS_FOOTER } from '~/shared/config';

import { Header } from './Header.tsx';
import { Main } from './Main.tsx';
import { Footer } from './Footer.tsx';

import { contentWrapperStyles, layoutWrapperStyles } from './styles.ts';

type LayoutProps = {
  children: ReactNode;
};

export const Layout = (props: LayoutProps) => {
  const { children } = props;

  return (
    <div css={layoutWrapperStyles}>
      <div css={contentWrapperStyles}>
        <Header />
        <Main>{children}</Main>
      </div>

      {IS_FOOTER && <Footer />}
    </div>
  );
};
