import { NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <NavLink to="/" className="brand">
          📄 Resume Matcher
        </NavLink>
        <span className="spacer" />
        <NavLink to="/" end>
          Upload
        </NavLink>
        <NavLink to="/jobs">Jobs</NavLink>
        <NavLink to="/match">Match</NavLink>
        <NavLink to="/leaderboard">Leaderboard</NavLink>
      </div>
    </nav>
  )
}
