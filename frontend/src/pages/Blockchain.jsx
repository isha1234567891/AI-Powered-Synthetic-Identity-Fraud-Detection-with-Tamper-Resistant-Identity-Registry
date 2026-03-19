import React, { useState, useEffect } from 'react';
import BlockchainStatus from '../components/dashboard/BlockchainStatus';
import RiskChart from '../components/dashboard/RiskChart';
import RecentActivity from '../components/dashboard/RecentActivity';
import Loader from '../components/common/Loader';
import Alert from '../components/common/Alert';
import { getIdentities } from '../services/api';

const Blockchain = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [riskData, setRiskData] = useState({ Low: 0, Medium: 0, High: 0, Critical: 0 });
  const [recentIdentities, setRecentIdentities] = useState([]);

  const fetchData = async () => {
    setLoading(true);
    setError(null);

    const result = await getIdentities();

    if (result.success) {
      setRiskData(result.data.risk_distribution);
      setRecentIdentities(result.data.identities.reverse()); // Most recent first
    } else {
      setError(result.error);
    }

    setLoading(false);
  };

  useEffect(() => {
    fetchData();
  }, []);

  const titleStyle = {
    fontSize: '2rem',
    fontWeight: '700',
    color: '#111827',
    marginBottom: '0.5rem'
  };

  const subtitleStyle = {
    fontSize: '1rem',
    color: '#6B7280',
    marginBottom: '2rem'
  };

  const gridStyle = {
    display: 'grid',
    gap: '1.5rem',
    marginBottom: '1.5rem'
  };

  if (loading) {
    return <Loader text="Loading blockchain data..." />;
  }

  return (
    <div>
      <h1 style={titleStyle}>Blockchain Explorer</h1>
      <p style={subtitleStyle}>
        Validate blockchain integrity and view identity registry statistics
      </p>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      <div style={gridStyle}>
        <BlockchainStatus />
        
        <RiskChart data={riskData} />
        
        <RecentActivity identities={recentIdentities} />
      </div>
    </div>
  );
};

export default Blockchain;
