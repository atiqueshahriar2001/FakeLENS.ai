import { AlertTriangle, Clock, Cpu, Info, Languages, ShieldCheck, ShieldX } from 'lucide-react'
import ConfidenceChart, { ProbabilityBar } from './ConfidenceChart.jsx'
import { fullDate, modelLabel, pct, seconds } from '../utils/format.js'

function Meta({ icon: Icon, label, value }) {
  return (
    <div className="flex items-start gap-2">
      <Icon size={14} className="mt-0.5 shrink-0 text-navy-400" />
      <div className="min-w-0">
        <p className="text-[11px] uppercase tracking-wide fl-muted">{label}</p>
        <p className="truncate text-[13px] font-medium">{value}</p>
      </div>
    </div>
  )
}

<<<<<<< HEAD
=======






>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function DetectionResultCard({ result }) {
  if (!result) return null

  const isDemo = !!result.demo || !result.predicted_label
  const isFake = result.predicted_label === 'Fake'

  const tone = isDemo
    ? {
        ring: 'border-amber-500/30',
        head: 'bg-amber-50 dark:bg-amber-500/10',
        text: 'text-amber-800 dark:text-amber-200',
        Icon: AlertTriangle,
        title: 'No model prediction',
        sub: 'Demo mode',
      }
    : isFake
      ? {
          ring: 'border-red-500/30',
          head: 'bg-red-50 dark:bg-red-500/10',
          text: 'text-red-700 dark:text-red-300',
          Icon: ShieldX,
          title: 'Likely Fake News',
          sub: 'Classifier prediction',
        }
      : {
          ring: 'border-green-500/30',
          head: 'bg-green-50 dark:bg-green-500/10',
          text: 'text-green-700 dark:text-green-300',
          Icon: ShieldCheck,
          title: 'Likely Real News',
          sub: 'Classifier prediction',
        }

  return (
    <div className={`overflow-hidden rounded-2xl border bg-white shadow-card dark:bg-navy-900/60 ${tone.ring}`}>
<<<<<<< HEAD
=======
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      <div className={`flex flex-wrap items-center gap-3 px-5 py-4 ${tone.head}`}>
        <span className={`grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-white/70 dark:bg-white/10 ${tone.text}`}>
          <tone.Icon size={20} />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-[11px] font-medium uppercase tracking-wide fl-muted">{tone.sub}</p>
          <h3 className={`text-base font-semibold leading-tight ${tone.text}`}>{tone.title}</h3>
        </div>
        {!isDemo && (
          <div className="text-right">
            <p className="text-[11px] uppercase tracking-wide fl-muted">Confidence</p>
            <p className="font-mono text-xl font-semibold tabular-nums">{pct(result.confidence, 1)}</p>
          </div>
        )}
      </div>

      {isDemo && (
        <div className="flex gap-2.5 border-y border-amber-500/20 bg-amber-50/60 px-5 py-3 text-[13px] leading-relaxed text-amber-900 dark:bg-amber-500/5 dark:text-amber-200">
          <Info size={15} className="mt-0.5 shrink-0" />
          <p>{result.demo_notice || 'No trained model is connected, so this text has not been analysed. The values below are layout placeholders, not a prediction.'}</p>
        </div>
      )}

      <div className="space-y-5 px-5 py-5">
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        <div className="grid gap-5 sm:grid-cols-2">
          <div className="space-y-3">
            <ProbabilityBar label="P(Real)" value={result.real_probability} tone={isDemo ? 'neutral' : 'real'} />
            <ProbabilityBar label="P(Fake)" value={result.fake_probability} tone={isDemo ? 'neutral' : 'fake'} />
          </div>
          <ConfidenceChart fake={result.fake_probability} real={result.real_probability} neutral={isDemo} />
        </div>

<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        <div className="grid grid-cols-2 gap-4 border-t pt-4 fl-divider sm:grid-cols-3">
          <Meta icon={Cpu} label="Model" value={isDemo ? 'Not connected' : modelLabel(result.model_name)} />
          <Meta icon={Languages} label="Language" value={result.detected_language || '—'} />
          <Meta icon={Clock} label="Inference" value={isDemo ? '—' : seconds(result.processing_time)} />
        </div>

        <p className="text-[11px] leading-relaxed fl-muted">
          {isDemo
            ? 'Connect the Django backend and the trained model weights to produce a real classification.'
            : 'This result represents an AI model classification, not independent confirmation of the news. A "Likely Real" prediction does not mean the article has been fact-checked.'}
        </p>
        <p className="text-[11px] fl-muted">Analyzed {fullDate(result.created_at)}</p>
      </div>
    </div>
  )
}
