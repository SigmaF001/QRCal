import { useCallback, useEffect, useState } from 'react'
import { listHistory } from '../api/client'
import AboutCard from '../components/AboutCard'
import Analyzer from '../components/analyzer/Analyzer'
import Hero from '../components/Hero'
import RecentHistory from '../components/history/RecentHistory'
import './pages.css'

export default function HomePage() {
  const [recent, setRecent] = useState([])

  const loadRecent = useCallback(() => {
    listHistory(3)
      .then(setRecent)
      .catch(() => setRecent([]))
  }, [])

  useEffect(loadRecent, [loadRecent])

  return (
    <div className="page">
      <Hero />
      <div className="home-grid">
        <Analyzer onSaved={loadRecent} />
        <div className="home-side">
          <RecentHistory items={recent} />
          <AboutCard />
        </div>
      </div>
    </div>
  )
}
