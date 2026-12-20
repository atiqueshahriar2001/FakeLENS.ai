import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Cpu, Info, Monitor, Moon, Sun, Trash2, UserCircle } from 'lucide-react'
import ChatHeader from '../components/ChatHeader.jsx'
import ConfirmDialog from '../components/ConfirmDialog.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { useTheme } from '../context/ThemeContext.jsx'
import { useToast } from '../context/ToastContext.jsx'
import { storageRemove } from '../utils/storage.js'
import { API_BASE_URL, USE_MOCK } from '../services/api.js'
import { MODEL_REGISTRY } from '../services/detectionService.js'
import { fullDate } from '../utils/format.js'

function Section({ icon: Icon, title, caption, children }) {
  return (
    <section className="fl-card p-5">
      <div className="mb-4 flex items-start gap-2.5">
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-electric-50 text-electric-600 dark:bg-electric-500/10 dark:text-electric-400">
          <Icon size={15} />
        </span>
        <div>
          <h2 className="text-[13.5px] font-semibold">{title}</h2>
          {caption && <p className="mt-0.5 text-[11.5px] fl-muted">{caption}</p>}
        </div>
      </div>
      {children}
    </section>
  )
}

function KV({ k, v }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-b py-2.5 text-[13px] last:border-0 fl-divider">
      <span className="fl-muted">{k}</span>
      <span className="truncate text-right font-medium">{v}</span>
    </div>
  )
}

export default function SettingsPage() {
  const { openSidebar } = useOutletContext()
  const { user, logout } = useAuth()
  const { theme, setTheme } = useTheme()
  const toast = useToast()
  const [clearing, setClearing] = useState(false)

  const clearLocal = () => {
    storageRemove('fakelens.demo.data')
    setClearing(false)
    toast.success('Local demo data cleared. Reload to see the change.')
  }

  return (
    <>
      <ChatHeader title="Settings" subtitle="Profile, appearance and model configuration" onOpenSidebar={openSidebar} />

      <div className="fl-scroll flex-1 overflow-y-auto">
        <div className="mx-auto w-full max-w-2xl space-y-5 px-4 py-6 sm:px-6">
          <Section icon={UserCircle} title="Profile" caption="Your FakeLENS.ai account">
            <KV k="Username" v={user?.username || '—'} />
            <KV k="Email" v={user?.email || '—'} />
            <KV k="Member since" v={fullDate(user?.date_joined)} />
            <button onClick={logout} className="fl-btn-outline mt-4 w-full sm:w-auto">Sign out</button>
          </Section>

          <Section icon={Monitor} title="Appearance" caption="Your choice is saved to this browser">
            <div className="grid grid-cols-2 gap-2">
              {[
                { key: 'light', label: 'Light', icon: Sun },
                { key: 'dark', label: 'Dark', icon: Moon },
              ].map(({ key, label, icon: Icon }) => (
                <button
                  key={key}
                  onClick={() => setTheme(key)}
                  aria-pressed={theme === key}
                  className={`flex items-center justify-center gap-2 rounded-xl border px-4 py-3 text-[13px] font-medium transition
                    ${theme === key ? 'border-electric-500 bg-electric-50 text-electric-700 dark:bg-electric-500/10 dark:text-electric-300' : 'fl-divider hover:bg-navy-50 dark:hover:bg-white/5'}`}
                >
                  <Icon size={15} /> {label}
                </button>
              ))}
            </div>
          </Section>

          <Section icon={Cpu} title="Classification models" caption="Fine-tuned transformers from the research notebook">
            <ul className="space-y-2">
              {MODEL_REGISTRY.filter((m) => m.key !== 'auto').map((m) => (
                <li key={m.key} className="flex flex-wrap items-center gap-2 rounded-xl border px-3.5 py-2.5 fl-divider">
                  <span className="text-[13px] font-medium">{m.label}</span>
                  <span className="fl-chip bg-navy-100 text-navy-600 dark:bg-white/10 dark:text-navy-300">{m.scope === 'Bangla' ? 'Bangla only' : 'Bangla + English'}</span>
                  <code className="ml-auto truncate font-mono text-[10.5px] fl-muted">{m.hf}</code>
                </li>
              ))}
            </ul>
            <p className="mt-3 text-[11px] leading-relaxed fl-muted">
              Label mapping is <code className="font-mono">Fake = 0, Real = 1</code> with a 128-token maximum length,
              matching the trained checkpoints. Selecting <strong>Auto</strong> routes Bangla text to BanglaBERT and
              English text to XLM-RoBERTa base.
            </p>
          </Section>

          <Section icon={Info} title="Backend connection" caption="Where this frontend sends requests">
            <KV k="API base URL" v={<code className="font-mono text-[11.5px]">{API_BASE_URL}</code>} />
            <KV
              k="Mode"
              v={USE_MOCK
                ? <span className="fl-chip bg-amber-50 text-amber-800 dark:bg-amber-500/10 dark:text-amber-200">Demo — no model connected</span>
                : <span className="fl-chip bg-green-50 text-green-700 dark:bg-green-500/10 dark:text-green-300">Live backend</span>}
            />
            {USE_MOCK && (
              <p className="mt-3 text-[11.5px] leading-relaxed fl-muted">
                In demo mode nothing is classified and no prediction is produced. Set
                <code className="mx-1 font-mono">VITE_USE_MOCK=false</code> in <code className="font-mono">.env</code>,
                restart the dev server, and run the Django API to get real analyses.
              </p>
            )}
          </Section>

          {USE_MOCK && (
            <Section icon={Trash2} title="Local demo data" caption="Conversations stored in this browser">
              <button onClick={() => setClearing(true)} className="fl-btn-outline w-full text-red-600 sm:w-auto">
                <Trash2 size={15} /> Clear local demo data
              </button>
            </Section>
          )}
        </div>
      </div>

      <ConfirmDialog
        open={clearing}
        destructive
        title="Clear local demo data?"
        description="Every conversation and placeholder analysis stored in this browser will be removed. This cannot be undone."
        confirmLabel="Clear data"
        onConfirm={clearLocal}
        onCancel={() => setClearing(false)}
      />
    </>
  )
}
