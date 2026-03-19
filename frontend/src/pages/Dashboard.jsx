import React, { useState, useEffect } from 'react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Loader from '../components/common/Loader';
import Alert from '../components/common/Alert';
import RiskChart from '../components/dashboard/RiskChart';
import RecentActivity from '../components/dashboard/RecentActivity';
import { useNavigate } from 'react-router-dom';
import { getIdentities, validateBlockchain } from '../services/api';

const Dashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState({
    totalIdentities: 0,
    fraudRate: 0,
    blockchainBlocks: 0,
    chainValid: null
  });
  const [riskData, setRiskData] = useState({ Low: 0, Medium: 0, High: 0, Critical: 0 });
  const [recentIdentities, setRecentIdentities] = useState([]);

  const fetchData = async () => {
    setLoading(true);
    setError(null);

    // Fetch identities
    const identitiesResult = await getIdentities();
    
    if (identitiesResult.success) {
      const data = identitiesResult.data;
      setRiskData(data.risk_distribution);
      setRecentIdentities(data.identities.reverse().slice(0, 5)); // Top 5
      
      // Calculate fraud rate (High + Critical)
      const fraudCount = (data.risk_distribution.High || 0) + (data.risk_distribution.Critical || 0);
      const fraudRate = data.total_count > 0 ? ((fraudCount / data.total_count) * 100).toFixed(1) : 0;
      
      setStats(prev => ({
        ...prev,
        totalIdentities: data.total_count,
        fraudRate: fraudRate,
        blockchainBlocks: data.total_count
      }));
    } else {
      setError(identitiesResult.error);
    }

    // Validate blockchain
    const chainResult = await validateBlockchain();
    if (chainResult.success) {
      setStats(prev => ({
        ...prev,
        chainValid: chainResult.data.valid
      }));
    }

    setLoading(false);
  };

  useEffect(() => {
    fetchData();
  }, []);

  const headerStyle = {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '2rem'
  };

  const titleStyle = {
    fontSize: '2rem',
    fontWeight: '700',
    color: '#111827'
  };

  const statsStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: '1.5rem',
    marginBottom: '2rem'
  };

  const statCardStyle = {
    textAlign: 'center',
    padding: '1rem'
  };

  const statValueStyle = (color = '#1E40AF') => ({
    fontSize: '2.5rem',
    fontWeight: '700',
    color: color,
    marginBottom: '0.5rem'
  });

  const statLabelStyle = {
    fontSize: '0.875rem',
    color: '#6B7280',
    textTransform: 'uppercase',
    letterSpacing: '0.05em'
  };

  if (loading) {
    return <Loader text="Loading dashboard..." />;
  }

  return (
    <div>
      <div style={headerStyle}>
        <h1 style={titleStyle}>Dashboard</h1>
        <Button onClick={() => navigate('/register')}>
          🔍 Analyze New Identity
        </Button>
      </div>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      <div style={statsStyle}>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle()}>{stats.totalIdentities}</div>
            <div style={statLabelStyle}>Total Identities</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle(stats.fraudRate > 20 ? '#EF4444' : '#F59E0B')}>
              {stats.fraudRate}%
            </div>
            <div style={statLabelStyle}>Fraud Rate</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle()}>{stats.blockchainBlocks}</div>
            <div style={statLabelStyle}>Blockchain Blocks</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle(stats.chainValid ? '#10B981' : '#EF4444')}>
              {stats.chainValid === null ? '...' : stats.chainValid ? '✓' : '✗'}
            </div>
            <div style={statLabelStyle}>Chain Status</div>
          </div>
        </Card>
      </div>

      <div style={{ display: 'grid', gap: '1.5rem' }}>
        <RiskChart data={riskData} />
        <RecentActivity identities={recentIdentities} />
      </div>
    </div>
  );
};

export default Dashboard;
