import { useEffect, useState } from 'react';
import { Flex, Form } from 'antd';
import { useTranslation } from 'react-i18next';
import { SerializedStyles } from '@emotion/react';

import { RoutePath } from '~/app/routers/routeConfig.tsx';

import {
  useGetAccessTokenMutation,
  useGetCurrentUserQuery,
  UserAuthDataType,
} from '~/entities/user';
import { InputPasswordField, InputField, DefaultButton } from '~/shared/ui';

import { TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config';
import { usePreserveQueryParamsNavigate } from '~/shared/lib';

import { CardWrapper } from './CardWrapper.tsx';

import {
  formSecondWrapperStyles,
  formThirdWrapperStyles,
  formWrapperStyles,
} from './styles.ts';

type SignInFormProps = {
  styles?: SerializedStyles;
  isActivate?: boolean;
};

export const SignInForm = (props: SignInFormProps) => {
  const { styles, isActivate } = props;

  const { t } = useTranslation('auth');

  const [isErrorForm, setIsErrorForm] = useState(false);

  const [signIn, { isLoading }] = useGetAccessTokenMutation();

  const { data: user } = useGetCurrentUserQuery(undefined, {
    skip: !localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY) || !isActivate,
  });

  const navigate = usePreserveQueryParamsNavigate();

  const [form] = Form.useForm<UserAuthDataType>();

  const onSignInHandle = () => signIn(form.getFieldsValue());

  const onFieldsChangeHandle = () => {
    setIsErrorForm(form.getFieldsError().some(({ errors }) => errors.length));
  };

  useEffect(() => {
    if (user) {
      navigate(RoutePath.GAMES);
    }
  }, [navigate, user]);

  return (
    <CardWrapper styles={styles}>
      <Form
        css={formWrapperStyles}
        name="sign-in"
        form={form}
        onFinish={onSignInHandle}
        onFieldsChange={onFieldsChangeHandle}
      >
        <Flex vertical css={formSecondWrapperStyles}>
          <Flex vertical css={formThirdWrapperStyles}>
            <InputField
              name="username"
              placeholder={t('form.email.placeholder')}
              rules={[{ required: true, message: '' }]}
              form={form}
              errorMessage={t('form.email.required.error')}
            />
            <InputPasswordField
              name="password"
              placeholder={t('form.password.placeholder')}
              rules={[{ required: true, message: '' }]}
              form={form}
              errorMessage={t('form.password.required.error')}
            />
            <DefaultButton
              loading={isLoading}
              disabled={isErrorForm}
              htmlType={'submit'}
            >
              {t('sign.in')}
            </DefaultButton>
          </Flex>
        </Flex>
      </Form>
    </CardWrapper>
  );
};
