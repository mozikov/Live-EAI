import { useEffect } from 'react';
import { css } from '@emotion/react';
import { Flex, Radio, Form, Typography, Button, RadioChangeEvent } from 'antd';
import { FormOutlined, MinusSquareOutlined } from '@ant-design/icons';

import { Trans, useTranslation } from 'react-i18next';

import { ResendActivationButton } from '~/feature/auth';
import {
  useCreateUserMutation,
  UserRegistrationDataType,
} from '~/entities/user';
import { BREAKPOINTS_VALUES } from '~/shared/config';
import { useValues, useNotification } from '~/shared/lib';

import {
  TextLink,
  DefaultButton,
  InputField,
  InputPasswordField,
} from '~/shared/ui';

import { CardWrapper } from './CardWrapper.tsx';
import { RuleCheckbox } from './RuleCheckbox.tsx';

import {
  formFourthWrapperStyles,
  formThirdWrapperStyles,
  formWrapperStyles,
  radioStyles,
} from './styles.ts';

export type SignUpFormValuesType = {
  isVisibleResendBtn: boolean;
  isErrorForm: boolean;
  isDisplayForm: boolean;
  fieldWorkplaceDisabled: boolean;
  fieldStudyPlaceDisabled: boolean;
};

export const SignUpForm = () => {
  const { t } = useTranslation('auth');

  const [form] = Form.useForm<UserRegistrationDataType>();

  const {
    values: {
      isVisibleResendBtn,
      isErrorForm,
      isDisplayForm,
      fieldWorkplaceDisabled,
      fieldStudyPlaceDisabled,
    },
    updateValues,
  } = useValues<SignUpFormValuesType>({
    isVisibleResendBtn: false,
    isErrorForm: false,
    isDisplayForm: true,
    fieldWorkplaceDisabled: true,
    fieldStudyPlaceDisabled: true,
  });

  const [create, { isLoading, isSuccess }] = useCreateUserMutation();

  useNotification({
    successMessage: t('auth.create.success.message'),
    isSuccess,
  });

  const onSignUpHandle = () => {
    const { confirm, ...body } = form.getFieldsValue();
    create(body);
  };

  const onFieldsChangeHandle = () => {
    updateValues({
      isErrorForm: form.getFieldsError().some(({ errors }) => errors.length),
    });
  };

  const onClickIsDisplayFormHandle = () => {
    updateValues({ isDisplayForm: !isDisplayForm });
  };

  const handlePlaceRadioChange = (event: RadioChangeEvent) => {
    const { value, name = '' } = event.target;

    const fieldsData: Record<typeof name, string[]> = {
      is_employed: ['fieldWorkplaceDisabled', 'workplace'],
      is_studying: ['fieldStudyPlaceDisabled', 'studyplace'],
    };

    const [disabledField, fieldName] = fieldsData[name];

    updateValues({ [disabledField]: !value });
    if (!value) form.setFieldsValue({ [fieldName]: undefined });
  };

  useEffect(() => {
    if (isSuccess) {
      updateValues({ isVisibleResendBtn: true, isDisplayForm: !isDisplayForm });
    }
  }, [isSuccess]);

  return (
    <CardWrapper>
      <Form
        css={formWrapperStyles}
        name="sign-up"
        form={form}
        onFinish={onSignUpHandle}
        onFieldsChange={onFieldsChangeHandle}
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: 20,
        }}
      >
        {isDisplayForm ? (
          <Flex
            vertical
            css={[
              formThirdWrapperStyles,
              css`
                @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
                  (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
                  gap: 15px;
                }
              `,
            ]}
            style={{
              position: 'relative',
            }}
          >
            <InputField
              placeholder={t('form.email.placeholder')}
              name="email"
              rules={[{ required: true, message: '' }]}
              form={form}
              errorMessage={t('form.email.required.error')}
            />

            <InputField
              placeholder={t('form.full.name.placeholder')}
              name="full_name"
              rules={[{ required: true, message: '' }]}
              form={form}
              errorMessage={t('form.full.name.required.error')}
            />

            <InputField
              placeholder={t('form.age.placeholder')}
              name="age"
              rules={[
                { required: true, message: '' },
                { pattern: new RegExp(/^\d+$/), message: '' },
              ]}
              form={form}
              errorMessage={t('form.age.error')}
            />

            <Flex justify={'space-between'} css={radioStyles}>
              {/*TODO: Реализовать Radio согласно макету*/}
              <Form.Item
                label={t('form.gender.label')}
                layout="vertical"
                name="gender"
                rules={[{ required: true, message: '' }]}
              >
                <Radio.Group>
                  <Radio value={'male'}>{t('form.gender.male')}</Radio>
                  <Radio value={'female'}>{t('form.gender.female')}</Radio>
                </Radio.Group>
              </Form.Item>

              <Form.Item
                label={t('form.working.label')}
                layout="vertical"
                name="is_employed"
              >
                <Radio.Group
                  onChange={handlePlaceRadioChange}
                  name="is_employed"
                >
                  <Radio value={true}>{t('form.yes')}</Radio>
                  <Radio value={false}>{t('form.no')}</Radio>
                </Radio.Group>
              </Form.Item>

              <Form.Item
                label={t('form.study.label')}
                layout="vertical"
                name="is_studying"
              >
                <Radio.Group
                  onChange={handlePlaceRadioChange}
                  name="is_studying"
                >
                  <Radio value={true}>{t('form.yes')}</Radio>
                  <Radio value={false}>{t('form.no')}</Radio>
                </Radio.Group>
              </Form.Item>
            </Flex>

            <InputField
              disabled={fieldWorkplaceDisabled}
              placeholder={t('form.workplace.placeholder')}
              name="workplace"
            />

            <InputField
              disabled={fieldStudyPlaceDisabled}
              placeholder={t('form.study.place.placeholder')}
              name="studyplace"
            />

            <InputPasswordField
              name="password"
              placeholder={t('form.password.placeholder')}
              rules={[
                {
                  required: true,
                  message: '',
                  min: 8,
                  max: 40,
                },
              ]}
              form={form}
              errorMessage={t('form.password.error')}
            />

            <InputPasswordField
              form={form}
              name="confirm"
              errorMessage={t('form.password.confirm.error')}
              placeholder={t('form.password.confirm.placeholder')}
              rules={[
                {
                  required: true,
                  message: '',
                },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error());
                  },
                }),
              ]}
            />
            <Flex
              vertical
              css={[
                formFourthWrapperStyles,
                css`
                  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
                    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
                    gap: 10px;
                  }
                `,
              ]}
            >
              <RuleCheckbox form={form}>
                <Typography>
                  <Trans
                    i18nKey={t('form.agreement.text')}
                    components={{
                      TextLink: <TextLink href="" />,
                    }}
                  />
                </Typography>
              </RuleCheckbox>
              <DefaultButton
                loading={isLoading}
                disabled={isErrorForm}
                htmlType={'submit'}
              >
                {t('sign.up')}
              </DefaultButton>
            </Flex>
            {isVisibleResendBtn && isDisplayForm && (
              <Button
                onClick={onClickIsDisplayFormHandle}
                shape="circle"
                icon={<MinusSquareOutlined />}
                style={{
                  position: 'absolute',
                  top: -30,
                  right: -30,
                  fontSize: 16,
                }}
              />
            )}
          </Flex>
        ) : (
          <Button
            onClick={onClickIsDisplayFormHandle}
            icon={<FormOutlined />}
            style={{
              width: 'fit-content',
              fontSize: 16,
            }}
          >
            {t('form.edit')}
          </Button>
        )}
        <Flex
          vertical
          style={{
            height: 32,
          }}
        >
          {isVisibleResendBtn && <ResendActivationButton form={form} />}
        </Flex>
      </Form>
    </CardWrapper>
  );
};
