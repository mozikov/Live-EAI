import { Input, Form, FormItemProps, FormInstance, Tooltip } from 'antd';
import { css } from '@emotion/react';

import { useCheckFieldValidation } from '../lib/hooks/useCheckFieldValidation.ts';
import { BREAKPOINTS_VALUES } from '../config/contants.ts';

type InputFieldProps<T> = FormItemProps & {
  placeholder?: string;
  disabled?: boolean;
  errorMessage?: string;
  form?: FormInstance<T>;
};

const inputStyles = css`
  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    height: 50px !important;
  }
`;

export const InputField = <T,>(props: InputFieldProps<T>) => {
  const { placeholder, disabled, errorMessage, form, name, ...otherProps } =
    props;

  const { isFieldError, checkFieldValidation } = useCheckFieldValidation({
    form,
    fieldName: name,
  });

  return (
    <Tooltip placement="right" title={isFieldError ? errorMessage : ''}>
      <Form.Item style={{ margin: 0 }} {...otherProps} name={name}>
        <Input
          onBlur={checkFieldValidation}
          disabled={disabled}
          placeholder={placeholder}
          style={{
            height: 58,
            borderRadius: 16,
          }}
          css={inputStyles}
        />
      </Form.Item>
    </Tooltip>
  );
};
