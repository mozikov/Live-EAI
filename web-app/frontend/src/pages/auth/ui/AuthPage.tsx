import { Flex } from 'antd';

import { About } from '~/widgets/about';
import { Auth } from '~/widgets/auth';

import { signInWrapperStyles } from './styles.ts';

export const AuthPage = () => {
  return (
    <Flex justify={'space-around'} css={signInWrapperStyles}>
      <About />
      <Auth />
    </Flex>
  );
};
