import React from 'react';
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';

const COLORS = ['#173127', '#B8734A', '#4E7A74', '#96C23D', '#8E7351', '#5D6659'];

export const RecoveryDonutChart: React.FC<{
  data: Array<{ method: string; label: string; count: number }>;
}> = ({ data }) => {
  if (!data.length) {
    return (
      <div className="h-52 flex items-center justify-center text-xs font-mono text-sage-500">
        No recovery pathways recorded yet.
      </div>
    );
  }
  return (
    <div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="count" nameKey="label" innerRadius={54} outerRadius={88} paddingAngle={2}>
              {data.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="grid grid-cols-2 gap-2 text-xs mt-2">
        {data.map((row, idx) => (
          <div key={row.method} className="flex items-center justify-between bg-ivory-200/70 px-2.5 py-1.5 rounded-sm">
            <span className="flex items-center gap-1.5 truncate">
              <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ backgroundColor: COLORS[idx % COLORS.length] }} />
              {row.label}
            </span>
            <span className="font-mono font-semibold">{row.count}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
