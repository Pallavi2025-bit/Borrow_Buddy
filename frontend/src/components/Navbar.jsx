import './Navbar.css';
import { Link } from 'react-router-dom';
import { Search, Menu } from 'lucide-react';

function Navbar() {
  return (
    <nav className="navbar">
      <h2>Borrow Buddy</h2>

      <div className="nav-links">
        <Link to="/">Home</Link>
        <Link to="/explore">Explore</Link>
        <Link to="/borrow">Borrow</Link>
        <Link to="/lend">Lend</Link>
      </div>

      <div className="nav-actions">
        <Search size={20} />
        <Link to="/login">Login</Link>
        <Link to="/signup">Sign Up</Link>
        <Menu size={24} />
      </div>
    </nav>
  );
}

export default Navbar;