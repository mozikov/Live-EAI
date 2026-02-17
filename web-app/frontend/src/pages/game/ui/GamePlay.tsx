import { useCallback, useEffect, useRef, useState } from 'react';

import { useDispatch, useSelector } from 'react-redux';

import { useSearchParams } from 'react-router-dom';

import { Flex } from 'antd';

import { RoutePath } from '~/app/routers/routeConfig.tsx';

import { CircleRound, CurrentPlayer, SecondPlayer } from '~/feature/game';
import {
  GameDisplay,
  GameErrorModal,
  GameRuleModal,
  EmotionModal,
} from '~/widgets/game';
import { getGameInfo, gameActions, PlayerMoveDataType } from '~/entities/game';

import { usePreserveQueryParamsNavigate } from '~/shared/lib';
import { QueryParamEnum } from '~/shared/config';

import { BASE_API_URL, TOKEN_AUTH_LOCALSTORAGE_KEY } from '~/shared/config/contants.ts';

import { useGameWebsocket } from '../lib/useGameWebsocket.ts';

import { gameWrapperStyles } from '../styles.ts';

type GamePlayProps = {
  sessionToken: string;
};

export const GamePlay = (props: GamePlayProps) => {
  const { sessionToken } = props;

  const dispatch = useDispatch();
  const [searchParams] = useSearchParams();

  const navigate = usePreserveQueryParamsNavigate();
  const isEmotionRule = searchParams.get(QueryParamEnum.isEmotion) === 'true';

  const { current } = useSelector(getGameInfo);

  const [isModalRulesOpen, setIsModalRulesOpen] = useState(true);
  const [isModalEmotion, setIsModalEmotion] = useState(false);
  const [isShowEmotionModal, setIsShowEmotionModal] = useState(false);

  const {
    resetTimer,
    sendJsonMessage,
    currentMessage,
    isErrorModalOpen,
    currentMove,
    errorMessage,
    roundResult,
    totalResult,
    currentEmotion,
  } = useGameWebsocket({ sessionToken, isPauseTimer: isModalEmotion });

  // =======================
// Webcam recorder + presigned PUT
// =======================
const webcamVideoRef = useRef<HTMLVideoElement | null>(null);
const webcamStreamRef = useRef<MediaStream | null>(null);
const mediaRecorderRef = useRef<MediaRecorder | null>(null);
const chunksRef = useRef<BlobPart[]>([]);
const uploadSessionRef = useRef<string | null>(null);
const alreadyStoppedRef = useRef(false);

const [isWebcamRecording, setIsWebcamRecording] = useState(false);

const startWebcamRecording = async () => {
  try {
    if (isWebcamRecording) return;
    if (!navigator.mediaDevices?.getUserMedia) return;
    // @ts-ignore
    if (typeof MediaRecorder === 'undefined') return;

    const stream = await navigator.mediaDevices.getUserMedia({
      video: true,
      audio: false, // если нужен микрофон: true
    });

    webcamStreamRef.current = stream;

    if (webcamVideoRef.current) {
      webcamVideoRef.current.srcObject = stream;
      try { await webcamVideoRef.current.play(); } catch {}
    }

    chunksRef.current = [];
    const recorder = new MediaRecorder(stream);

    recorder.ondataavailable = (e: BlobEvent) => {
      if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
    };

    recorder.onstop = async () => {
      // выключаем камеру
      try { webcamStreamRef.current?.getTracks().forEach(t => t.stop()); } catch {}
      webcamStreamRef.current = null;
      if (webcamVideoRef.current) webcamVideoRef.current.srcObject = null;

      const sid = uploadSessionRef.current;
      uploadSessionRef.current = null;
      if (!sid) return;

      try {
        // 1) presign от бэка
        const token = localStorage.getItem(TOKEN_AUTH_LOCALSTORAGE_KEY);
        const presignResp = await fetch(`${BASE_API_URL}uploads/presign`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({ session_id: sid }),
        });
        if (!presignResp.ok) throw new Error(`presign failed: ${presignResp.status}`);
        const { url } = (await presignResp.json()) as { url: string };
        if (!url) throw new Error('presign: no url');

        // 2) PUT в MinIO
        const blob = new Blob(chunksRef.current, { type: 'video/webm' });
        const putResp = await fetch(url, {
          method: 'PUT',
          headers: { 'Content-Type': 'video/webm' },
          body: blob,
        });
        if (!putResp.ok) throw new Error(`PUT failed: ${putResp.status}`);
      } catch (e) {
        console.error('Webcam upload error:', e);
      }
    };

    mediaRecorderRef.current = recorder;
    recorder.start();
    setIsWebcamRecording(true);
  } catch (e) {
    console.error('Webcam start error:', e);
    try { webcamStreamRef.current?.getTracks().forEach(t => t.stop()); } catch {}
    webcamStreamRef.current = null;
    if (webcamVideoRef.current) webcamVideoRef.current.srcObject = null;
    setIsWebcamRecording(false);
  }
};

const stopWebcamNoUpload = useCallback(() => {
  uploadSessionRef.current = null;
  setIsWebcamRecording(false);

  try {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
  } catch {}

  try {
    webcamStreamRef.current?.getTracks().forEach(t => t.stop());
  } catch {}
  webcamStreamRef.current = null;

  if (webcamVideoRef.current) {
    webcamVideoRef.current.srcObject = null;
  }
}, []);


const stopWebcamAndUpload = (sid: string) => {
  if (!mediaRecorderRef.current) return stopWebcamNoUpload();
  if (mediaRecorderRef.current.state === 'inactive') return stopWebcamNoUpload();

  uploadSessionRef.current = sid;
  setIsWebcamRecording(false);
  mediaRecorderRef.current.stop(); // upload пойдёт в onstop
};


  const toggleRuleModalHandle = () => {
    if (isModalRulesOpen) {
      startWebcamRecording();
    }

    setIsModalRulesOpen(prev => !prev);

    const isEmotion = currentEmotion?.filter(
      ({ type }) => type !== 'audio',
    ).length;

    if (!isShowEmotionModal && isEmotion) {
      setIsModalEmotion(isEmotionRule);
    }
  };

  const onClickStrategyHandle = (data: PlayerMoveDataType) =>
    sendJsonMessage({ ...data });

  const onClickOkErrorHandle = () => {
    navigate(RoutePath.GAMES, { replace: true });
    resetTimer();
  };

  const toggleEmotionModal = () => {
    setIsModalEmotion(prev => !prev);

    setIsShowEmotionModal(true);
  };

  useEffect(() => {
    if (totalResult && !alreadyStoppedRef.current) {
      alreadyStoppedRef.current = true;
      stopWebcamAndUpload(sessionToken);
    }
  }, [totalResult, sessionToken]);

  useEffect(() => {
    return () => {
      stopWebcamNoUpload();
      dispatch(
        gameActions.setGameInfo({
          current: null,
          sessionToken: null,
        }),
      );
    };
  }, [dispatch, stopWebcamNoUpload]);

  return (
    <Flex vertical align="center">
      <Flex
        align="stretch"
        css={gameWrapperStyles}
        style={{
          position: 'relative',
        }}
        gap={32}
      >
        <CurrentPlayer
          isErrorModalOpen={isErrorModalOpen}
          currentGame={current}
          currentMessage={currentMessage}
          onClickStrategyHandle={onClickStrategyHandle}
          onShowModalHandle={toggleRuleModalHandle}
        />
        <CircleRound
          currentGame={current}
          currentMove={currentMove}
          totalResult={totalResult}
        />
        <SecondPlayer
          currentMove={currentMove}
          currentGame={current}
          roundResult={roundResult}
        />
      </Flex>
      <GameDisplay
        currentMove={currentMove}
        currentMessage={currentMessage}
        roundResult={roundResult}
        totalResult={totalResult}
      />
      <GameRuleModal
        isOpenModal={!isErrorModalOpen && isModalRulesOpen}
        toggleModalHandle={toggleRuleModalHandle}
        currentGame={current}
      />
      <GameErrorModal
        onClickOkHandle={onClickOkErrorHandle}
        isOpenModal={isErrorModalOpen}
        errorMessage={errorMessage}
      />
      <EmotionModal
        currentEmotion={currentEmotion}
        toggleEmotionModal={toggleEmotionModal}
        isOpenModal={isModalEmotion}
      />
      <video
        ref={webcamVideoRef}
        muted
        playsInline
        style={{
          position: 'fixed',
          right: 16,
          bottom: 16,
          width: 240,
          borderRadius: 12,
          background: '#000',
          zIndex: 9999,
          display: isWebcamRecording ? 'block' : 'none',
        }}
      />
    </Flex>
  );
};
