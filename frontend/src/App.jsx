import { Navigate, Route, Routes } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import JobsPage from './pages/JobsPage.jsx'
import LeaderboardPage from './pages/LeaderboardPage.jsx'
import MatchPage from './pages/MatchPage.jsx'
import UploadPage from './pages/UploadPage.jsx'

export default function App() {
  return (
    <>
      <Navbar />
      <div className="container">
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/jobs" element={<JobsPage />} />
          <Route path="/match" element={<MatchPage />} />
          <Route path="/leaderboard" element={<LeaderboardPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </>
  )
}
