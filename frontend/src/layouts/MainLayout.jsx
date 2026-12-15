import { useEffect, useState } from 'react'
import { Outlet, useParams } from 'react-router-dom'
import Sidebar from '../components/Sidebar.jsx'
import useChat from '../hooks/useChat.js'
import { storageGet, storageSet } from '../utils/storage.js'

const COLLAPSE_KEY = 'fakelens.sidebar.collapsed'

<<<<<<< HEAD
=======




>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function MainLayout() {
  const { conversationId } = useParams()
  const chat = useChat(conversationId)

  const [collapsed, setCollapsed] = useState(() => storageGet(COLLAPSE_KEY) === '1')
  const [mobileOpen, setMobileOpen] = useState(false)

  useEffect(() => { storageSet(COLLAPSE_KEY, collapsed ? '1' : '0') }, [collapsed])
  useEffect(() => { setMobileOpen(false) }, [conversationId])

  return (
    <div className="flex h-full overflow-hidden">
      <Sidebar
        collapsed={collapsed}
        onToggleCollapse={() => setCollapsed((c) => !c)}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
        conversations={chat.conversations}
        loading={chat.loadingConversations}
        onNewChat={chat.newChat}
        onRename={chat.renameConversation}
        onDelete={chat.deleteConversation}
      />
      <div className="flex min-w-0 flex-1 flex-col">
        <Outlet context={{ chat, openSidebar: () => setMobileOpen(true) }} />
      </div>
    </div>
  )
}
