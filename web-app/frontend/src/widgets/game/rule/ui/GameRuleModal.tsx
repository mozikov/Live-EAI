import { Flex, Typography } from 'antd';
import { useTranslation } from 'react-i18next';

import { GAME_THEME_VIEW, GameType } from '~/entities/game';
import { BasedModal } from '~/shared/ui';

import { ruleModalStyles } from '../styles.ts';

type GameRuleModalProps = {
  currentGame: GameType | null;
  isOpenModal: boolean;
  toggleModalHandle: () => void;
};

export const GameRuleModal = (props: GameRuleModalProps) => {
  const { t } = useTranslation('games');

  const { currentGame, isOpenModal, toggleModalHandle } = props;

  return (
    <BasedModal
      title={t('game.rules.title')}
      onClickOkHandle={toggleModalHandle}
      cssStyle={ruleModalStyles}
      content={
        <Flex>
          <img
            src={
              currentGame?.name
                ? GAME_THEME_VIEW[currentGame.name].rulesImage
                : GAME_THEME_VIEW.default.rulesImage
            }
            alt={currentGame?.name}
            style={{
              marginRight: 32,
            }}
          />
          <Typography
            style={{
              width: 600,
            }}
            className="modal-text-rule"
          >
            <Typography.Text
              style={{
                fontSize: 16,
              }}
            >
              <div
                dangerouslySetInnerHTML={{
                  __html: currentGame?.description || '',
                }}
              ></div>
            </Typography.Text>
          </Typography>
        </Flex>
      }
      isOpenModal={isOpenModal}
    />
  );
};
