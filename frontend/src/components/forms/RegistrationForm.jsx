import React, { useState } from 'react';
import FormField from './FormField';
import TransactionInput from './TransactionInput';
import Button from '../common/Button';
import Alert from '../common/Alert';
import Loader from '../common/Loader';
import { useForm } from '../../hooks/useForm';
import { registerIdentity } from '../../services/api';
import {
  validateEmail,
  validatePhone,
  validatePAN,
  validateIP,
  validateDeviceId,
  validateName,
  validateAmount,
  validateBalance,
  validateTransactionType,
  validateRecipientId
} from '../../utils/validation';

const RegistrationForm = ({ onSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const initialValues = {
    name: '',
    email: '',
    phone: '',
    pan: '',
    device_id: '',
    ip_address: '',
    // PaySim transaction fields — names match backend exactly
    user_id: '',           // maps to nameOrig in PaySim
    recipient_id: '',      // maps to nameDest in PaySim
    transaction_type: 'PAYMENT',
    amount: '',
    oldbalanceOrg: '',
    newbalanceOrig: ''
  };

  const validateForm = (values) => {
    const errors = {};

    if (!validateName(values.name))
      errors.name = 'Name must be at least 2 characters';
    if (!validateEmail(values.email))
      errors.email = 'Invalid email format';
    if (!validatePhone(values.phone))
      errors.phone = 'Phone must be exactly 10 digits';
    if (!validatePAN(values.pan))
      errors.pan = 'PAN must be exactly 10 alphanumeric characters';
    if (!validateDeviceId(values.device_id))
      errors.device_id = 'Invalid device ID format';
    if (!validateIP(values.ip_address))
      errors.ip_address = 'Invalid IP address format';
    if (!validateAmount(values.amount))
      errors.amount = 'Amount must be a non-negative number';
    if (!validateBalance(values.oldbalanceOrg))
      errors.oldbalanceOrg = 'Opening balance must be a non-negative number';
    if (!validateBalance(values.newbalanceOrig))
      errors.newbalanceOrig = 'Closing balance must be a non-negative number';
    if (!validateTransactionType(values.transaction_type))
      errors.transaction_type = 'Invalid transaction type';
    if (!validateRecipientId(values.recipient_id))
      errors.recipient_id = 'Recipient ID must be alphanumeric (3-20 characters)';

    return errors;
  };

  const { values, errors, touched, handleChange, handleBlur, validate, reset } = useForm(
    initialValues,
    validateForm
  );

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validate()) {
      setError('Please fix all validation errors');
      return;
    }

    setLoading(true);
    setError(null);

    // Build payload matching backend field names exactly
    const payload = {
      name: values.name,
      email: values.email,
      phone: values.phone,
      pan: values.pan,
      device_id: values.device_id,
      ip_address: values.ip_address,
      user_id: values.user_id || values.name.replace(/\s+/g, '').toUpperCase(),
      recipient_id: values.recipient_id || '',
      transaction_type: values.transaction_type,
      amount: parseFloat(values.amount),
      oldbalanceOrg: parseFloat(values.oldbalanceOrg),
      newbalanceOrig: parseFloat(values.newbalanceOrig)
    };

    const result = await registerIdentity(payload);

    setLoading(false);

    if (result.success) {
      onSuccess(result.data);
      reset();
    } else {
      setError(result.error);
    }
  };

  const formStyle = {
    backgroundColor: '#FFFFFF',
    padding: '2rem',
    borderRadius: '0.75rem',
    boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)',
    border: '1px solid #E5E7EB'
  };

  const sectionStyle = { marginBottom: '2rem' };

  const sectionTitleStyle = {
    fontSize: '1.125rem',
    fontWeight: '600',
    color: '#111827',
    marginBottom: '1rem',
    paddingBottom: '0.5rem',
    borderBottom: '2px solid #E5E7EB'
  };

  const buttonGroupStyle = {
    display: 'flex',
    gap: '1rem',
    marginTop: '2rem'
  };

  if (loading) return <Loader text="Analyzing identity for fraud..." />;

  return (
    <form onSubmit={handleSubmit} style={formStyle}>
      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      <div style={sectionStyle}>
        <h3 style={sectionTitleStyle}>Personal Information</h3>
        <FormField
          label="Full Name"
          name="name"
          value={values.name}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.name && errors.name}
          placeholder="John Doe"
          required
        />
        <FormField
          label="Email Address"
          name="email"
          type="email"
          value={values.email}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.email && errors.email}
          placeholder="john.doe@example.com"
          required
        />
        <FormField
          label="Phone Number"
          name="phone"
          value={values.phone}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.phone && errors.phone}
          placeholder="1234567890 (10 digits)"
          required
        />
        <FormField
          label="PAN Number"
          name="pan"
          value={values.pan}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.pan && errors.pan}
          placeholder="ABCDE1234F"
          required
        />
      </div>

      <div style={sectionStyle}>
        <h3 style={sectionTitleStyle}>Device Information</h3>
        <FormField
          label="Device ID"
          name="device_id"
          value={values.device_id}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.device_id && errors.device_id}
          placeholder="device_12345"
          required
        />
        <FormField
          label="IP Address"
          name="ip_address"
          value={values.ip_address}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.ip_address && errors.ip_address}
          placeholder="192.168.1.1"
          required
        />
      </div>

      <div style={sectionStyle}>
        <h3 style={sectionTitleStyle}>Transaction Details</h3>
        <FormField
          label="User ID (nameOrig)"
          name="user_id"
          value={values.user_id}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.user_id && errors.user_id}
          placeholder="e.g. C1231006815 (leave blank to auto-generate)"
        />
        <FormField
          label="Recipient ID (nameDest)"
          name="recipient_id"
          value={values.recipient_id}
          onChange={handleChange}
          onBlur={handleBlur}
          error={touched.recipient_id && errors.recipient_id}
          placeholder="e.g. C1305486145 (optional - who receives the money)"
        />
        <TransactionInput
          values={values}
          errors={errors}
          touched={touched}
          handleChange={handleChange}
          handleBlur={handleBlur}
        />
      </div>

      <div style={buttonGroupStyle}>
        <Button type="submit" fullWidth>
          Analyze for Fraud
        </Button>
        <Button type="button" variant="secondary" onClick={reset}>
          Reset Form
        </Button>
      </div>
    </form>
  );
};

export default RegistrationForm;
