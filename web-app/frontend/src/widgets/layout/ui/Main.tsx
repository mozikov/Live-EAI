import { ReactNode } from 'react';
import { useSelector } from 'react-redux';

import { getGameInfo } from '~/entities/game';

import { mainWrapperStyles } from './styles.ts';

type MainProps = {
  children: ReactNode;
};

export const Main = (props: MainProps) => {
  const { children } = props;

  const { current } = useSelector(getGameInfo);

  return <main css={mainWrapperStyles(current?.name)}>{children}</main>;
};
