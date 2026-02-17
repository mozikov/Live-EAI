import { CSSProperties, ReactNode } from 'react';

import { Button, ButtonProps } from 'antd';

import { css } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '../config/contants.ts';

type DefaultButtonProps = ButtonProps & {
  children: ReactNode;
  style?: CSSProperties;
};

const buttonStyles = css`
  @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
    (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
    font-size: 12px !important;
    height: 40px !important;
  }
`;

export const DefaultButton = (props: DefaultButtonProps) => {
  const { children, style, ...otherProps } = props;

  return (
    <Button
      type="primary"
      style={{
        width: 'fit-content',
        padding: '20px 45px',
        gap: 15,
        height: 58,
        borderRadius: 16,
        fontSize: 16,
        fontWeight: 500,
        textTransform: 'uppercase',
        ...style,
      }}
      {...otherProps}
      css={buttonStyles}
    >
      {children}
    </Button>
  );
};
