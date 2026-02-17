import { ReactNode, useState } from 'react';
import { Checkbox, CheckboxProps, Form, FormInstance } from 'antd';
import { css } from '@emotion/react';

import { UserRegistrationDataType } from '~/entities/user';
import { checkboxStyles } from './styles.ts';

type RuleCheckboxProps = {
  form: FormInstance<UserRegistrationDataType>;
  children: ReactNode;
};

export const RuleCheckbox = (props: RuleCheckboxProps) => {
  const { form, children } = props;

  const onChangeIsAgreed: CheckboxProps['onChange'] = e => {
    setIsAgreed(e.target.checked);
  };

  const [isAgreed, setIsAgreed] = useState(false);

  return (
    <Form.Item
      style={{ margin: 0 }}
      name="is_agreed"
      valuePropName="checked"
      rules={[
        {
          type: 'enum',
          enum: [true],
          message: '',
        },
      ]}
      initialValue={isAgreed}
    >
      <Checkbox
        css={[
          checkboxStyles,
          (form.isFieldTouched('is_agreed') && !isAgreed) ||
            (form.getFieldError('is_agreed').length &&
              css`
                .ant-checkbox-inner {
                  border-color: red;
                }
              `),
        ]}
        onChange={onChangeIsAgreed}
      >
        {children}
      </Checkbox>
    </Form.Item>
  );
};
