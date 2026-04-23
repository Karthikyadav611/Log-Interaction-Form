import './Navbar.css';

function Navbar() {
  return (
    <header className="navbar">
      <div>
        <p className="navbar-kicker">Healthcare CRM</p>
        <h1>AI CRM - HCP Module</h1>
      </div>
      <div className="navbar-meta">
        <span className="navbar-badge">AI Enabled</span>
        <span className="navbar-subtext">Interaction Logger Dashboard</span>
      </div>
    </header>
  );
}

export default Navbar;
