import { useState } from 'react'
import RunView from './views/RunView'
import ReviewView from './views/ReviewView'
import TuningView from './views/TuningView'
import SystemView from './views/SystemView'
import './App.css'

type View = 'run' | 'review' | 'tuning' | 'system'

function App() {
  const [currentView, setCurrentView] = useState<View>('run')

  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">dotmark-qa HMI</div>
        <div className="nav-tabs">
          <button
            className={currentView === 'run' ? 'active' : ''}
            onClick={() => setCurrentView('run')}
          >
            Run
          </button>
          <button
            className={currentView === 'review' ? 'active' : ''}
            onClick={() => setCurrentView('review')}
          >
            Review
          </button>
          <button
            className={currentView === 'tuning' ? 'active' : ''}
            onClick={() => setCurrentView('tuning')}
          >
            Tuning
          </button>
          <button
            className={currentView === 'system' ? 'active' : ''}
            onClick={() => setCurrentView('system')}
          >
            System
          </button>
        </div>
      </nav>

      <main className="main-content">
        {currentView === 'run' && <RunView />}
        {currentView === 'review' && <ReviewView />}
        {currentView === 'tuning' && <TuningView />}
        {currentView === 'system' && <SystemView />}
      </main>
    </div>
  )
}

export default App
