import { useState } from 'react';
import { Trans, useTranslation } from 'react-i18next';
import { useSelector } from 'react-redux';

import { Flex, Typography } from 'antd';

import {
  GameCard,
  GameCardSkeleton,
  useGetGamesQuery,
  getGameInfo,
} from '~/entities/game';

import { DefaultButton, BasedModal } from '~/shared/ui';

export const GameListPage = () => {
  const { t, i18n } = useTranslation('games');

  const gameInfo = useSelector(getGameInfo);

  const { data: games } = useGetGamesQuery(i18n.language);

  const [isModalOpen, setIsModalOpen] = useState(false);

  const toggleModalHandle = () => setIsModalOpen(prev => !prev);

  return (
    <Flex gap={48} vertical align="center">
      <Flex gap={20} wrap="wrap" justify="center">
        {games?.length ? (
          games.map(game => (
            <GameCard key={game.id} currentGame={game} gameInfo={gameInfo} />
          ))
        ) : (
          <>
            {[...Array(2)].map((_, index) => (
              <GameCardSkeleton key={index} />
            ))}
          </>
        )}
      </Flex>

      <DefaultButton
        type={'default'}
        style={{
          background: 'none',
        }}
        onClick={toggleModalHandle}
      >
        {t('button.about.title')}
      </DefaultButton>

      <BasedModal
        width={700}
        title={t('about.experiment.title')}
        content={
          <Typography>
            <Trans
              i18nKey={t('about.experiment.description')}
              components={{
                Paragraph: (
                  <Typography.Paragraph
                    style={{
                      fontSize: 16,
                    }}
                  />
                ),
              }}
            />
          </Typography>
        }
        isOpenModal={isModalOpen}
        onClickOkHandle={toggleModalHandle}
      />
    </Flex>
  );
};
