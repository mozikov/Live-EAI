import { CSSProperties, ReactNode } from 'react';
import { useTranslation } from 'react-i18next';

import { Flex, Modal, Typography } from 'antd';
import { css, SerializedStyles } from '@emotion/react';

import { BREAKPOINTS_VALUES } from '~/shared/config';

import { DefaultButton } from './DefaultButton.tsx';

type BasedModalProps = {
  title: string;
  content: ReactNode;
  isOpenModal: boolean;
  onClickOkHandle: () => void;
  style?: CSSProperties;
  width?: string | number;
  cssStyle?: SerializedStyles;
  footerContent?: ReactNode;
};

export const BasedModal = (props: BasedModalProps) => {
  const {
    content,
    isOpenModal,
    onClickOkHandle,
    title,
    style,
    width = 'fit-content',
    cssStyle,
    footerContent,
  } = props;

  const { t } = useTranslation('common');

  return (
    <Modal
      destroyOnClose
      style={style}
      onOk={onClickOkHandle}
      onCancel={onClickOkHandle}
      open={isOpenModal}
      width={width}
      footer={null}
      css={[
        css`
          .ant-modal-content {
            padding: 42px;
            border-radius: 16px;
          }

          .ant-modal-close-x {
            // TODO: Сделать согласно макету
            font-size: 30px;
          }
        `,
        cssStyle,
      ]}
    >
      <Flex
        vertical
        align={'center'}
        css={css`
          gap: 48px;
          @media (max-width: ${BREAKPOINTS_VALUES.MAX_DESKTOP_WIDTH}px),
            (max-height: ${BREAKPOINTS_VALUES.MAX_DESKTOP_HEIGHT}px) {
            gap: 10px;
          }
        `}
      >
        <Typography.Title
          style={{
            fontSize: 36,
            margin: 0,
          }}
        >
          {title}
        </Typography.Title>
        {content}
        {footerContent ? (
          footerContent
        ) : (
          <Flex
            justify={'flex-end'}
            style={{
              width: '100%',
            }}
          >
            <DefaultButton type={'primary'} onClick={onClickOkHandle}>
              {t('button.modal.ok')}
            </DefaultButton>
          </Flex>
        )}
      </Flex>
    </Modal>
  );
};
