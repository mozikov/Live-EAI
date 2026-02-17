import { useTranslation } from 'react-i18next';
import { useState } from 'react';

import { Flex, Spin, Typography } from 'antd';
import { LoadingOutlined } from '@ant-design/icons';
import { css } from '@emotion/react';

import { AnimatePresence } from 'framer-motion';

import {
  GAME_THEME_VIEW,
  GameMessageType,
  GameNameEnum,
  GameStateEnum,
  GameType,
  PlayerMoveDataType,
  StrategyEnum,
  EmotionEnum,
  KuhnPokerActionEnum,
  KuhnPokerMoveDataType,
  LiarsDiceActionEnum,
  LiarsDiceMoveDataType,
  UltimatumMoveDataType,
  UltimatumPhaseEnum,
} from '~/entities/game';

import { COLORS_VALUES } from '~/shared/config';
import { Title, TextButton, DefaultButton } from '~/shared/ui';

import { GameMotion } from './GameMotion.tsx';
import { KuhnPokerTable, KuhnPokerActions } from '../../kuhn-poker';
import { LiarsDiceTable, LiarsDiceActions } from '../../liars-dice';
import { UltimatumTable, UltimatumActions } from '../../ultimatum';
import { SAMModal } from './SAMModal/SAMModal';

import {
  firstPlayerCardStyles,
  gameTextStyles,
  imageStyles,
  loadingTextStyles,
} from '../styles.ts';

type CurrentPlayerProps = {
  onShowModalHandle: () => void;
  onClickStrategyHandle: (data: PlayerMoveDataType) => void;
  currentMessage?: GameMessageType;
  currentGame: GameType | null;
  isErrorModalOpen: boolean;
};
export const CurrentPlayer = (props: CurrentPlayerProps) => {
  const {
    onShowModalHandle,
    onClickStrategyHandle,
    isErrorModalOpen,
    currentMessage,
    currentGame,
  } = props;

  const { t } = useTranslation('games');

  const [selectedStrategy, setSelectedStrategy] = useState<StrategyEnum | null>(null);
  const [isSamModalOpen, setIsSamModalOpen] = useState(false);

  const handleStrategySelect = (strategy: StrategyEnum) => () => {
    if (isErrorModalOpen) return;
    setSelectedStrategy(strategy);
    setIsSamModalOpen(true);
  };

  const handleSamSubmit = (emotion: EmotionEnum) => {
    if (selectedStrategy) {
      onClickStrategyHandle({ strategy: selectedStrategy, emotion });
    }
  };

  const handleKuhnPokerAction = (action: KuhnPokerActionEnum) => () =>
    onClickStrategyHandle({ action } as PlayerMoveDataType);

  const handleLiarsDiceBid = (quantity: number, faceValue: number) =>
    onClickStrategyHandle({
      action_type: LiarsDiceActionEnum.Bid,
      quantity,
      face_value: faceValue,
    } as PlayerMoveDataType);

  const handleLiarsDiceChallenge = () =>
    onClickStrategyHandle({
      action_type: LiarsDiceActionEnum.Challenge,
    } as PlayerMoveDataType);

  const handleUltimatumPropose = (amountToKeep: number, amountToGive: number) =>
    onClickStrategyHandle({
      amount_to_keep: amountToKeep,
      amount_to_give: amountToGive,
    } as PlayerMoveDataType);

  const handleUltimatumRespond = (agree: boolean) =>
    onClickStrategyHandle({
      agree,
    } as PlayerMoveDataType);

  const isKuhnPoker = currentGame?.name === GameNameEnum.kuhn_poker;
  const isLiarsDice = currentGame?.name === GameNameEnum.liars_dice;
  const isUltimatum = currentGame?.name === GameNameEnum.ultimatum;
  const isSequentialGame = isKuhnPoker || isLiarsDice || isUltimatum;

  // Extract Kuhn Poker specific data from message content
  const kuhnPokerData = isKuhnPoker && currentMessage?.type === GameStateEnum.Move
    ? (currentMessage.content as KuhnPokerMoveDataType)
    : null;

  // Extract Liar's Dice specific data from message content
  const liarsDiceData = isLiarsDice && currentMessage?.type === GameStateEnum.Move
    ? (currentMessage.content as LiarsDiceMoveDataType)
    : null;

  // Extract Ultimatum specific data from message content
  const ultimatumData = isUltimatum && currentMessage?.type === GameStateEnum.Move
    ? (currentMessage.content as UltimatumMoveDataType)
    : null;

  const availableActions = kuhnPokerData?.available_actions || [];
  const liarsDiceActions = liarsDiceData?.available_actions || [];
  const isUltimatumPlayerTurn = ultimatumData && (
    (ultimatumData.is_proposer && ultimatumData.phase === UltimatumPhaseEnum.Proposal) ||
    (!ultimatumData.is_proposer && ultimatumData.phase === UltimatumPhaseEnum.Response)
  );

  return (
    <Flex
      vertical
      css={firstPlayerCardStyles(currentMessage?.type === GameStateEnum.Move)}
    >
      <Flex justify="space-between" align="baseline">
        <Title
          cssStyles={css`
            color: ${currentMessage?.type !== GameStateEnum.Move
              ? COLORS_VALUES.LIGHT_GRAY
              : 'none'} !important;
            transition: color 0.5s ease-in-out;
          `}
        >
          {currentGame?.name
            ? t(`game.${currentGame.name}.first.player`)
            : t('game.first.player.title')}
        </Title>
        <TextButton onClick={onShowModalHandle}>
          {t('game.rules.button.title')}
        </TextButton>
      </Flex>
      {/* Hide player image for sequential games to make room for the table */}
      {!isSequentialGame && (
        <img
          src={
            currentGame?.name
              ? GAME_THEME_VIEW[currentGame.name].firstPlayerImage
              : GAME_THEME_VIEW.default.firstPlayerImage
          }
          alt="first-player"
          css={imageStyles}
        />
      )}
      <AnimatePresence mode="wait">
        {(() => {
          switch (currentMessage?.type) {
            case GameStateEnum.Move:
              return (
                <GameMotion motionKey="move">
                  <Flex vertical gap={20}>
                    <Title cssStyles={gameTextStyles}>
                      {t('game.move.title')}
                    </Title>

                    {isKuhnPoker ? (
                      <Flex vertical gap={24} style={{ width: '100%' }} align="center">
                        {/* Kuhn Poker Table */}
                        {kuhnPokerData && (
                          <KuhnPokerTable
                            playerCard={kuhnPokerData.card}
                            pot={kuhnPokerData.pot}
                            playerBet={kuhnPokerData.player_bet}
                            opponentBet={kuhnPokerData.opponent_bet}
                          />
                        )}

                        {/* Kuhn Poker action buttons */}
                        <KuhnPokerActions
                          availableActions={availableActions}
                          onAction={(action) => handleKuhnPokerAction(action)()}
                          disabled={isErrorModalOpen}
                        />
                      </Flex>
                    ) : isLiarsDice ? (
                      <Flex vertical gap={24} style={{ width: '100%' }} align="center">
                        {/* Liar's Dice Table */}
                        {liarsDiceData && (
                          <LiarsDiceTable
                            playerDice={liarsDiceData.player_dice}
                            opponentDiceCount={liarsDiceData.opponent_dice_count}
                            currentBid={liarsDiceData.current_bid}
                            bidder={liarsDiceData.bidder}
                            isPlayerA={liarsDiceData.user_position === 'player_a'}
                          />
                        )}

                        {/* Liar's Dice action buttons */}
                        {liarsDiceData && (
                          <LiarsDiceActions
                            availableActions={liarsDiceActions}
                            currentBid={liarsDiceData.current_bid}
                            totalDice={liarsDiceData.total_dice}
                            onBid={handleLiarsDiceBid}
                            onChallenge={handleLiarsDiceChallenge}
                            disabled={isErrorModalOpen}
                          />
                        )}
                      </Flex>
                    ) : isUltimatum ? (
                      <Flex vertical gap={24} style={{ width: '100%' }} align="center">
                        {/* Ultimatum Table */}
                        {ultimatumData && (
                          <UltimatumTable
                            totalSum={ultimatumData.total_sum}
                            proposerKeeps={ultimatumData.proposer_keeps}
                            responderGets={ultimatumData.responder_gets}
                            isProposer={ultimatumData.is_proposer}
                            phase={ultimatumData.phase}
                          />
                        )}

                        {/* Ultimatum action buttons */}
                        {ultimatumData && isUltimatumPlayerTurn && (
                          <UltimatumActions
                            isProposer={ultimatumData.is_proposer}
                            totalSum={ultimatumData.total_sum}
                            onPropose={handleUltimatumPropose}
                            onRespond={handleUltimatumRespond}
                            disabled={isErrorModalOpen}
                          />
                        )}
                      </Flex>
                    ) : (
                      <Flex style={{ width: '100%' }}>
                        <DefaultButton
                          disabled={isErrorModalOpen}
                          onClick={handleStrategySelect(StrategyEnum.Cooperate)}
                          style={{ marginRight: 24 }}
                        >
                          {t(`game.${currentGame?.name || 'prisoners_dilemma'}.move.cooperate`)}
                        </DefaultButton>
                        <DefaultButton
                          onClick={handleStrategySelect(StrategyEnum.Defect)}
                          disabled={isErrorModalOpen}
                        >
                          {t(`game.${currentGame?.name || 'prisoners_dilemma'}.move.defect`)}
                        </DefaultButton>
                      </Flex>
                    )}
                  </Flex>
                </GameMotion>
              );
            case GameStateEnum.Wait:
            case GameStateEnum.WaitPlayers:
              return (
                <GameMotion motionKey="wait">
                  <Flex align="center">
                    <Spin
                      indicator={<LoadingOutlined spin />}
                      style={{ marginRight: 10 }}
                    />
                    <Typography.Text css={loadingTextStyles}>
                      {t(`game.${currentMessage.type}.text`)}
                    </Typography.Text>
                  </Flex>
                </GameMotion>
              );
            default:
              return null;
          }
        })()}
      </AnimatePresence>

      <SAMModal
        open={isSamModalOpen}
        strategy={selectedStrategy}
        onClose={() => setIsSamModalOpen(false)}
        onSubmit={handleSamSubmit}
      />
    </Flex>
  );
};
