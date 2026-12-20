import { Component, lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext.jsx'
import MainLayout from './layouts/MainLayout.jsx'
import Logo from './components/Logo.jsx'

const ChatPage = lazy(() => import('./pages/ChatPage.jsx'))
const LoginPage = lazy(() => import('./pages/LoginPage.jsx'))
const RegisterPage = lazy(() => import('./pages/RegisterPage.jsx'))
const DashboardPage = lazy(() => import('./pages/DashboardPage.jsx'))
const HistoryPage = lazy(() => import('./pages/HistoryPage.jsx'))
const SettingsPage = lazy(() => import('./pages/SettingsPage.jsx'))

function Booting() {
  return (
    <div className="grid h-full place-items-center">
      <div className="flex flex-col items-center gap-3">
        <Logo size={40} />
        <div className="h-1 w-28 overflow-hidden rounded-full bg-navy-100 dark:bg-white/10">
          <div className="h-full w-1/2 animate-pulse rounded-full bg-electric-500" />
        </div>
      </div>
    </div>
  )
}

export class AppErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  componentDidCatch(error, errorInfo) {
    console.error('Unhandled FakeLENS.ai render error:', error, errorInfo.componentStack)
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="grid h-full place-items-center px-6 text-center">
          <section role="alert" className="fl-card max-w-md p-6">
            <h1 className="text-lg font-semibold">Something went wrong</h1>
            <p className="mt-2 text-sm fl-muted">
              The app could not display this page. Reload to try again.
            </p>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="fl-btn-primary mt-5"
            >
              Reload app
            </button>
          </section>
        </main>
      )
    }

    return this.props.children
  }
}

function Protected({ children }) {
  const { user, booting } = useAuth()
  if (booting) return <Booting />
  if (!user) return <Navigate to="/login" replace />
  return children
}

function PublicOnly({ children }) {
  const { user, booting } = useAuth()
  if (booting) return <Booting />
  if (user) return <Navigate to="/" replace />
  return children
}

export default function App() {
  return (
    <Suspense fallback={<Booting />}>
      <Routes>
        <Route path="/login" element={<PublicOnly><LoginPage /></PublicOnly>} />
        <Route path="/register" element={<PublicOnly><RegisterPage /></PublicOnly>} />

        <Route element={<Protected><MainLayout /></Protected>}>
          <Route path="/" element={<ChatPage />} />
          <Route path="/c/:conversationId" element={<ChatPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}
