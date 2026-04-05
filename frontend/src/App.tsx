import { useState } from 'react'

import Dashboard from './pages/Dashboard'
import Editor from './pages/Editor'

export default function App() {
  const [page, setPage] = useState<'dashboard' | 'editor'>('dashboard')

  return page === 'dashboard' ? (
    <Dashboard onCreateProject={() => setPage('editor')} />
  ) : (
    <Editor onBack={() => setPage('dashboard')} />
  )
}
