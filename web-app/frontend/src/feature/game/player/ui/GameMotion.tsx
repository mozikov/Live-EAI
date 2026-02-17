import { ReactNode } from 'react';

import { motion } from 'framer-motion';

type GameMotionProps = {
  motionKey: string;
  children: ReactNode;
};

export const GameMotion = (props: GameMotionProps) => {
  const { children, motionKey } = props;

  return (
    <motion.div
      key={motionKey}
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 10 }}
      transition={{ duration: 0.3 }}
    >
      {children}
    </motion.div>
  );
};
