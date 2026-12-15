import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Eye, EyeOff, Loader2, LockKeyhole, ShieldCheck, Sparkles, User } from 'lucide-react'
import { Wordmark } from '../components/Logo.jsx'
import ThemeToggle from '../components/ThemeToggle.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { useToast } from '../context/ToastContext.jsx'
import { USE_MOCK } from '../services/api.js'

export function AuthShell({ children }) {
  return (
    <div className="flex min-h-full">
<<<<<<< HEAD
=======
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      <div className="fl-grid-bg relative hidden w-1/2 flex-col justify-between border-r p-10 fl-divider lg:flex">
        <Wordmark size={26} />
        <div className="max-w-md">
          <h2 className="text-balance text-3xl font-semibold tracking-tight">See Beyond the Headlines.</h2>
          <p className="mt-4 text-[15px] leading-relaxed fl-muted">
            FakeLENS.ai analyses Bangla and English news with fine-tuned multilingual transformers,
            then shows the evidence behind every prediction.
          </p>
          <ul className="mt-8 space-y-3.5 text-sm">
            {[
              [ShieldCheck, 'Four transformer classifiers, selected by language'],
              [Sparkles, 'LIME and SHAP evidence for every analysis'],
              [User, 'Private conversation history, scoped to your account'],
            ].map(([Icon, label]) => (
              <li key={label} className="flex items-start gap-3">
                <span className="mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-lg bg-electric-50 text-electric-600 dark:bg-electric-500/10 dark:text-electric-400">
                  <Icon size={14} />
                </span>
                <span className="fl-muted">{label}</span>
              </li>
            ))}
          </ul>
        </div>
        <p className="text-[11px] fl-muted">
          Predictions are model judgements, not independent fact checks.
        </p>
      </div>

<<<<<<< HEAD
=======
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      <div className="relative flex w-full flex-col items-center justify-center p-6 lg:w-1/2">
        <div className="absolute right-5 top-5"><ThemeToggle /></div>
        <div className="w-full max-w-sm">
          <div className="mb-8 lg:hidden"><Wordmark size={26} /></div>
          {children}
        </div>
      </div>
    </div>
  )
}

export function Field({ label, error, children }) {
  return (
    <div>
      <label className="fl-label">{label}</label>
      {children}
      {error && <p className="mt-1.5 text-[11px] text-red-600 dark:text-red-400" role="alert">{error}</p>}
    </div>
  )
}

export default function LoginPage() {
  const { login } = useAuth()
  const toast = useToast()
  const [form, setForm] = useState({ username: '', password: '' })
  const [errors, setErrors] = useState({})
  const [show, setShow] = useState(false)
  const [busy, setBusy] = useState(false)

  const set = (k) => (e) => { setForm((f) => ({ ...f, [k]: e.target.value })); setErrors((x) => ({ ...x, [k]: '' })) }

  const submit = async (e) => {
    e.preventDefault()
    const next = {}
    if (!form.username.trim()) next.username = 'Username is required.'
    if (!form.password) next.password = 'Password is required.'
    setErrors(next)
    if (Object.keys(next).length) return

    setBusy(true)
    try {
      await login({ username: form.username.trim(), password: form.password })
      toast.success('Signed in.')
    } catch (err) {
      setErrors(err.fields || {})
      toast.error(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthShell>
      <h1 className="text-2xl font-semibold tracking-tight">Welcome back</h1>
      <p className="mt-1.5 text-sm fl-muted">Sign in to continue your analyses.</p>

      {USE_MOCK && (
        <p className="mt-5 rounded-xl border border-amber-500/30 bg-amber-50 px-3.5 py-2.5 text-[12px] leading-relaxed text-amber-900 dark:bg-amber-500/10 dark:text-amber-200">
          Demo mode: any username and password will sign you in locally. No account is created and no model runs.
        </p>
      )}

      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <Field label="Username" error={errors.username}>
          <div className="relative">
            <User size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input
              className="fl-input pl-9"
              value={form.username}
              onChange={set('username')}
              autoComplete="username"
              placeholder="yourname"
              aria-invalid={!!errors.username}
            />
          </div>
        </Field>

        <Field label="Password" error={errors.password}>
          <div className="relative">
            <LockKeyhole size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input
              className="fl-input pl-9 pr-10"
              type={show ? 'text' : 'password'}
              value={form.password}
              onChange={set('password')}
              autoComplete="current-password"
              placeholder="••••••••"
              aria-invalid={!!errors.password}
            />
            <button
              type="button"
              onClick={() => setShow((s) => !s)}
              aria-label={show ? 'Hide password' : 'Show password'}
              className="absolute right-3 top-1/2 -translate-y-1/2 fl-muted hover:text-navy-700"
            >
              {show ? <EyeOff size={15} /> : <Eye size={15} />}
            </button>
          </div>
        </Field>

        <button type="submit" className="fl-btn-primary w-full" disabled={busy}>
          {busy && <Loader2 size={15} className="animate-spin" />} Sign in
        </button>
      </form>

      <p className="mt-6 text-center text-sm fl-muted">
        No account yet? <Link to="/register" className="fl-link">Create one</Link>
      </p>
    </AuthShell>
  )
}
