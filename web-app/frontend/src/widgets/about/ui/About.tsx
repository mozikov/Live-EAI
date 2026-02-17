import { Trans, useTranslation } from 'react-i18next';

import { Card, Flex, Typography } from 'antd';

// import { TextLink } from '~/shared/ui/TextLink.tsx';

import { cardStyles, paragraphTextStyles, titleStyles } from './styles.ts';

export const About = () => {
  const { t } = useTranslation(['auth', 'games']);

  return (
    <Card
      bordered={false}
      style={{ borderRadius: 16, marginRight: 32 }}
      css={cardStyles}
    >
      <Flex gap={10} vertical>
        <Typography.Title css={titleStyles}>
          {t('about.title')}
        </Typography.Title>
        <Typography>
          <Trans
            i18nKey={t('games:about.experiment.description')}
            components={{
              Paragraph: <Typography.Paragraph css={paragraphTextStyles} />,
            }}
          />
        </Typography>
        {/* TODO: Временно скрыть */}
        {/*<TextLink underline={false} href="admin@example.com">*/}
        {/*  admin@example.com*/}
        {/*</TextLink>*/}
      </Flex>
    </Card>
  );
};
