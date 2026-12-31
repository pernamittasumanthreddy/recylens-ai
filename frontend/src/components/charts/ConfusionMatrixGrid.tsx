import React from 'react';

interface ConfusionMatrixGridProps {
  matrix: number[][];
  classNames: string[];
}

export const ConfusionMatrixGrid: React.FC<ConfusionMatrixGridProps> = ({
  matrix,
  classNames,
}) => (
  <div className="overflow-x-auto">
    <table className="w-full text-[11px] font-mono border-collapse">
      <thead>
        <tr>
          <th className="p-2 text-left text-sage-600">True \ Pred</th>
          {classNames.map((name) => (
            <th key={name} className="p-2 text-center text-sage-700">
              {name.slice(0, 5)}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {matrix.map((row, ri) => (
          <tr key={ri}>
            <td className="p-2 font-medium text-forest-900">{classNames[ri]?.slice(0, 10)}</td>
            {row.map((val, ci) => {
              const isDiag = ri === ci;
              return (
                <td
                  key={ci}
                  title={`True: ${classNames[ri]}, Predicted: ${classNames[ci]} (${val})`}
                  className={`p-2 text-center border border-paper-200 ${
                    isDiag && val > 0
                      ? 'bg-forest-800 text-limepulse-300 font-bold'
                      : val > 0
                      ? 'bg-copper-500/20 text-copper-600'
                      : 'bg-ivory-100 text-sage-400'
                  }`}
                >
                  {val}
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);
