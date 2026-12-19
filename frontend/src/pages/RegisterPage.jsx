import { useState } from 'react'
import { Link } from 'react-router-dom'
import { AtSign, Eye, EyeOff, Loader2, LockKeyhole, User } from 'lucide-react'
import { AuthShell, Field } from './LoginPage.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { useToast } from '../context/ToastContext.jsx'
import { USE_MOCK } from '../services/api.js'

export default function RegisterPage() {
  const { register } = useAuth()
  const toast = useToast()
  const [form, setForm] = useState({ username: '', email: '', password: '', password2: '' })
  const [errors, setErrors] = useState({})
  const [show, setShow] = useState(false)
  const [busy, setBusy] = useState(false)

  const set = (k) => (e) => { setForm((f) => ({ ...f, [k]: e.target.value })); setErrors((x) => ({ ...x, [k]: '' })) }

  const validate = () => {
    const e = {}
    if (form.username.trim().length < 3) e.username = 'Use at least 3 characters.'
    else if (!/^[\w.@+-]+$/.test(form.username.trim())) e.username = 'Letters, digits and . @ + - _ only.'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(form.email.trim())) e.email = 'Enter a valid email address.'
    if (form.password.length < 8) e.password = 'Use at least 8 characters.'
    else if (/^\d+$/.test(form.password)) e.password = 'Passwords cannot be entirely numeric.'
    if (form.password !== form.password2) e.password2 = 'The two passwords do not match.'
    return e
  }

  const submit = async (ev) => {
    ev.preventDefault()
    const next = validate()
    setErrors(next)
    if (Object.keys(next).length) return

    setBusy(true)
    try {
      await register({
        username: form.username.trim(),
        email: form.email.trim(),
        password: form.password,
        password2: form.password2,
      })
      toast.success('Account created. Welcome to FakeLENS.ai.')
    } catch (err) {
      setErrors(err.fields || {})
      toast.error(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthShell>
      <h1 className="text-2xl font-semibold tracking-tight">Create your account</h1>
      <p className="mt-1.5 text-sm fl-muted">Your conversations and analyses stay private to you.</p>

      {USE_MOCK && (
        <p className="mt-5 rounded-xl border border-amber-500/30 bg-amber-50 px-3.5 py-2.5 text-[12px] leading-relaxed text-amber-900 dark:bg-amber-500/10 dark:text-amber-200">
          Demo mode: this signs you in locally only — nothing is sent to a server.
        </p>
      )}

      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <Field id="register-username" label="Username" error={errors.username}>
          <div className="relative">
            <User size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input id="register-username" className="fl-input pl-9" value={form.username} onChange={set('username')} autoComplete="username" placeholder="yourname" aria-invalid={!!errors.username} />
          </div>
        </Field>

        <Field id="register-email" label="Email" error={errors.email}>
          <div className="relative">
            <AtSign size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input id="register-email" className="fl-input pl-9" type="email" value={form.email} onChange={set('email')} autoComplete="email" placeholder="you@example.com" aria-invalid={!!errors.email} />
          </div>
        </Field>

        <Field id="register-password" label="Password" error={errors.password}>
          <div className="relative">
            <LockKeyhole size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input id="register-password" className="fl-input pl-9 pr-10" type={show ? 'text' : 'password'} value={form.password} onChange={set('password')} autoComplete="new-password" placeholder="At least 8 characters" aria-invalid={!!errors.password} />
            <button type="button" onClick={() => setShow((s) => !s)} aria-label={show ? 'Hide password' : 'Show password'} className="absolute right-3 top-1/2 -translate-y-1/2 fl-muted hover:text-navy-700">
              {show ? <EyeOff size={15} /> : <Eye size={15} />}
            </button>
          </div>
        </Field>

        <Field id="register-password-confirm" label="Confirm password" error={errors.password2}>
          <input id="register-password-confirm" className="fl-input" type={show ? 'text' : 'password'} value={form.password2} onChange={set('password2')} autoComplete="new-password" placeholder="Repeat your password" aria-invalid={!!errors.password2} />
        </Field>

        <button type="submit" className="fl-btn-primary w-full" disabled={busy}>
          {busy && <Loader2 size={15} className="animate-spin" />} Create account
        </button>
      </form>

      <p className="mt-6 text-center text-sm fl-muted">
        Already registered? <Link to="/login" className="fl-link">Sign in</Link>
      </p>
    </AuthShell>
  )
}
