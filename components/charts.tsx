"use client";

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

const AXIS = { fontSize: 11, fill: "#64748b" };
const GRID = "#e2e8f0";

export function TrendArea({
  data,
  dataKey,
  color = "#4f46e5",
  height = 200,
  yLabel,
  refLine,
}: {
  data: any[];
  dataKey: string;
  color?: string;
  height?: number;
  yLabel?: string;
  refLine?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: -8 }}>
        <defs>
          <linearGradient id={`grad-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.25} />
            <stop offset="100%" stopColor={color} stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey="date" tick={AXIS} tickLine={false} axisLine={false} minTickGap={40} />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} width={40}
          label={yLabel ? { value: yLabel, angle: -90, position: "insideLeft", style: AXIS } : undefined} />
        <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }} />
        {refLine !== undefined && <ReferenceLine y={refLine} stroke="#94a3b8" strokeDasharray="4 4" />}
        <Area isAnimationActive={false} type="monotone" dataKey={dataKey} stroke={color} strokeWidth={2} fill={`url(#grad-${dataKey})`} />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function MultiLine({
  data,
  series,
  height = 220,
}: {
  data: any[];
  series: { key: string; color: string; name: string }[];
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: -8 }}>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey="date" tick={AXIS} tickLine={false} axisLine={false} minTickGap={40} />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} width={36} />
        <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {series.map((s) => (
          <Line isAnimationActive={false} key={s.key} type="monotone" dataKey={s.key} name={s.name} stroke={s.color}
            strokeWidth={2} dot={false} />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}

export function BarGroup({
  data,
  bars,
  xKey = "name",
  height = 240,
}: {
  data: any[];
  bars: { key: string; color: string; name: string }[];
  xKey?: string;
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: -8 }}>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey={xKey} tick={AXIS} tickLine={false} axisLine={false} />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} width={36} />
        <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
          cursor={{ fill: "#f1f5f9" }} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {bars.map((b) => (
          <Bar isAnimationActive={false} key={b.key} dataKey={b.key} name={b.name} fill={b.color} radius={[3, 3, 0, 0]} />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}

export function DomainRadar({
  data,
  height = 280,
}: {
  data: { domain: string; score: number }[];
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke={GRID} />
        <PolarAngleAxis dataKey="domain" tick={{ fontSize: 11, fill: "#475569" }} />
        <PolarRadiusAxis domain={[60, 105]} tick={{ fontSize: 10, fill: "#94a3b8" }} angle={90} />
        <Radar isAnimationActive={false} dataKey="score" stroke="#4f46e5" fill="#6366f1" fillOpacity={0.3} strokeWidth={2} />
        <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }} />
      </RadarChart>
    </ResponsiveContainer>
  );
}

export function ScatterPlot({
  data,
  xLabel,
  yLabel,
  height = 300,
}: {
  data: { x: number; y: number; name: string }[];
  xLabel: string;
  yLabel: string;
  height?: number;
}) {
  const palette = ["#4f46e5", "#0d9488", "#d97706", "#db2777", "#0891b2"];
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ScatterChart margin={{ top: 12, right: 16, bottom: 28, left: 4 }}>
        <CartesianGrid stroke={GRID} />
        <XAxis type="number" dataKey="x" name={xLabel} tick={AXIS} tickLine={false}
          label={{ value: xLabel, position: "insideBottom", offset: -14, style: AXIS }} />
        <YAxis type="number" dataKey="y" name={yLabel} tick={AXIS} tickLine={false} width={44}
          label={{ value: yLabel, angle: -90, position: "insideLeft", style: AXIS }} />
        <ZAxis range={[120, 120]} />
        <Tooltip cursor={{ strokeDasharray: "3 3" }}
          contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
          formatter={(v: any, n: any) => [v, n]}
          labelFormatter={() => ""} />
        <Scatter isAnimationActive={false} data={data}>
          {data.map((_, i) => (
            <Cell key={i} fill={palette[i % palette.length]} />
          ))}
        </Scatter>
      </ScatterChart>
    </ResponsiveContainer>
  );
}

/** CSS-grid correlation heatmap (blue = negative, red = positive). */
export function CorrelationHeatmap({
  labels,
  matrix,
}: {
  labels: string[];
  matrix: (number | null)[][];
}) {
  const cellColor = (v: number | null) => {
    if (v === null) return "#f1f5f9";
    const a = Math.min(1, Math.abs(v));
    return v >= 0
      ? `rgba(220, 38, 38, ${0.12 + a * 0.68})`
      : `rgba(37, 99, 235, ${0.12 + a * 0.68})`;
  };
  return (
    <div className="overflow-x-auto scroll-thin">
      <table className="border-separate" style={{ borderSpacing: 2 }}>
        <thead>
          <tr>
            <th className="sticky left-0 bg-white" />
            {labels.map((l) => (
              <th key={l} className="px-1 pb-1 align-bottom">
                <div className="h-24 w-8 origin-bottom-left translate-x-3 -rotate-45 whitespace-nowrap text-[10px] text-ink-faint">
                  {l}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, i) => (
            <tr key={i}>
              <td className="sticky left-0 bg-white pr-2 text-right text-[10px] font-medium text-ink-soft whitespace-nowrap">
                {labels[i]}
              </td>
              {row.map((v, j) => (
                <td
                  key={j}
                  title={`${labels[i]} × ${labels[j]}: r=${v ?? "n/a"}`}
                  className="h-8 w-9 rounded text-center text-[10px] tabular-nums"
                  style={{
                    backgroundColor: cellColor(v),
                    color: v !== null && Math.abs(v) > 0.55 ? "white" : "#475569",
                  }}
                >
                  {v === null ? "" : v.toFixed(2)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
