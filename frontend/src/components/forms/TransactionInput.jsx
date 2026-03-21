import React from 'react';
import FormField from './FormField';

const TRANSACTION_TYPES = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'CASH_IN', 'DEBIT'];

const selectStyle = {
  width: '100%',
  padding: '0.625rem 0.75rem',
  fontSize: '0.875rem',
  border: '1px solid #D1D5DB',
  borderRadius: '0.5rem',
  backgroundColor: '#FFFFFF',
  color: '#111827',
  marginBottom: '1rem'
};

const labelStyle = {
  display: 'block',
  fontSize: '0.875rem',
  fontWeight: '600',
  color: '#374151',
  marginBottom: '0.375rem'
};

const TransactionInput = ({ values, errors, touched, handleChange, handleBlur }) => {
  return (
    <div>
      <div>
        <label style={labelStyle}>
          Transaction Type <span style={{ color: '#EF4444' }}>*</span>
        </label>
        <select
          name="transaction_type"
          value={values.transaction_type}
          onChange={(e) => handleChange('transaction_type', e.target.value)}
          onBlur={(e) => handleBlur('transaction_type')}
          style={selectStyle}
        >
          {TRANSACTION_TYPES.map(t => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
        {touched.transaction_type && errors.transaction_type && (
          <p style={{ color: '#EF4444', fontSize: '0.75rem', marginTop: '-0.75rem', marginBottom: '1rem' }}>
            {errors.transaction_type}
          </p>
        )}
      </div>

      <FormField
        label="Transaction Amount"
        name="amount"
        type="number"
        value={values.amount}
        onChange={handleChange}
        onBlur={handleBlur}
        error={touched.amount && errors.amount}
        placeholder="e.g. 5000"
        required
      />

      <FormField
        label="Sender Opening Balance (oldbalanceOrg)"
        name="oldbalanceOrg"
        type="number"
        value={values.oldbalanceOrg}
        onChange={handleChange}
        onBlur={handleBlur}
        error={touched.oldbalanceOrg && errors.oldbalanceOrg}
        placeholder="e.g. 20000"
        required
      />

      <FormField
        label="Sender Closing Balance (newbalanceOrig)"
        name="newbalanceOrig"
        type="number"
        value={values.newbalanceOrig}
        onChange={handleChange}
        onBlur={handleBlur}
        error={touched.newbalanceOrig && errors.newbalanceOrig}
        placeholder="e.g. 15000"
        required
      />
    </div>
  );
};

export default TransactionInput;
