import './App.css';
import Navbar from './components/Navbar';
import { Search } from 'lucide-react';
import { Link } from 'react-router-dom';

function App() {
  const categories = [
    { icon: '🏏', name: 'Sports' },
    { icon: '💻', name: 'Electronic Gadgets' },
    { icon: '🩹', name: 'Health & First Aid' },
    { icon: '📐', name: 'Drawing Instruments' },
  ];

  return (
    <div className="app">
      <Navbar />

      {/* Hero Section */}
      <section className="hero">
        <div className="hero-content">
          <span className="hero-tag">
            SHARE MORE, SPEND LESS
          </span>

          <h1>
            Borrow What You Need,
            <span> Lend What You Have.</span>
          </h1>

          <p>
            Find useful items around you or earn by lending
            things you don't use every day.
          </p>

          <div className="search-box">
            <Search size={22} />

            <input
              type="text"
              placeholder="What are you looking for?"
            />

            <Link to="/explore" className="search-btn">
              Search
            </Link>
          </div>

          <Link to="/explore" className="explore-btn">
            Explore Items →
          </Link>
        </div>
      </section>

      {/* Categories Section */}
      <section className="section container">
        <h2>Explore Categories</h2>

        <p className="section-subtitle">
          Find everything you need in one place.
        </p>

        <div className="category-grid">
          {categories.map((category) => (
            <Link
              to="/explore"
              className="category-card"
              key={category.name}
            >
              <span>{category.icon}</span>

              <h3>{category.name}</h3>
            </Link>
          ))}
        </div>
      </section>

      {/* How It Works Section */}
      <section className="section container">
        <h2>How Borrow Buddy Works</h2>

        <div className="steps-grid">
          <div className="step-card">
            <span>🔍</span>

            <h3>Find Items</h3>

            <p>
              Search for items you need nearby.
            </p>
          </div>

          <div className="step-card">
            <span>🤝</span>

            <h3>Connect</h3>

            <p>
              Connect with people who have those items.
            </p>
          </div>

          <div className="step-card">
            <span>✨</span>

            <h3>Borrow & Share</h3>

            <p>
              Borrow easily or lend your unused items.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}

export default App;