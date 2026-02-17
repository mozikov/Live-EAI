import { useEffect, useRef } from 'react';

const MAX_WAITING_TIME = 3 * 60 * 1000;

type UseGameTimeArgs = {
  onTimeOutHandle: () => void;
  isPauseTimer: boolean;
};

export const useGameTimer = (args: UseGameTimeArgs) => {
  const { onTimeOutHandle, isPauseTimer } = args;

  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const isPauseTimerRef = useRef<boolean>(false);

  const resetTimer = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current);
    }

    if (!isPauseTimerRef.current) {
      timeoutRef.current = setTimeout(() => {
        onTimeOutHandle();
      }, MAX_WAITING_TIME);
    }
  };

  useEffect(() => {
    isPauseTimerRef.current = isPauseTimer;

    if (!isPauseTimer) {
      resetTimer();
    } else {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
        timeoutRef.current = null;
      }
    }
  }, [isPauseTimer]);

  return {
    resetTimer,
    timeoutRef,
  };
};
