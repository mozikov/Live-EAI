import { ReactNode } from 'react';

import { Card } from 'antd';

import { SerializedStyles } from '@emotion/react';

import { cardWrapperStyles } from './styles.ts';

type CardWrapperProps = {
  children?: ReactNode;
  styles?: SerializedStyles;
};

export const CardWrapper = (props: CardWrapperProps) => {
  const { children, styles } = props;

  return <Card css={[cardWrapperStyles, styles]}>{children}</Card>;
};
