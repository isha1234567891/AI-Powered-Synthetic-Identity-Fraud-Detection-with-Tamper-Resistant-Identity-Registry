import React, { useState } from 'react';
import Card from '../components/common/Card';
import FormField from '../components/forms/FormField';
import Button from '../components/common/Button';
import Alert from '../components/common/Alert';
import Loader from '../components/common/Loader';
import RiskBadge from '../components/results/RiskBadge';
import { submitTransaction } from '../services/api';
import { validateAmount, validateBalance, validateTransactionType } from '../utils/validation';

const Transaction = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [formData, setFormData] = useState({
    user_id: '',
    transaction_type: 'PAYMENT',
    amount: '',
    oldbalanceOrg: '',
    newbalanceOrig: '',
    recipient_id: ''
  });
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  const handleChange = (name, value) => {
    setFormData(prev => ({ ...prev, [name]: value }));
    
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  const handleBlur = (name) => {
    setTouched(prev => ({ ...prev, [name]: true }));
    validateField(name, formData[name]);
  };

  const validateField = (name, value) => {
    let error = '';
    
    switch (name) {
      case 'user_id':
        if (!value || value.trim().length === 0) error = 'User ID is required';
        break;
      case 'amount':
        if (!validateAmount(value)) error = 'Amount must be a positive number';
        break;
      case 'oldbalanceOrg':
        if (!validateBalance(value)) error = 'Balance must be a non-negative number';
        break;
      case 'newbalanceOrig':
        if (!validateBalance(value)) error = 'Balance must be a non-negative number';
        break;
      case 'transaction_type':
        if (!validateTransactionType(value)) error = 'Invalid transaction type';
        break;
      default:
        break;
    }
    
    setErrors(prev => ({ ...prev, [name]: error }));
    return !error;
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.user_id || formData.user_id.trim().length === 0) {
      newErrors.user_id = 'User ID is required';
    }
    if (!validateAmount(formData.amount)) {
      newErrors.amount = 'Amount must be a positive number';
    }
    if (!validateBalance(formData.oldbalanceOrg)) {
      newErrors.oldbalanceOrg = 'Balance must be a non-negative number';
    }
    if (!validateBalance(formData.newbalanceOrig)) {
      newErrors.newbalanceOrig = 'Balance must be a non-negative number';
    }
    if (!validateTransactionType(formData.transaction_type)) {
      newErrors.transaction_type = 'Invalid transaction type';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      setError('Please fix all validation errors');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    const payload = {
      user_id: formData.user_id.trim(),
      transaction_type: formData.transaction_type,
      amount: parseFloat(formData.amount),
      oldbalanceOrg: parseFloat(formData.oldbalanceOrg),
      newbalanceOrig: parseFloat(formData.newbalanceOrig),
      recipient_id: formData.recipient_id.trim() || ''
    };

    const response = await submitTransaction(payload);

    setLoading(false);

    if (response.success) {
      setResult(response.data);
    } else {
      setError(response.error);
    }
  };

  const handleReset = () => {
    setFormData({
      user_id: '',
      transaction_type: 'PAYMENT',
      amount: '',
      oldbalanceOrg: '',
      newbalanceOrig: '',
      recipient_id: ''
    });
    setErrors({});
    setTouched({});
    setError(null);
    setResult(null);
  };

  const headerStyle = {
    marginBottom: '2rem'
  };

  const titleStyle = {
    fontSize: '2rem',
    fontWeight: '700',
    color: '#111827',
    marginBottom: '0.5rem'
  };

  const subtitleStyle = {
    fontSize: '1rem',
    color: '#6B7280'
  };

  const formStyle = {
    display: 'grid',
    gap: '1rem'
  };

  const buttonGroupStyle = {
    display: 'flex',
    gap: '1rem',
    marginTop: '1rem'
  };

  const resultCardStyle = {
    marginTop: '2rem'
  };

  const resultHeaderStyle = {
    textAlign: 'center',
    marginBottom: '2rem'
  };

  const iconStyle = {
    fontSize: '4rem',
    marginBottom: '1rem'
  };

  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '1rem',
    marginBottom: '2rem'
  };

  const metricStyle = {
    textAlign: 'center',
    padding: '1rem',
    backgroundColor: '#F9FAFB',
    borderRadius: '0.5rem'
  };

  const metricValueStyle = {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#1E40AF',
    marginBottom: '0.25rem'
  };

  const metricLabelStyle = {
    fontSize: '0.75rem',
    color: '#6B7280',
    textTransform: 'uppercase'
  };

  const detailRowStyle = {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '0.75rem',
    borderBottom: '1px solid #E5E7EB'
  };

  if (loading) return <Loader text="Processing transaction..." />;

  return (
    <div>
      <div style={headerStyle}>
        <h1 style={titleStyle}>Submit Transaction</h1>
        <p style={subtitleStyle}>
          Process a transaction with real-time fraud detection
        </p>
      </div>

      {error && (
        <Alert 
          type="error" 
          message={error}
          onClose={() => setError(null)} 
        />
      )}

      {!result && (
        <Card>
          <form onSubmit={handleSubmit} style={formStyle}>
            <FormField
              label="User ID"
              name="user_id"
              value={formData.user_id}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.user_id && errors.user_id}
              placeholder="USER_12345678"
              required
            />

            <div>
              <label style={{ 
                display: 'block', 
                fontSize: '0.875rem', 
                fontWeight: '500', 
                color: '#374151',
                marginBottom: '0.5rem'
              }}>
                Transaction Type <span style={{ color: '#EF4444' }}>*</span>
              </label>
              <select
                name="transaction_type"
                value={formData.transaction_type}
                onChange={(e) => handleChange('transaction_type', e.target.value)}
                onBlur={() => handleBlur('transaction_type')}
                style={{
                  width: '100%',
                  padding: '0.75rem',
                  border: '1px solid #D1D5DB',
                  borderRadius: '0.5rem',
                  fontSize: '1rem'
                }}
              >
                <option value="PAYMENT">PAYMENT</option>
                <option value="TRANSFER">TRANSFER</option>
                <option value="CASH_OUT">CASH_OUT</option>
                <option value="CASH_IN">CASH_IN</option>
                <option value="DEBIT">DEBIT</option>
              </select>
            </div>

            <FormField
              label="Amount"
              name="amount"
              type="number"
              step="0.01"
              value={formData.amount}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.amount && errors.amount}
              placeholder="5000.00"
              required
            />

            <FormField
              label="Opening Balance"
              name="oldbalanceOrg"
              type="number"
              step="0.01"
              value={formData.oldbalanceOrg}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.oldbalanceOrg && errors.oldbalanceOrg}
              placeholder="100000.00"
              required
            />

            <FormField
              label="Closing Balance"
              name="newbalanceOrig"
              type="number"
              step="0.01"
              value={formData.newbalanceOrig}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.newbalanceOrig && errors.newbalanceOrig}
              placeholder="95000.00"
              required
            />

            <FormField
              label="Recipient ID (Optional)"
              name="recipient_id"
              value={formData.recipient_id}
              onChange={handleChange}
              onBlur={handleBlur}
              placeholder="C1000086512"
            />

            <div style={buttonGroupStyle}>
              <Button type="submit" fullWidth>
                Submit Transaction
              </Button>
              <Button type="button" variant="secondary" onClick={handleReset}>
                Reset
              </Button>
            </div>
          </form>
        </Card>
      )}

      {result && (
        <div style={resultCardStyle}>
          <Card>
            <div style={resultHeaderStyle}>
              <div style={iconStyle}>
                {result.status === 'approved' ? '✅' : 
                 result.status === 'review' ? '⚠️' : '🚨'}
              </div>
              <h2 style={{ fontSize: '1.5rem', fontWeight: '700', marginBottom: '1rem' }}>
                Transaction {result.status === 'approved' ? 'Approved' : 
                           result.status === 'review' ? 'Under Review' : 'Rejected'}
              </h2>
              <RiskBadge riskLevel={result.risk_level} size="large" />
            </div>

            <div style={gridStyle}>
              <div style={metricStyle}>
                <div style={metricValueStyle}>{result.fraud_score}%</div>
                <div style={metricLabelStyle}>Fraud Score</div>
              </div>
              <div style={metricStyle}>
                <div style={metricValueStyle}>{result.score_breakdown.ml_fraud_probability}%</div>
                <div style={metricLabelStyle}>ML Score</div>
              </div>
              <div style={metricStyle}>
                <div style={metricValueStyle}>{result.score_breakdown.identity_behavior_score}%</div>
                <div style={metricLabelStyle}>Behavior Score</div>
              </div>
              <div style={metricStyle}>
                <div style={metricValueStyle}>{result.score_breakdown.network_propagation_score}%</div>
                <div style={metricLabelStyle}>Network Score</div>
              </div>
            </div>

            <div style={detailRowStyle}>
              <span style={{ fontWeight: '600' }}>Transaction ID:</span>
              <span style={{ fontFamily: 'monospace' }}>{result.transaction_id}</span>
            </div>
            <div style={detailRowStyle}>
              <span style={{ fontWeight: '600' }}>Status:</span>
              <span style={{ 
                fontWeight: '600',
                color: result.status === 'approved' ? '#10B981' : 
                       result.status === 'review' ? '#F59E0B' : '#EF4444'
              }}>
                {result.status.toUpperCase()}
              </span>
            </div>
            <div style={{ ...detailRowStyle, borderBottom: 'none' }}>
              <span style={{ fontWeight: '600' }}>Decision:</span>
              <span>{result.explanations.decision}</span>
            </div>

            {result.explanations.transaction_fraud && result.explanations.transaction_fraud.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <h3 style={{ fontSize: '1rem', fontWeight: '600', marginBottom: '0.5rem' }}>
                  Fraud Indicators:
                </h3>
                <ul style={{ listStyle: 'none', padding: 0 }}>
                  {result.explanations.transaction_fraud.map((reason, idx) => (
                    <li key={idx} style={{
                      padding: '0.5rem',
                      marginBottom: '0.5rem',
                      backgroundColor: '#FEE2E2',
                      borderLeft: '3px solid #EF4444',
                      borderRadius: '0.25rem',
                      fontSize: '0.875rem'
                    }}>
                      {reason}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div style={{ marginTop: '2rem', textAlign: 'center' }}>
              <Button onClick={handleReset}>
                Submit Another Transaction
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
};

export default Transaction;
