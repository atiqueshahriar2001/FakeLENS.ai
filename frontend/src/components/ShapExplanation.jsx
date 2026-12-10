import { Layers } from 'lucide-react'
import ExplanationShell, { EmptyExplanation, Legend, WeightRow, splitWeights } from './ExplanationShell.jsx'
import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export default function ShapExplanation({ shap = [], defaultOpen = false }) {
  const { sorted, max } = splitWeights(shap)
  const chartData = sorted.slice(0, 10).map(([w, v]) => ({ word: w, value: v })).reverse()

  return (
    <ExplanationShell
      icon={Layers}
      title="SHAP — token contribution analysis"
      badge={sorted.length ? `${sorted.length} tokens` : 'unavailable'}
      caption="Kernel SHAP treats each word as present/absent and attributes the change in P(Real) across those combinations. Contributions sum toward the model's output, not toward factual truth."
      defaultOpen={defaultOpen}
    >
      {!sorted.length ? (
        <EmptyExplanation what="SHAP" />
      ) : (
        <>
          <Legend />
          <div style={{ height: Math.max(140, chartData.length * 24) }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ top: 2, right: 16, bottom: 2, left: 2 }} barSize={13}>
                <XAxis type="number" hide domain={[-max, max]} />
                <YAxis
                  type="category"
                  dataKey="word"
                  width={96}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 11, fill: 'currentColor', opacity: 0.7 }}
                />
                <Tooltip
                  formatter={(v) => Number(v).toFixed(4)}
                  cursor={{ fill: 'currentColor', opacity: 0.05 }}
                  contentStyle={{
                    borderRadius: 12, border: '1px solid rgb(148 163 184 / .25)',
                    background: 'rgb(255 255 255 / .96)', fontSize: 12, color: '#111f38',
                  }}
                />
                <Bar dataKey="value" radius={[3, 3, 3, 3]}>
                  {chartData.map((d) => (
                    <Cell key={d.word} fill={d.value > 0 ? '#22c55e' : '#ef4444'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <ul className="space-y-1.5 border-t pt-3 fl-divider">
            {sorted.slice(0, 10).map(([w, v]) => <WeightRow key={w + v} word={w} value={v} max={max} />)}
          </ul>
        </>
      )}
    </ExplanationShell>
  )
}
