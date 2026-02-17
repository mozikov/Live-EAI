import { useEffect } from 'react';
import { notification } from 'antd';

type UseNotificationArgs = {
  successMessage?: string;
  errorMessage?: string;
  isError?: boolean;
  isSuccess?: boolean;
};

export const useNotification = (args: UseNotificationArgs) => {
  const { successMessage, errorMessage, isSuccess, isError } = args;

  useEffect(() => {
    if (isSuccess) {
      notification.success({
        message: successMessage,
      });
    }

    if (isError) {
      notification.error({
        message: errorMessage,
      });
    }
  }, [isSuccess, isError, successMessage, errorMessage]);
};
