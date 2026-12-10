import { useEffect, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Activity, Database, Info, Languages, ShieldCheck, ShieldX } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import ChatHeader from '../components/ChatHeader.jsx'
import { SkeletonCard } from '../components/Skeleton.jsx'
import * as detectionService from '../services/detectionService.js'
import { useToast } from '../context/ToastContext.jsx'
import { modelLabel, pct } from '../utils/format.js'

const TIP = {
  borderRadius: 12, border: '1px solid rgb(148 163 184 / .25)',
  background: 'rgb(255 255 255 / .96)', fontSize: 12, color: '#111f38',
}

function Stat({ icon: Icon, label, value, tone = 'default', note }) {
  const tones = {
    default: 'bg-navy-50 text-navy-600 dark:bg-white/5 dark:text-navy-200',
    fake: 'bg-red-50 text-red-600 dark:bg-red-500/10 dark:text-red-400',
    real: 'bg-green-50 text-green-600 dark:bg-green-500/10 dark:text-green-400',
    info: 'bg-electric-50 text-electric-600 dark:bg-electric-500/10 dark:text-electric-400',
  }
  return (
    <div className="fl-card p-4">
      <span className={`mb-3 inline-grid h-9 w-9 place-items-center rounded-xl ${tones[tone]}`}><Icon size={17} /></span>
      <p className="text-2xl font-semibold tabular-nums">{value}</p>
      <p className="mt-0.5 text-[12.5px] fl-muted">{label}</p>
      {note && <p className="mt-1 text-[11px] fl-muted">{note}</p>}
    </div>
  )
}

function Panel({ title, caption, children, empty }) {
  return (
    <div className="fl-card p-5">
      <h2 className="text-[13.5px] font-semibold">{title}</h2>
      {caption && <p className="mt-0.5 text-[11px] fl-muted">{caption}</p>}
      <div className="mt-4">
        {empty ? <p className="grid h-48 place-items-center text-[13px] fl-muted">{empty}</p> : children}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { openSidebar } = useOutletContext()
  const toast = useToast()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let alive = true
    ;(async () => {
      try {
        const d = await detectionService.analytics()
        if (alive) setData(d)
      } catch (e) {
        if (alive) toast.error(e.message)
      } finally {
        if (alive) setLoading(false)
      }
    })()
    return () => { alive = false }
  }, [toast])

  const labelData = data ? [
    { name: 'Likely Real', value: data.real_count || 0, fill: '#22c55e' },
    { name: 'Likely Fake', value: data.fake_count || 0, fill: '#ef4444' },
  ].filter((d) => d.value > 0) : []

  const modelData = Object.entries(data?.by_model || {}).map(([k, v]) => ({ name: modelLabel(k), count: v }))
  const langData = Object.entries(data?.by_language || {}).map(([k, v]) => ({ name: k, count: v }))

  return (
    <>
      <ChatHeader title="Dashboard" subtitle="Your analysis activity" onOpenSidebar={openSidebar} />
      <div className="fl-scroll flex-1 overflow-y-auto">
        <div className="mx-auto w-full max-w-5xl space-y-5 px-4 py-6 sm:px-6">
          {loading ? (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)}
            </div>
          ) : (
            <>
              {data?.demo && (
                <div className="flex gap-2.5 rounded-xl border border-amber-500/30 bg-amber-50 px-4 py-3 text-[12.5px] leading-relaxed text-amber-900 dark:bg-amber-500/10 dark:text-amber-200">
                  <Info size={15} className="mt-0.5 shrink-0" />
                  <p>Demo mode: nothing has been classified, so there are no prediction counts to chart. These panels fill in once the Django backend and trained models are connected.</p>
                </div>
              )}

              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <Stat icon={Database} label="Total analyses" value={data?.total_analyses ?? 0} tone="info" />
                <Stat icon={ShieldX} label="Predicted Fake" value={data?.fake_count ?? 0} tone="fake" />
                <Stat icon={ShieldCheck} label="Predicted Real" value={data?.real_count ?? 0} tone="real" />
                <Stat
                  icon={Activity}
                  label="Mean confidence"
                  value={data?.average_confidence != null ? pct(data.average_confidence, 0) : '—'}
                  note="Model confidence, not accuracy"
                />
              </div>

              <div className="grid gap-5 lg:grid-cols-2">
                <Panel
                  title="Prediction split"
                  caption="How your analyses were classified"
                  empty={!labelData.length ? 'No classified analyses yet.' : null}
                >
                  <div className="h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={labelData} dataKey="value" nameKey="name" innerRadius={52} outerRadius={82} paddingAngle={3} strokeWidth={0}>
                          {labelData.map((d) => <Cell key={d.name} fill={d.fill} />)}
                        </Pie>
                        <Tooltip contentStyle={TIP} />
                        <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12 }} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>

                <Panel
                  title="Model usage"
                  caption="Which classifier ran, by analysis"
                  empty={!modelData.length ? 'No model runs recorded yet.' : null}
                >
                  <div className="h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={modelData} margin={{ top: 4, right: 8, bottom: 4, left: -16 }}>
                        <CartesianGrid vertical={false} stroke="currentColor" strokeOpacity={0.08} />
                        <XAxis dataKey="name" tick={{ fontSize: 10 }} axisLine={false} tickLine={false} interval={0} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} axisLine={false} tickLine={false} />
                        <Tooltip contentStyle={TIP} cursor={{ fill: 'currentColor', opacity: 0.05 }} />
                        <Bar dataKey="count" radius={[6, 6, 0, 0]} fill="#2563eb" barSize={34} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
              </div>

              <Panel
                title="By language"
                caption="Detected input language across your analyses"
                empty={!langData.length ? 'No language breakdown yet.' : null}
              >
                <div className="h-48">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={langData} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
                      <CartesianGrid horizontal={false} stroke="currentColor" strokeOpacity={0.08} />
                      <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} axisLine={false} tickLine={false} />
                      <YAxis type="category" dataKey="name" width={70} tick={{ fontSize: 11 }} axisLine={false} tickLine={false} />
                      <Tooltip contentStyle={TIP} cursor={{ fill: 'currentColor', opacity: 0.05 }} />
                      <Bar dataKey="count" radius={[0, 6, 6, 0]} fill="#06b6d4" barSize={22} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>

              <div className="fl-card flex items-start gap-3 p-4">
                <Languages size={16} className="mt-0.5 shrink-0 text-electric-600 dark:text-electric-400" />
                <p className="text-[12px] leading-relaxed fl-muted">
                  Counts describe what the classifiers predicted on text you submitted. They are not a measure of how
                  much misinformation exists, and a "Likely Real" prediction is not a fact check.
                </p>
              </div>
            </>
          )}
        </div>
      </div>
    </>
  )
}
