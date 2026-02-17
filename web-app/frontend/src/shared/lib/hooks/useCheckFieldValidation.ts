import { useState } from 'react';
import { FormInstance } from 'antd';

import { ValidateErrorEntityType } from '../../model/types.ts';

export type UseCheckFieldValidationArgs<T> = {
  form?: FormInstance<T>;
  fieldName: string;
};

export const useCheckFieldValidation = <T>(
  args: UseCheckFieldValidationArgs<T>,
) => {
  const { form, fieldName } = args;

  const [isFieldError, setIsFieldError] = useState(false);

  const checkFieldValidation = async () => {
    try {
      await form?.validateFields([fieldName]);
      setIsFieldError(false);
    } catch (error) {
      const errorInfo = error as ValidateErrorEntityType<typeof form>;

      const passwordError = !!errorInfo?.errorFields?.find(({ name }) => {
        const [field] = name;
        return field === fieldName;
      })?.errors?.length;
      setIsFieldError(passwordError);
    }
  };

  return {
    checkFieldValidation,
    isFieldError,
  };
};
