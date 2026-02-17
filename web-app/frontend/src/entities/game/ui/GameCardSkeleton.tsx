import { Skeleton } from 'antd';

export const GameCardSkeleton = () => (
  <Skeleton.Image
    style={{
      width: 528,
      height: 510,
      borderRadius: 16,
    }}
    active
  />
);
