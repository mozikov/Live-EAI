import { useTranslation } from 'react-i18next';

import { Typography } from 'antd';

import { BasedModal } from '~/shared/ui';

type GameErrorModalProps = {
  errorMessage: string | null | undefined;
  isOpenModal: boolean;
  onClickOkHandle: () => void;
};

export const GameErrorModal = (props: GameErrorModalProps) => {
  const { t } = useTranslation('games');

  const { errorMessage, isOpenModal, onClickOkHandle } = props;

  return (
    <BasedModal
      title={t('common:default.error.message')}
      content={
        <Typography.Text
          style={{
            fontSize: 16,
          }}
        >
          {errorMessage ?? t('game.error.default.text')}
        </Typography.Text>
      }
      onClickOkHandle={onClickOkHandle}
      isOpenModal={isOpenModal}
    />
  );
};
