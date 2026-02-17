import { ReactNode } from 'react';
import { Button, ButtonProps } from 'antd';

import { SerializedStyles } from '@emotion/react';

import { COLORS_VALUES } from '../config/contants.ts';

type TextButtonProps = ButtonProps & {
  children: ReactNode;
  css?: SerializedStyles;
};

export const TextButton = (props: TextButtonProps) => {
  const { children, css, ...otherProps } = props;

  return (
    <Button
      type="text"
      color={'primary'}
      style={{
        width: 'fit-content',
        fontSize: 23,
        fontWeight: 500,
        color: COLORS_VALUES.PRIMARY,
        textTransform: 'uppercase',
      }}
      css={css}
      {...otherProps}
    >
      {children}
    </Button>
  );
};
