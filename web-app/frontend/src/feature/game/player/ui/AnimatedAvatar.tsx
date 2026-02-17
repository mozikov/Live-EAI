import { useEffect, useRef, useState } from 'react';

import { avatarVideoStyles, avatarVideoWrapperStyles } from '../styles.ts';

type AnimatedAvatarProps = {
  videoUrl?: string | null;
  posterUrl?: string;
  onVideoEnded?: () => void;
  isLoop: boolean;
};

export const AnimatedAvatar = (props: AnimatedAvatarProps) => {
  const { videoUrl, posterUrl, isLoop, onVideoEnded } = props;

  const videoRef1 = useRef<HTMLVideoElement>(null);
  const videoRef2 = useRef<HTMLVideoElement>(null);
  const [activeIndex, setActiveIndex] = useState<1 | 2>(1);

  useEffect(() => {
    const active = activeIndex === 1 ? videoRef1.current : videoRef2.current;
    const next = activeIndex === 1 ? videoRef2.current : videoRef1.current;

    if (!next || !videoUrl) {
      return;
    }

    const currentUrl = videoUrl;

    next.src = videoUrl;
    next.load();

    const onCanPlayHandle = () => {
      if (currentUrl !== videoUrl) {
        return;
      }

      next.play();
      next.style.opacity = '1';

      if (active) {
        active.style.opacity = '0';
      }
      setActiveIndex(activeIndex === 1 ? 2 : 1);
    };

    next.addEventListener('canplay', onCanPlayHandle);

    return () => {
      next.removeEventListener('canplay', onCanPlayHandle);
    };
  }, [videoUrl]);

  useEffect(() => {
    const currentVideo =
      activeIndex === 1 ? videoRef1.current : videoRef2.current;
    if (!currentVideo) return;

    const handleEnded = () => {
      if (onVideoEnded) onVideoEnded();
    };

    currentVideo.addEventListener('ended', handleEnded);

    return () => {
      currentVideo.removeEventListener('ended', handleEnded);
    };
  }, [activeIndex, onVideoEnded]);

  return (
    <div css={avatarVideoWrapperStyles}>
      <video
        ref={videoRef1}
        autoPlay
        muted
        playsInline
        loop={isLoop}
        css={avatarVideoStyles}
        poster={posterUrl}
      />
      <video
        ref={videoRef2}
        autoPlay
        muted
        loop={isLoop}
        playsInline
        css={[avatarVideoStyles, { opacity: 0 }]}
        poster={posterUrl}
      />
    </div>
  );
};
