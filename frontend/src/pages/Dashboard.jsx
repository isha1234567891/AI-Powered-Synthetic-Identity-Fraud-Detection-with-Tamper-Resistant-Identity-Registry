import React, { useState, useEffect } from 'react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Loader from '../components/common/Loader';
import Alert from '../components/common/Alert';
import RiskChart from '../components/dashboard/RiskChart';
import RecentActivity from '../components/dashboard/RecentActivity';
import { useNavigate } from 'react-router-dom';
import { getAllUsers, getAllTransactions, validateBlockchain } from '../services/api';

const Dashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState({
    totalUsers: 0,
    verifiedUsers: 0,
    totalTransactions: 0,
    approvalRate: 0,
    blockchainBlocks: 0,
    chainValid: null
  });
  const [riskData, setRiskData] = useState({ Low: 0, Medium: 0, High: 0, Critical: 0 });
  const [recentTransactions, setRecentTransactions] = useState([]);

  const fetchData = async () => {
    setLoading(true);
    setError(null);

    // Fetch users
    const usersResult = await getAllUsers();
    if (usersResult.success) {
      const userData = usersResult.data;
      setStats(prev => ({
        ...prev,
        totalUsers: userData.statistics.total,
        verifiedUsers: userData.statistics.verified
      }));
    } else {
      setError(usersResult.error);
    }

    // Fetch transactions
    const transactionsResult = await getAllTransactions(10);
    if (transactionsResult.success) {
      const txData = transactionsResult.data;
      setRecentTransactions(txData.transactions);
      
      // Calculate risk distribution from transactions
      const riskDist = { Low: 0, Medium: 0, High: 0, Critical: 0 };
      txData.transactions.forEach(tx => {
        if (tx.risk_level in riskDist) {
          riskDist[tx.risk_level]++;
        }
      });
      setRiskData(riskDist);
      
      setStats(prev => ({
        ...prev,
        totalTransactions: txData.statistics.total,
        approvalRate: txData.statistics.approval_rate
      }));
    }

    // Validate blockchain
    const chainResult = await validateBlockchain();
    if (chainResult.success) {
      setStats(prev => ({
        ...prev,
        blockchainBlocks: chainResult.data.chain_length,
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
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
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

  const buttonGroupStyle = {
    display: 'flex',
    gap: '1rem'
  };

  const transactionListStyle = {
    marginTop: '2rem'
  };

  const transactionItemStyle = {
    padding: '1rem',
    borderBottom: '1px solid #E5E7EB',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center'
  };

  if (loading) {
    return <Loader text="Loading dashboard..." />;
  }

  return (
    <div>
      <div style={headerStyle}>
        <h1 style={titleStyle}>Dashboard</h1>
        <div style={buttonGroupStyle}>
          <Button onClick={() => navigate('/registration')}>
            👤 Register User
          </Button>
          <Button onClick={() => navigate('/transaction')} variant="secondary">
            💳 New Transaction
          </Button>
        </div>
      </div>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      <div style={statsStyle}>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle()}>{stats.totalUsers}</div>
            <div style={statLabelStyle}>Total Users</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle('#10B981')}>{stats.verifiedUsers}</div>
            <div style={statLabelStyle}>Verified Users</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle()}>{stats.totalTransactions}</div>
            <div style={statLabelStyle}>Total Transactions</div>
          </div>
        </Card>
        <Card>
          <div style={statCardStyle}>
            <div style={statValueStyle(stats.approvalRate > 80 ? '#10B981' : '#F59E0B')}>
              {stats.approvalRate}%
            </div>
            <div style={statLabelStyle}>Approval Rate</div>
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
        
        {recentTransactions.length > 0 && (
          <Card title="Recent Transactions">
            <div style={transactionListStyle}>
              {recentTransactions.map((tx, idx) => (
                <div key={idx} style={transactionItemStyle}>
                  <div>
                    <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>
                      {tx.transaction_id}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6B7280' }}>
                      {tx.transaction_type} - ${tx.amount.toFixed(2)}
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{
                      fontWeight: '600',
                      color: tx.status === 'approved' ? '#10B981' : 
                             tx.status === 'review' ? '#F59E0B' : '#EF4444'
                    }}>
                      {tx.status.toUpperCase()}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6B7280' }}>
                      Risk: {tx.risk_level}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
