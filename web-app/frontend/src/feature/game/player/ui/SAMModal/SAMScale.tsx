import { Flex, Typography } from 'antd';

type SAMScaleOption = {
  image: string; 
  value: number;
};

type SAMScaleProps = {
  title: string;
  options: SAMScaleOption[];
  currentValue: number;
  onChange: (value: number) => void;
};

export const SAMScale = ({ title, options, currentValue, onChange }: SAMScaleProps) => (
  <Flex vertical style={{ marginBottom: 20 }}>
    <Typography.Text strong>{title}</Typography.Text>
    <Flex gap={8} style={{ marginTop: 8, justifyContent: 'center' }}>
      {options.map((opt) => (
        <div
          key={opt.value}
          onClick={() => onChange(opt.value)}
          style={{
            border: `2px solid ${currentValue === opt.value ? '#1890ff' : '#ddd'}`,
            padding: '4px',
            cursor: 'pointer',
            backgroundColor: currentValue === opt.value ? '#e6f7ff' : 'white',
            borderRadius: 4,
          }}
        >
          <img
            src={opt.image}
            alt={`SAM ${opt.value}`}
            style={{ width: 100, height: 'auto', display: 'block' }}
          />
        </div>
      ))}
    </Flex>
  </Flex>
);