import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { pct } from '../utils/format.js'

const FAKE = '#ef4444'
const REAL = '#22c55e'
const MUTED = '#94a3b8'

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function ConfidenceChart({ fake = 0, real = 0, neutral = false, height = 104 }) {
  const data = [
    { name: 'Real', value: Number(real) || 0, fill: neutral ? MUTED : REAL },
    { name: 'Fake', value: Number(fake) || 0, fill: neutral ? MUTED : FAKE },
  ]

  return (
    <div style={{ height }} aria-hidden="true">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 4, right: 48, bottom: 4, left: 4 }} barSize={18}>
          <XAxis type="number" domain={[0, 1]} hide />
          <YAxis
            type="category"
            dataKey="name"
            width={44}
            axisLine={false}
            tickLine={false}
            tick={{ fontSize: 12, fill: 'currentColor', opacity: 0.65 }}
          />
          <Tooltip
            formatter={(v) => pct(v)}
            cursor={{ fill: 'currentColor', opacity: 0.05 }}
            contentStyle={{
              borderRadius: 12, border: '1px solid rgb(148 163 184 / .25)',
              background: 'rgb(255 255 255 / .96)', fontSize: 12, color: '#111f38',
            }}
          />
          <Bar dataKey="value" radius={[6, 6, 6, 6]} isAnimationActive>
            {data.map((d) => <Cell key={d.name} fill={d.fill} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export function ProbabilityBar({ label, value, tone = 'neutral' }) {
  const tones = {
    fake: 'bg-red-500',
    real: 'bg-green-500',
    neutral: 'bg-navy-300 dark:bg-navy-600',
  }
  const width = `${Math.max(0, Math.min(1, Number(value) || 0)) * 100}%`
  return (
    <div>
      <div className="mb-1 flex items-baseline justify-between text-xs">
        <span className="fl-muted">{label}</span>
        <span className="font-mono font-medium tabular-nums">{pct(value)}</span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-navy-100 dark:bg-white/10">
        <div
          className={`h-full animate-grow rounded-full ${tones[tone]}`}
          style={{ '--bar-w': width, width }}
          role="progressbar"
          aria-label={label}
          aria-valuenow={Math.round((Number(value) || 0) * 100)}
          aria-valuemin={0}
          aria-valuemax={100}
        />
      </div>
    </div>
  )
}
