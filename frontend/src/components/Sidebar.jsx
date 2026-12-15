import { useMemo, useState } from 'react'
import { Link, NavLink, useNavigate, useParams } from 'react-router-dom'
import {
  Check, ChevronLeft, Clock, LayoutDashboard, LogOut, MessageSquarePlus,
  MoreHorizontal, PanelLeftOpen, Pencil, Search, Settings, Trash2, X,
} from 'lucide-react'
import { Wordmark } from './Logo.jsx'
import ThemeToggle from './ThemeToggle.jsx'
import ConfirmDialog from './ConfirmDialog.jsx'
import { SkeletonList } from './Skeleton.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { groupByRecency, timeAgo } from '../utils/format.js'

function Row({ conv, active, onOpen, onRename, onDelete }) {
  const [menu, setMenu] = useState(false)
  const [editing, setEditing] = useState(false)
  const [draft, setDraft] = useState(conv.title)

  const commit = () => {
    const title = draft.trim()
    setEditing(false)
    if (title && title !== conv.title) onRename(conv.id, title)
    else setDraft(conv.title)
  }

  if (editing) {
    return (
      <li className="px-1">
        <div className="flex items-center gap-1 rounded-xl border border-electric-500 bg-white px-2 py-1 dark:bg-navy-900">
          <input
            autoFocus
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') commit(); if (e.key === 'Escape') { setDraft(conv.title); setEditing(false) } }}
            aria-label="Conversation title"
            className="min-w-0 flex-1 bg-transparent py-1 text-[13px] outline-none bn"
          />
          <button onClick={commit} aria-label="Save title" className="text-green-600 hover:text-green-700"><Check size={14} /></button>
          <button onClick={() => { setDraft(conv.title); setEditing(false) }} aria-label="Cancel" className="fl-muted hover:text-navy-700"><X size={14} /></button>
        </div>
      </li>
    )
  }

  return (
    <li className="group/row relative px-1">
      <button
        onClick={() => onOpen(conv.id)}
        className={`flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-left text-[13px] transition
          ${active ? 'bg-navy-100 font-medium text-navy-900 dark:bg-white/10 dark:text-white' : 'hover:bg-navy-50 dark:hover:bg-white/5'}`}
      >
        <span className="min-w-0 flex-1 truncate bn" title={conv.title}>{conv.title}</span>
      </button>

      <button
        onClick={(e) => { e.stopPropagation(); setMenu((m) => !m) }}
        aria-label={`Options for ${conv.title}`}
        aria-expanded={menu}
        className={`absolute right-2 top-1.5 grid h-7 w-7 place-items-center rounded-lg transition
          ${menu ? 'bg-navy-200 dark:bg-white/15' : 'opacity-0 hover:bg-navy-200 group-hover/row:opacity-100 focus:opacity-100 dark:hover:bg-white/15'}`}
      >
        <MoreHorizontal size={14} />
      </button>

      {menu && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setMenu(false)} />
          <div className="absolute right-2 top-10 z-20 w-40 animate-fade-up overflow-hidden rounded-xl border bg-white py-1 shadow-lift fl-divider dark:bg-navy-900">
            <button
              onClick={() => { setMenu(false); setEditing(true) }}
              className="flex w-full items-center gap-2 px-3 py-2 text-[13px] hover:bg-navy-50 dark:hover:bg-white/5"
            >
              <Pencil size={13} /> Rename
            </button>
            <button
              onClick={() => { setMenu(false); onDelete(conv) }}
              className="flex w-full items-center gap-2 px-3 py-2 text-[13px] text-red-600 hover:bg-red-50 dark:hover:bg-red-500/10"
            >
              <Trash2 size={13} /> Delete
            </button>
            <p className="border-t px-3 py-1.5 text-[10px] fl-divider fl-muted">Updated {timeAgo(conv.updated_at)}</p>
          </div>
        </>
      )}
    </li>
  )
}

const NAV = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/history', label: 'Detection history', icon: Clock },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export default function Sidebar({
  collapsed, onToggleCollapse, mobileOpen, onCloseMobile,
  conversations = [], loading = false, onNewChat, onRename, onDelete,
}) {
  const { conversationId } = useParams()
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const [query, setQuery] = useState('')
  const [pendingDelete, setPendingDelete] = useState(null)
  const [deleting, setDeleting] = useState(false)

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return conversations
    return conversations.filter((c) => c.title?.toLowerCase().includes(q))
  }, [conversations, query])

  const groups = useMemo(() => groupByRecency(filtered), [filtered])

  const open = (id) => { navigate(`/c/${id}`); onCloseMobile?.() }

  const confirmDelete = async () => {
    setDeleting(true)
    try {
      await onDelete(pendingDelete.id)
      setPendingDelete(null)
    } finally {
      setDeleting(false)
    }
  }

  if (collapsed) {
    return (
      <aside className="hidden w-[60px] shrink-0 flex-col items-center gap-2 border-r py-3 fl-divider md:flex">
        <button onClick={onToggleCollapse} aria-label="Expand sidebar" className="fl-btn-ghost h-9 w-9 !px-0">
          <PanelLeftOpen size={17} />
        </button>
        <button onClick={onNewChat} aria-label="New chat" title="New chat" className="fl-btn h-9 w-9 bg-electric-600 text-white hover:bg-electric-700">
          <MessageSquarePlus size={16} />
        </button>
        <div className="mt-2 flex flex-col gap-1">
          {NAV.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              title={label}
              aria-label={label}
              className={({ isActive }) => `grid h-9 w-9 place-items-center rounded-xl transition ${isActive ? 'bg-navy-100 text-electric-600 dark:bg-white/10' : 'fl-muted hover:bg-navy-50 dark:hover:bg-white/5'}`}
            >
              <Icon size={16} />
            </NavLink>
          ))}
        </div>
        <div className="mt-auto"><ThemeToggle /></div>
      </aside>
    )
  }

  return (
    <>
<<<<<<< HEAD
=======
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      {mobileOpen && <div className="fixed inset-0 z-30 animate-fade-in bg-navy-950/50 backdrop-blur-sm md:hidden" onClick={onCloseMobile} />}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-[272px] shrink-0 flex-col border-r bg-white transition-transform duration-300 ease-out fl-divider dark:bg-navy-950
          md:static md:translate-x-0 ${mobileOpen ? 'translate-x-0' : '-translate-x-full'}`}
      >
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        <div className="flex items-center justify-between px-3 py-3">
          <Link to="/" onClick={onCloseMobile} className="rounded-lg px-1"><Wordmark size={24} /></Link>
          <div className="flex items-center gap-0.5">
            <button onClick={onToggleCollapse} aria-label="Collapse sidebar" className="fl-btn-ghost hidden h-8 w-8 !px-0 md:grid">
              <ChevronLeft size={16} />
            </button>
            <button onClick={onCloseMobile} aria-label="Close sidebar" className="fl-btn-ghost h-8 w-8 !px-0 md:hidden">
              <X size={16} />
            </button>
          </div>
        </div>

        <div className="space-y-2 px-3">
          <button onClick={() => { onNewChat(); onCloseMobile?.() }} className="fl-btn-primary w-full">
            <MessageSquarePlus size={16} /> New chat
          </button>

          <div className="relative">
            <Search size={14} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search conversations"
              aria-label="Search conversations"
              className="fl-input !py-2 pl-9 pr-8 text-[13px]"
            />
            {query && (
              <button onClick={() => setQuery('')} aria-label="Clear search" className="absolute right-2.5 top-1/2 -translate-y-1/2 fl-muted hover:text-navy-700">
                <X size={13} />
              </button>
            )}
          </div>
        </div>

<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        <nav className="fl-scroll mt-3 flex-1 overflow-y-auto pb-2" aria-label="Conversation history">
          {loading ? (
            <SkeletonList rows={6} />
          ) : !conversations.length ? (
            <div className="px-4 py-8 text-center">
              <p className="text-[13px] font-medium">No conversations yet</p>
              <p className="mt-1 text-xs fl-muted">Start a new chat to analyze your first article.</p>
            </div>
          ) : !filtered.length ? (
            <p className="px-4 py-8 text-center text-[13px] fl-muted">No conversations match “{query}”.</p>
          ) : (
            groups.map(([label, items]) => (
              <div key={label} className="mb-3">
                <p className="px-3.5 pb-1.5 text-[10.5px] font-semibold uppercase tracking-wide fl-muted">{label}</p>
                <ul className="space-y-0.5">
                  {items.map((c) => (
                    <Row
                      key={c.id}
                      conv={c}
                      active={String(c.id) === String(conversationId)}
                      onOpen={open}
                      onRename={onRename}
                      onDelete={setPendingDelete}
                    />
                  ))}
                </ul>
              </div>
            ))
          )}
        </nav>

<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        <div className="border-t px-3 py-2 fl-divider">
          <ul className="mb-2 space-y-0.5">
            {NAV.map(({ to, label, icon: Icon }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  onClick={onCloseMobile}
                  className={({ isActive }) => `flex items-center gap-2.5 rounded-xl px-2.5 py-2 text-[13px] transition
                    ${isActive ? 'bg-navy-100 font-medium text-navy-900 dark:bg-white/10 dark:text-white' : 'fl-muted hover:bg-navy-50 dark:hover:bg-white/5'}`}
                >
                  <Icon size={15} /> {label}
                </NavLink>
              </li>
            ))}
          </ul>

          <div className="flex items-center gap-2 rounded-xl px-1.5 py-1.5">
            <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-electric-600 text-[12px] font-semibold text-white">
              {(user?.username || '?').slice(0, 2).toUpperCase()}
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-[13px] font-medium">{user?.username}</p>
              <p className="truncate text-[11px] fl-muted">{user?.email}</p>
            </div>
            <ThemeToggle />
            <button onClick={logout} aria-label="Sign out" title="Sign out" className="fl-btn-ghost h-8 w-8 !px-0">
              <LogOut size={15} />
            </button>
          </div>
        </div>
      </aside>

      <ConfirmDialog
        open={!!pendingDelete}
        destructive
        busy={deleting}
        title="Delete this conversation?"
        description={`“${pendingDelete?.title ?? ''}” and its messages and analyses will be removed. This cannot be undone.`}
        confirmLabel="Delete"
        onConfirm={confirmDelete}
        onCancel={() => setPendingDelete(null)}
      />
    </>
  )
}
