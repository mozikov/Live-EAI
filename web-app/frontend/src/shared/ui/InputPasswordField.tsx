import { Input, Form, FormItemProps, FormInstance, Tooltip } from 'antd';
import { css } from '@emotion/react';

import { useCheckFieldValidation } from '../lib/hooks/useCheckFieldValidation.ts';
import { BREAKPOINTS_VALUES } from '../config/contants.ts';

type InputPasswordFieldProps<T> = FormItemProps & {
  placeholder?: string;
  errorMessage?: string;
  form: FormInstance<T>;
};

const inputStyles = css`
  font-size: 16px;
  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    height: 50px !important;
  }
`;

export const InputPasswordField = <T,>(props: InputPasswordFieldProps<T>) => {
  const { placeholder, errorMessage, form, name, ...otherProps } = props;

  const { isFieldError, checkFieldValidation } = useCheckFieldValidation({
    form,
    fieldName: name,
  });

  return (
    <Tooltip placement="right" title={isFieldError ? errorMessage : ''}>
      <Form.Item style={{ margin: 0 }} {...otherProps} name={name}>
        <Input.Password
          onBlur={checkFieldValidation}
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
