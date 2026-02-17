import { useDispatch, useSelector } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { useLocation, useNavigate } from 'react-router-dom';

import { Flex, Typography } from 'antd';
// import { Button } from 'antd';
// import { BugOutlined } from '@ant-design/icons';

import { RoutePath } from '~/app/routers/routeConfig.tsx';
import { ChangeLanguageButton } from '~/feature/user';
import { getIsAuth, userActions, UserInfo } from '~/entities/user';
import { getGameInfo } from '~/entities/game';
import { nunitoFontStyle } from '~/shared/fonts';

import { headerInfoStyle, headerTitleStyles } from './styles.ts';

export const Header = () => {
  const { t } = useTranslation('common');
  const location = useLocation();
  const navigate = useNavigate();

  const dispatch = useDispatch();

  const { current } = useSelector(getGameInfo);
  const isAuth = useSelector(getIsAuth);

  const onClickLogoutHandle = () => dispatch(userActions.logout());

  const isVisibleLanguageButton = ![`${RoutePath.GAMES}/`].some(path =>
    location.pathname.includes(path),
  );

  // const onClickGoToDebug = () => navigate(RoutePath.DEBUG, { replace: true });
  const onClickGoToGames = () => navigate(RoutePath.GAMES, { replace: true });

  return (
    <header
      css={nunitoFontStyle}
      style={{
        marginTop: 32,
        position: 'relative',
        display: 'flex',
        placeContent: 'center',
      }}
    >
      <Typography
        css={headerTitleStyles(current?.name)}
        onClick={onClickGoToGames}
        style={{
          cursor: 'pointer',
        }}
      >
        {current?.title ?? t('title')}
      </Typography>
      <Flex
        css={headerInfoStyle}
        align="center"
        justify="space-between"
        style={{
          right: 50,
        }}
      >
        {isVisibleLanguageButton && <ChangeLanguageButton />}
        <UserInfo isAuth={isAuth} onClickLogoutHandle={onClickLogoutHandle} />

        {/* TODO: Скрываем кнопку с дебаг панелью */}
        {/*<Flex css={{ width: 80 }} align={'center'} justify={'space-between'}>*/}
        {/*  <Button*/}
        {/*    type="primary"*/}
        {/*    shape="circle"*/}
        {/*    icon={<BugOutlined />}*/}
        {/*    onClick={onClickGoToDebug}*/}
        {/*  />*/}
        {/*  <UserInfo isAuth={isAuth} onClickLogoutHandle={onClickLogoutHandle} />*/}
        {/*</Flex>*/}
      </Flex>
    </header>
  );
};
