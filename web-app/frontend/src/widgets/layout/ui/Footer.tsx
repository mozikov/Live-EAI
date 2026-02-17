import { useTranslation } from 'react-i18next';

import { Flex, Typography } from 'antd';
import { css } from '@emotion/react';

import airiBrand from '~/shared/assets/airi-brand.svg';

import { COLORS_VALUES } from '~/shared/config';

export const Footer = () => {
  const { t } = useTranslation('common');

  return (
    <Flex
      vertical
      style={{
        minHeight: 265,
        width: '100%',
        alignItems: 'center',
        placeContent: 'center',
        background: COLORS_VALUES.LIGHT_BEIGE,
      }}
    >
      <img
        src={airiBrand}
        alt="airi-brand"
        height={42}
        css={css`
          margin-bottom: 26px;
        `}
      />
      <Flex
        gap={18}
        vertical
        style={{ width: 480, textAlign: 'center', placeContent: 'center' }}
      >
        <Typography>{t('footer')}</Typography>
        <Typography
          css={css`
            color: ${COLORS_VALUES.SECOND_TEXT};
          `}
        >
          {t('footer.license')}
        </Typography>
      </Flex>
    </Flex>
  );
};
