import React from 'react';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

interface TrendPoint {
  date: string;
  value: number;
  weight_kg?: number;
}

export const ValueTrendChart: React.FC<{ data: TrendPoint[]; height?: number }> = ({
  data,
  height = 260,
}) => {
  if (!data.length) {
    return (
      <div className="h-52 flex items-center justify-center text-xs font-mono text-sage-500 border border-dashed border-paper-300 rounded-sm">
        No valuation trend data recorded yet.
      </div>
    );
  }
  return (
    <div style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data}>
          <defs>
            <linearGradient id="rclTrendGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#173127" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#173127" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" />
          <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#5D7061' }} />
          <YAxis tick={{ fontSize: 11, fill: '#5D7061' }} tickFormatter={(v) => `$${v}`} />
          <Tooltip
            contentStyle={{
              backgroundColor: '#12261E',
              borderColor: '#224334',
              color: '#F6F2E9',
              fontSize: '12px',
            }}
          />
          <Area
            type="monotone"
            dataKey="value"
            name="Est. Net Value ($)"
            stroke="#173127"
            strokeWidth={2}
            fill="url(#rclTrendGrad)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};
