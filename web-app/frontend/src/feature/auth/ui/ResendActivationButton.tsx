import { useEffect, useState } from 'react';
import { Trans, useTranslation } from 'react-i18next';

import { Button, Flex, FormInstance, Tooltip, Typography } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';
import {
  useResendActivationMutation,
  UserRegistrationDataType,
} from '~/entities/user';

import { COLORS_VALUES } from '~/shared/config';

type ResendActivationButtonProps = {
  form: FormInstance<UserRegistrationDataType>;
};

export const ResendActivationButton = (props: ResendActivationButtonProps) => {
  const { form } = props;

  const { t } = useTranslation('auth');

  const [resendActivation, { isLoading: isLoadingResendActivation }] =
    useResendActivationMutation();

  const [seconds, setSeconds] = useState(60);
  const [timerActive, setTimerActive] = useState(false);

  const onClickResendActivation = () => {
    setTimerActive(true);
    resendActivation({
      email: form.getFieldValue('email'),
    });
  };

  useEffect(() => {
    if (seconds > 0 && timerActive) {
      setTimeout(setSeconds, 1000, seconds - 1);
    } else {
      setTimerActive(false);
      setSeconds(60);
    }
  }, [seconds, timerActive]);

  return (
    <Flex
      style={{
        width: '100%',
      }}
      align={'center'}
    >
      <Tooltip title={t('from.resend.activation.text')}>
        <Button
          disabled={timerActive}
          onClick={onClickResendActivation}
          color="primary"
          loading={isLoadingResendActivation}
          icon={<ReloadOutlined />}
          style={{
            marginRight: 20,
          }}
        />
      </Tooltip>
      {timerActive && (
        <Typography
          style={{
            fontSize: 16,
          }}
        >
          <Trans
            i18nKey={t('form.resend.info.text')}
            components={{
              Text: (
                <Typography.Text
                  style={{
                    color: COLORS_VALUES.PRIMARY,
                    fontSize: 16,
                  }}
                >
                  {seconds}
                </Typography.Text>
              ),
            }}
          />
        </Typography>
      )}
    </Flex>
  );
};
