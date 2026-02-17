import { Tabs, TabsProps } from 'antd';
import { useTranslation } from 'react-i18next';

import { SignInForm } from './SignInForm.tsx';
import { SignUpForm } from './SignUpForm.tsx';

import { tabsStyles } from './styles.ts';

export const Auth = () => {
  const { t } = useTranslation('auth');

  const items: TabsProps['items'] = [
    {
      key: '1',
      label: t('sign.in'),
      children: <SignInForm isActivate={true} />,
    },
    {
      key: '2',
      label: t('sign.up'),
      children: <SignUpForm />,
    },
  ];

  return (
    <Tabs
      type="card"
      items={items}
      style={{
        height: '100%',
      }}
      css={tabsStyles}
    />
  );
};
