import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';

import { Flex } from 'antd';
import { css } from '@emotion/react';

import { SignInForm } from '~/widgets/auth';
import { useGetActivateTokenQuery } from '~/entities/user';

export const ActivatePage = () => {
  const { token } = useParams();

  const [isActivateEmail, setIsActivateEmail] = useState(false);

  const { isSuccess } = useGetActivateTokenQuery(token);

  useEffect(() => {
    if (isSuccess) {
      setIsActivateEmail(isSuccess);
    }
  }, [isSuccess]);

  return (
    <Flex align={'center'}>
      <SignInForm
        styles={css`
          border-radius: 16px;
          max-height: 450px;
        `}
        isActivate={isActivateEmail}
      />
    </Flex>
  );
};
