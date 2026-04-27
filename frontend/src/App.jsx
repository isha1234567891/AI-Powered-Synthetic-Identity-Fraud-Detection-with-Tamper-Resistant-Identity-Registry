import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import Dashboard from './pages/Dashboard';
import Registration from './pages/Registration';
import Transaction from './pages/Transaction';
import Register from './pages/Register';
import Blockchain from './pages/Blockchain';
import './App.css';

function App() {
  const appStyle = {
    display: 'flex',
    flexDirection: 'column',
    minHeight: '100vh',
    backgroundColor: '#F9FAFB'
  };

  const mainStyle = {
    flex: 1,
    maxWidth: '1200px',
    width: '100%',
    margin: '0 auto',
    padding: '2rem'
  };

  return (
    <Router>
      <div style={appStyle}>
        <Navbar />
        <main style={mainStyle}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/registration" element={<Registration />} />
            <Route path="/transaction" element={<Transaction />} />
            <Route path="/register" element={<Register />} />
            <Route path="/blockchain" element={<Blockchain />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </Router>
  );
}

export default App;
