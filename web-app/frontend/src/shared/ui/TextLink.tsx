import { Typography } from 'antd';
import { ReactNode } from 'react';

import { COLORS_VALUES } from '../config/contants.ts';

type TextLinkProps = {
  underline?: boolean;
  href: string;
  children?: ReactNode;
};

export const TextLink = (props: TextLinkProps) => {
  const { children, underline = true, href } = props;

  return (
    <Typography.Link
      href={href}
      target="_blank"
      underline={underline}
      style={{
        color: COLORS_VALUES.PRIMARY,
        fontSize: 16,
      }}
    >
      {children}
    </Typography.Link>
  );
};
