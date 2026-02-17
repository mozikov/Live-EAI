import { Typography } from 'antd';
import { CSSProperties, ReactNode } from 'react';

import { SerializedStyles } from '@emotion/react';

type TitleProps = {
  children: ReactNode;
  style?: CSSProperties;
  cssStyles?: SerializedStyles;
};

export const Title = (props: TitleProps) => {
  const { children, style, cssStyles } = props;

  return (
    <Typography.Title
      style={{
        margin: 0,
        fontSize: 35,
        ...style,
      }}
      css={cssStyles}
    >
      {children}
    </Typography.Title>
  );
};
