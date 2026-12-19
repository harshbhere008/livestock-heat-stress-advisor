import React from 'react';

interface Point {
  time: string;
  thi: number;
  risk_level: string;
}

export const ThiChart: React.FC<{ points: Point[] }> = ({ points }) => {
  if (!points.length) return null;
  const slice = points.slice(0, 24);
  const w = 720;
  const h = 220;
  const padL = 38;
  const padR = 16;
  const padT = 14;
  const padB = 28;
  const minY = 55;
  const maxY = Math.max(92, ...slice.map((p) => p.thi + 2));

  const xFor = (i: number) =>
    padL + (i / Math.max(1, slice.length - 1)) * (w - padL - padR);
  const yFor = (val: number) =>
    padT + ((maxY - Math.max(minY, Math.min(maxY, val))) / (maxY - minY)) * (h - padT - padB);

  const pathD = slice
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${xFor(i).toFixed(1)} ${yFor(p.thi).toFixed(1)}`)
    .join(' ');

  return (
    <div className="w-full overflow-x-auto">
      <svg
        viewBox={`0 0 ${w} ${h}`}
        className="w-full h-auto min-w-[300px]"
        role="img"
        aria-label="THI 24-hour forecast chart"
      >
        <rect x={padL} y={yFor(72)} width={w - padL - padR} height={yFor(minY) - yFor(72)} fill="rgba(67,160,71,0.12)" />
        <rect x={padL} y={yFor(78)} width={w - padL - padR} height={yFor(72) - yFor(78)} fill="rgba(249,168,37,0.15)" />
        <rect x={padL} y={yFor(82)} width={w - padL - padR} height={yFor(78) - yFor(82)} fill="rgba(251,140,0,0.16)" />
        <rect x={padL} y={padT} width={w - padL - padR} height={yFor(82) - padT} fill="rgba(229,57,53,0.12)" />

        {[55, 72, 78, 82, 90].map((tick) => (
          <g key={tick}>
            <line x1={padL} y1={yFor(tick)} x2={w - padR} y2={yFor(tick)} stroke="#CBD5E1" strokeDasharray="3 3" />
            <text x={4} y={yFor(tick) + 4} fontSize="11" fill="#475569">
              {tick}
            </text>
          </g>
        ))}

        {/* Now marker */}
        <line x1={xFor(0)} y1={padT} x2={xFor(0)} y2={h - padB} stroke="#1F2933" strokeDasharray="4 4" strokeWidth="1.5" />
        <text x={xFor(0) + 4} y={padT + 12} fontSize="11" fontWeight="700" fill="#1F2933">
          Now
        </text>

        <path d={pathD} fill="none" stroke="#1B5E20" strokeWidth="3" strokeLinecap="round" />
        {slice.map((p, idx) => (
          <circle key={p.time} cx={xFor(idx)} cy={yFor(p.thi)} r="3.2" fill="#2E7D32">
            <title>{`${new Date(p.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} — THI ${p.thi}`}</title>
          </circle>
        ))}
      </svg>
    </div>
  );
};
