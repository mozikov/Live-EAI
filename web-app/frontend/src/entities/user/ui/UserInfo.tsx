import { useTranslation } from 'react-i18next';
import { Avatar, Dropdown, Typography } from 'antd';
import { UserOutlined } from '@ant-design/icons';

import { COLORS_VALUES } from '~/shared/config';

type UserInfoProps = {
  isAuth?: boolean;
  onClickLogoutHandle: () => void;
};

export const UserInfo = (props: UserInfoProps) => {
  const { isAuth, onClickLogoutHandle } = props;

  const { t } = useTranslation('common');

  if (!isAuth) return null;

  const menuDropdown = {
    items: [
      {
        key: '1',
        label: (
          <Typography
            style={{
              fontSize: 16,
            }}
            onClick={onClickLogoutHandle}
          >
            {t('logout')}
          </Typography>
        ),
      },
    ],
  };

  return (
    <Dropdown menu={menuDropdown}>
      <Avatar
        style={{
          backgroundColor: COLORS_VALUES.PRIMARY,
          cursor: 'pointer',
        }}
        icon={<UserOutlined />}
      />
    </Dropdown>
  );
};
