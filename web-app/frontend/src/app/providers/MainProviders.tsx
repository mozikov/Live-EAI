import { ReactNode } from 'react';
import { ConfigProvider } from 'antd';

import { COLORS_VALUES } from '~/shared/config';

type MainProvidersProps = {
  children: ReactNode;
};

export const MainProviders = (props: MainProvidersProps) => {
  const { children } = props;

  return (
    <ConfigProvider
      theme={{
        token: {
          fontFamily: 'Inter, sans-serif',
          fontSize: 12,
          colorPrimary: COLORS_VALUES.PRIMARY,
          colorText: COLORS_VALUES.TEXT,
        },
      }}
    >
      {children}
    </ConfigProvider>
  );
};
