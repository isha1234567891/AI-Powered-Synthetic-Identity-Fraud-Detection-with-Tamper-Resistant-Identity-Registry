import React, { useState, useEffect, useRef } from 'react';
import Card from '../components/common/Card';
import FormField from '../components/forms/FormField';
import Button from '../components/common/Button';
import Alert from '../components/common/Alert';
import Loader from '../components/common/Loader';
import { useNavigate } from 'react-router-dom';
import { registerUser } from '../services/api';
import Webcam from 'react-webcam';
import axios from 'axios';
import {
  validateEmail,
  validatePhone,
  validatePAN,
  validateName
} from '../utils/validation';

const Registration = () => {
  const navigate = useNavigate();
  
  // Registration state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [registrationSuccess, setRegistrationSuccess] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    pan: '',
    ip_address: '127.0.0.1'
  });
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  // Verification state
  const [userId, setUserId] = useState(null);
  const [identityData, setIdentityData] = useState(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [livenessStep, setLivenessStep] = useState(0);
  const [livenessInstructions] = useState(['Look Up', 'Look Down', 'Look Left', 'Look Right']);
  const [faceImage, setFaceImage] = useState(null);
  const webcamRef = useRef(null);
  const [signatureImage, setSignatureImage] = useState(null);
  const [verifying, setVerifying] = useState(false);
  const [verificationResult, setVerificationResult] = useState(null);
  const [verificationError, setVerificationError] = useState(null);

  const handleChange = (name, value) => {
    setFormData(prev => ({ ...prev, [name]: value }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  const handleBlur = (name) => {
    setTouched(prev => ({ ...prev, [name]: true }));
    validateField(name, formData[name]);
  };

  // Liveness detection timer
  useEffect(() => {
    if (cameraActive && livenessStep < livenessInstructions.length) {
      const timer = setTimeout(() => {
        setLivenessStep(prev => prev + 1);
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [cameraActive, livenessStep, livenessInstructions.length]);

  const startCamera = () => {
    setCameraActive(true);
    setLivenessStep(0);
  };

  const captureFace = () => {
    const imageSrc = webcamRef.current.getScreenshot();
    setFaceImage(imageSrc);
    setCameraActive(false);
  };

  const handleSignatureUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setSignatureImage(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleFinalVerification = async () => {
    setVerifying(true);
    setVerificationError(null);
    setVerificationResult(null);

    try {
      const response = await axios.post('http://127.0.0.1:5000/final-verify', {
        user_id: userId,
        face_image: faceImage,
        signature_image: signatureImage
      });

      setVerificationResult(response.data);
    } catch (err) {
      setVerificationError(err.response?.data?.message || 'Verification failed');
    } finally {
      setVerifying(false);
    }
  };



  const validateField = (name, value) => {
    let error = '';
    
    switch (name) {
      case 'name':
        if (!validateName(value)) error = 'Name must be 2-100 characters';
        break;
      case 'email':
        if (!validateEmail(value)) error = 'Invalid email format';
        break;
      case 'phone':
        if (!validatePhone(value)) error = 'Phone must be 10 digits';
        break;
      case 'pan':
        if (!validatePAN(value)) error = 'PAN must be 10 alphanumeric characters';
        break;

      default:
        break;
    }
    
    setErrors(prev => ({ ...prev, [name]: error }));
    return !error;
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!validateName(formData.name)) newErrors.name = 'Name must be 2-100 characters';
    if (!validateEmail(formData.email)) newErrors.email = 'Invalid email format';
    if (!validatePhone(formData.phone)) newErrors.phone = 'Phone must be 10 digits';
    if (!validatePAN(formData.pan)) newErrors.pan = 'PAN must be 10 alphanumeric characters';
    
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
    setRegistrationSuccess(null);

    const result = await registerUser(formData);

    setLoading(false);

    if (result.success) {
      const data = result.data;
      
      // Store user_id and identity data for verification step
      setUserId(data.user_id);
      setIdentityData({
        name: formData.name,
        email: formData.email,
        identity_validation_score: data.identity_validation_score,
        identity_status: data.identity_status,
        verification: data.identity_verification,
        device_id: data.device_id,
        did: data.did
      });
      
      setRegistrationSuccess({
        message: data.message,
        user_id: data.user_id,
        status: data.identity_status,
        verification: data.identity_verification,
        device_id: data.device_id,
        did: data.did
      });
    } else {
      setError({ message: result.error });
    }
  };

  const handleReset = () => {
    setFormData({
      name: '',
      email: '',
      phone: '',
      pan: '',
      ip_address: '127.0.0.1'
    });
    setErrors({});
    setTouched({});
    setError(null);
    setRegistrationSuccess(null);
    setUserId(null);
    setIdentityData(null);
    setFaceImage(null);
    setSignatureImage(null);
    setVerificationResult(null);
    setVerificationError(null);
    setCameraActive(false);
    setLivenessStep(0);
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
    color: '#6B7280',
    marginBottom: '1rem'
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

  const successCardStyle = {
    backgroundColor: '#D1FAE5',
    border: '2px solid #10B981',
    borderRadius: '0.5rem',
    padding: '1.5rem',
    marginBottom: '1.5rem'
  };

  const successTitleStyle = {
    fontSize: '1.25rem',
    fontWeight: '600',
    color: '#065F46',
    marginBottom: '1rem'
  };

  const detailRowStyle = {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '0.5rem 0',
    borderBottom: '1px solid #A7F3D0'
  };

  if (loading) return <Loader text="Verifying identity..." />;

  const canSubmitVerification = faceImage && signatureImage;

  return (
    <div>
      <div style={headerStyle}>
        <h1 style={titleStyle}>User Registration & Verification</h1>
        <p style={subtitleStyle}>
          Complete registration with identity and biometric verification
        </p>
      </div>

      {error && (
        <div>
          <Alert 
            type="error" 
            message={typeof error === 'string' ? error : error.message}
            onClose={() => setError(null)} 
          />
          
          {typeof error === 'object' && error.verification && (
            <Card style={{ marginTop: '1rem', backgroundColor: '#FEE2E2', border: '2px solid #EF4444' }}>
              <div style={{ padding: '1rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '600', color: '#991B1B', marginBottom: '1rem' }}>
                  Identity Verification Failed
                </h3>
                
                {error.score && (
                  <div style={{ marginBottom: '1rem', padding: '0.75rem', backgroundColor: '#FEF2F2', borderRadius: '0.5rem' }}>
                    <div style={{ fontSize: '0.875rem', color: '#7F1D1D' }}>
                      <strong>Validation Score:</strong> {error.score}% (Threshold: 50%)
                    </div>
                  </div>
                )}
                
                <div style={{ marginBottom: '1rem' }}>
                  <div style={{ fontSize: '0.875rem', fontWeight: '600', color: '#7F1D1D', marginBottom: '0.5rem' }}>Verification Results:</div>
                  <div style={{ display: 'grid', gap: '0.5rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '0.5rem', backgroundColor: '#FEF2F2', borderRadius: '0.25rem' }}>
                      <span>PAN-Name Match:</span>
                      <span style={{ fontWeight: '600', color: error.verification.pan_name_match === 'Pass' ? '#059669' : '#DC2626' }}>
                        {error.verification.pan_name_match}
                      </span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '0.5rem', backgroundColor: '#FEF2F2', borderRadius: '0.25rem' }}>
                      <span>Email-Name Match:</span>
                      <span style={{ fontWeight: '600', color: error.verification.email_name_match === 'Pass' ? '#059669' : '#DC2626' }}>
                        {error.verification.email_name_match}
                      </span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '0.5rem', backgroundColor: '#FEF2F2', borderRadius: '0.25rem' }}>
                      <span>Disposable Email:</span>
                      <span style={{ fontWeight: '600', color: error.verification.disposable_email === 'Not Detected' ? '#059669' : '#DC2626' }}>
                        {error.verification.disposable_email}
                      </span>
                    </div>
                  </div>
                </div>
                
                {error.explanations && error.explanations.length > 0 && (
                  <div>
                    <div style={{ fontSize: '0.875rem', fontWeight: '600', color: '#7F1D1D', marginBottom: '0.5rem' }}>Issues Detected:</div>
                    <ul style={{ margin: 0, paddingLeft: '1.5rem' }}>
                      {error.explanations.map((exp, idx) => (
                        <li key={idx} style={{ fontSize: '0.875rem', color: '#991B1B', marginBottom: '0.25rem' }}>
                          {exp}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                
                <div style={{ marginTop: '1rem', padding: '0.75rem', backgroundColor: '#FEF2F2', borderRadius: '0.5rem', borderLeft: '4px solid #DC2626' }}>
                  <div style={{ fontSize: '0.875rem', color: '#7F1D1D' }}>
                    <strong>Action Required:</strong> This identity appears to be synthetic or fraudulent. Please verify the information and try again with valid credentials.
                  </div>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Step 1: Registration Form */}
      {!registrationSuccess && (
        <Card>
          <form onSubmit={handleSubmit} style={formStyle}>
            <FormField
              label="Full Name"
              name="name"
              value={formData.name}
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
              value={formData.email}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.email && errors.email}
              placeholder="john.doe@example.com"
              required
            />
            
            <FormField
              label="Phone Number"
              name="phone"
              value={formData.phone}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.phone && errors.phone}
              placeholder="9876543210 (10 digits)"
              required
            />
            
            <FormField
              label="PAN Number"
              name="pan"
              value={formData.pan}
              onChange={handleChange}
              onBlur={handleBlur}
              error={touched.pan && errors.pan}
              placeholder="ABCDE1234F"
              required
            />
            
            <div style={buttonGroupStyle}>
              <Button type="submit" fullWidth>
                Create Account
              </Button>
              <Button type="button" variant="secondary" onClick={handleReset}>
                Reset
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Step 2: Identity Result */}
      {registrationSuccess && identityData && !verificationResult && (
        <Card style={{ ...successCardStyle, backgroundColor: '#D1FAE5', border: '2px solid #10B981' }}>
          <div style={successTitleStyle}>Identity Verified Successfully!</div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>User ID:</span>
            <span style={{ fontFamily: 'monospace' }}>{userId}</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>Name:</span>
            <span>{identityData.name}</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>Email:</span>
            <span>{identityData.email}</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>Status:</span>
            <span style={{ color: '#10B981', fontWeight: '600' }}>{identityData.identity_status}</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>Identity Score:</span>
            <span>{(identityData.identity_validation_score * 100).toFixed(1)}%</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>PAN Verification:</span>
            <span>{identityData.verification.pan_name_match}</span>
          </div>
          <div style={detailRowStyle}>
            <span style={{ fontWeight: '600' }}>Email Verification:</span>
            <span>{identityData.verification.email_name_match}</span>
          </div>
          <div style={{ ...detailRowStyle, borderBottom: 'none' }}>
            <span style={{ fontWeight: '600' }}>Disposable Email:</span>
            <span>{identityData.verification.disposable_email}</span>
          </div>
        </Card>
      )}

      {/* Step 3: Face Verification */}
      {registrationSuccess && !verificationResult && (
        <Card style={{ marginTop: '1.5rem' }}>
          <h2 style={{ fontSize: '1.25rem', fontWeight: '600', color: '#111827', marginBottom: '1rem' }}>
            Face Verification
          </h2>
          
          {!cameraActive && !faceImage && (
            <Button onClick={startCamera} fullWidth>
              Start Camera
            </Button>
          )}

          {cameraActive && (
            <div>
              <Webcam
                ref={webcamRef}
                screenshotFormat="image/jpeg"
                style={{ width: '100%', maxWidth: '500px', borderRadius: '8px' }}
              />
              
              {livenessStep < livenessInstructions.length ? (
                <div style={{ 
                  marginTop: '15px', 
                  padding: '15px', 
                  backgroundColor: '#FEF3C7', 
                  borderRadius: '4px',
                  textAlign: 'center',
                  fontSize: '18px',
                  fontWeight: 'bold',
                  color: '#92400E'
                }}>
                  {livenessInstructions[livenessStep]}
                </div>
              ) : (
                <Button 
                  onClick={captureFace}
                  style={{ marginTop: '15px' }}
                  fullWidth
                >
                  Capture Image
                </Button>
              )}
            </div>
          )}

          {faceImage && (
            <div style={{ marginTop: '15px' }}>
              <p style={{ fontWeight: '600', marginBottom: '0.5rem' }}>Captured Face:</p>
              <img 
                src={faceImage} 
                alt="Captured face" 
                style={{ width: '100%', maxWidth: '300px', borderRadius: '8px' }}
              />
              <Button 
                onClick={() => { setFaceImage(null); setCameraActive(false); }}
                variant="secondary"
                style={{ marginTop: '10px' }}
              >
                Retake
              </Button>
            </div>
          )}
        </Card>
      )}

      {/* Step 4: Signature Upload */}
      {registrationSuccess && !verificationResult && (
        <Card style={{ marginTop: '1.5rem' }}>
          <h2 style={{ fontSize: '1.25rem', fontWeight: '600', color: '#111827', marginBottom: '1rem' }}>
            Signature Upload
          </h2>
          
          <input
            type="file"
            accept="image/*"
            onChange={handleSignatureUpload}
            style={{ marginBottom: '15px', width: '100%' }}
          />

          {signatureImage && (
            <div>
              <p style={{ fontWeight: '600', marginBottom: '0.5rem' }}>Uploaded Signature:</p>
              <img 
                src={signatureImage} 
                alt="Signature" 
                style={{ width: '100%', maxWidth: '300px', borderRadius: '8px' }}
              />
              <Button 
                onClick={() => setSignatureImage(null)}
                variant="secondary"
                style={{ marginTop: '10px' }}
              >
                Remove
              </Button>
            </div>
          )}
        </Card>
      )}

      {/* Step 5: Final Verification Button */}
      {registrationSuccess && !verificationResult && (
        <Button
          onClick={handleFinalVerification}
          disabled={!canSubmitVerification || verifying}
          fullWidth
          style={{ marginTop: '1.5rem', padding: '15px', fontSize: '18px', fontWeight: 'bold' }}
        >
          {verifying ? 'Verifying...' : 'Verify Identity'}
        </Button>
      )}

      {/* Verification Error */}
      {verificationError && (
        <Alert 
          type="error" 
          message={verificationError}
          onClose={() => setVerificationError(null)}
          style={{ marginTop: '1.5rem' }}
        />
      )}

      {/* Step 6: Verification Result */}
      {verificationResult && (
        <Card style={{ 
          marginTop: '1.5rem', 
          padding: '20px', 
          backgroundColor: verificationResult.status === 'VERIFIED' ? '#D1FAE5' : '#FEE2E2',
          border: verificationResult.status === 'VERIFIED' ? '2px solid #10B981' : '2px solid #EF4444',
          borderRadius: '8px'
        }}>
          <h2 style={{ 
            marginTop: 0, 
            color: verificationResult.status === 'VERIFIED' ? '#065F46' : '#991B1B',
            fontSize: '1.5rem',
            fontWeight: 'bold'
          }}>
            Status: {verificationResult.status}
          </h2>
          
          <div style={{ marginTop: '15px' }}>
            <p><strong>Face Score:</strong> {(verificationResult.face.score * 100).toFixed(1)}%</p>
            <p><strong>Face Verified:</strong> {verificationResult.face.verified ? 'Yes' : 'No'}</p>
          </div>

          <div style={{ marginTop: '15px' }}>
            <p><strong>Signature Score:</strong> {(verificationResult.signature.score * 100).toFixed(1)}%</p>
            <p><strong>Signature Verified:</strong> {verificationResult.signature.verified ? 'Yes' : 'No'}</p>
          </div>

          <div style={{ marginTop: '15px' }}>
            <p><strong>Identity Score:</strong> {(verificationResult.identity.score * 100).toFixed(1)}%</p>
          </div>

          <div style={{ 
            marginTop: '15px', 
            padding: '15px', 
            backgroundColor: 'white', 
            borderRadius: '4px',
            textAlign: 'center'
          }}>
            <p style={{ fontSize: '24px', fontWeight: 'bold', margin: 0 }}>
              Final Score: {(verificationResult.final_score * 100).toFixed(1)}%
            </p>
          </div>

          {/* Transaction Button - Only show if VERIFIED */}
          {verificationResult.status === 'VERIFIED' && (
            <div style={{ marginTop: '1.5rem', display: 'flex', gap: '1rem' }}>
              <Button onClick={() => navigate('/transaction')}>
                Proceed to Transaction
              </Button>
              <Button variant="secondary" onClick={handleReset}>
                Register Another User
              </Button>
            </div>
          )}

          {/* Show retry option if rejected */}
          {verificationResult.status !== 'VERIFIED' && (
            <div style={{ marginTop: '1.5rem' }}>
              <Button variant="secondary" onClick={handleReset}>
                Try Again
              </Button>
            </div>
          )}
        </Card>
      )}
    </div>
  );
};

export default Registration;














