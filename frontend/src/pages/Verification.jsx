import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import Webcam from 'react-webcam';

const Verification = () => {
  // Identity data (static for now)
  const [identityData] = useState({
    name: 'John Doe',
    email: 'john.doe@example.com',
    identity_score: 0.85
  });

  // Face verification state
  const [cameraActive, setCameraActive] = useState(false);
  const [livenessStep, setLivenessStep] = useState(0);
  const [livenessInstructions] = useState(['Look Up', 'Look Down', 'Look Left', 'Look Right']);
  const [faceImage, setFaceImage] = useState(null);
  const webcamRef = useRef(null);

  // Signature state
  const [signatureImage, setSignatureImage] = useState(null);

  // API state
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  // Liveness detection timer
  useEffect(() => {
    if (cameraActive && livenessStep < livenessInstructions.length) {
      const timer = setTimeout(() => {
        setLivenessStep(prev => prev + 1);
      }, 2000); // 2 seconds per step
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

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post('http://127.0.0.1:5000/final-verify', {
        user_id: 'user_1',
        face_image: faceImage,
        signature_image: signatureImage
      });

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.message || 'Verification failed');
    } finally {
      setLoading(false);
    }
  };

  const canSubmit = faceImage && signatureImage;

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1 style={{ textAlign: 'center', marginBottom: '30px' }}>Identity Verification</h1>

      {/* Identity Section */}
      <div style={{ 
        padding: '20px', 
        backgroundColor: '#f5f5f5', 
        borderRadius: '8px', 
        marginBottom: '20px' 
      }}>
        <h2 style={{ marginTop: 0, color: '#333' }}>Identity Details</h2>
        <p><strong>Name:</strong> {identityData.name}</p>
        <p><strong>Email:</strong> {identityData.email}</p>
        <p><strong>Identity Score:</strong> {(identityData.identity_score * 100).toFixed(1)}%</p>
      </div>

      {/* Face Verification Section */}
      <div style={{ 
        padding: '20px', 
        backgroundColor: '#f5f5f5', 
        borderRadius: '8px', 
        marginBottom: '20px' 
      }}>
        <h2 style={{ marginTop: 0, color: '#333' }}>Face Verification</h2>
        
        {!cameraActive && !faceImage && (
          <button 
            onClick={startCamera}
            style={{
              padding: '12px 24px',
              backgroundColor: '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '16px'
            }}
          >
            Start Camera
          </button>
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
                backgroundColor: '#fff3cd', 
                borderRadius: '4px',
                textAlign: 'center',
                fontSize: '18px',
                fontWeight: 'bold'
              }}>
                {livenessInstructions[livenessStep]}
              </div>
            ) : (
              <button 
                onClick={captureFace}
                style={{
                  marginTop: '15px',
                  padding: '12px 24px',
                  backgroundColor: '#28a745',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontSize: '16px'
                }}
              >
                Capture Image
              </button>
            )}
          </div>
        )}

        {faceImage && (
          <div style={{ marginTop: '15px' }}>
            <p style={{ fontWeight: 'bold' }}>Captured Face:</p>
            <img 
              src={faceImage} 
              alt="Captured face" 
              style={{ width: '100%', maxWidth: '300px', borderRadius: '8px' }}
            />
            <button 
              onClick={() => { setFaceImage(null); setCameraActive(false); }}
              style={{
                marginTop: '10px',
                padding: '8px 16px',
                backgroundColor: '#dc3545',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Retake
            </button>
          </div>
        )}
      </div>

      {/* Signature Upload Section */}
      <div style={{ 
        padding: '20px', 
        backgroundColor: '#f5f5f5', 
        borderRadius: '8px', 
        marginBottom: '20px' 
      }}>
        <h2 style={{ marginTop: 0, color: '#333' }}>Signature Upload</h2>
        
        <input
          type="file"
          accept="image/*"
          onChange={handleSignatureUpload}
          style={{ marginBottom: '15px' }}
        />

        {signatureImage && (
          <div>
            <p style={{ fontWeight: 'bold' }}>Uploaded Signature:</p>
            <img 
              src={signatureImage} 
              alt="Signature" 
              style={{ width: '100%', maxWidth: '300px', borderRadius: '8px' }}
            />
            <button 
              onClick={() => setSignatureImage(null)}
              style={{
                marginTop: '10px',
                padding: '8px 16px',
                backgroundColor: '#dc3545',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Remove
            </button>
          </div>
        )}
      </div>

      {/* Submit Button */}
      <button
        onClick={handleSubmit}
        disabled={!canSubmit || loading}
        style={{
          width: '100%',
          padding: '15px',
          backgroundColor: canSubmit ? '#007bff' : '#ccc',
          color: 'white',
          border: 'none',
          borderRadius: '8px',
          cursor: canSubmit ? 'pointer' : 'not-allowed',
          fontSize: '18px',
          fontWeight: 'bold'
        }}
      >
        {loading ? 'Verifying...' : 'Verify Identity'}
      </button>

      {/* Error Display */}
      {error && (
        <div style={{ 
          marginTop: '20px', 
          padding: '15px', 
          backgroundColor: '#f8d7da', 
          color: '#721c24',
          borderRadius: '4px',
          border: '1px solid #f5c6cb'
        }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      {/* Result Section */}
      {result && (
        <div style={{ 
          marginTop: '20px', 
          padding: '20px', 
          backgroundColor: result.status === 'VERIFIED' ? '#d4edda' : '#f8d7da',
          borderRadius: '8px',
          border: result.status === 'VERIFIED' ? '1px solid #c3e6cb' : '1px solid #f5c6cb'
        }}>
          <h2 style={{ marginTop: 0, color: result.status === 'VERIFIED' ? '#155724' : '#721c24' }}>
            Status: {result.status}
          </h2>
          
          <div style={{ marginTop: '15px' }}>
            <p><strong>Face Score:</strong> {(result.face.score * 100).toFixed(1)}%</p>
            <p><strong>Face Verified:</strong> {result.face.verified ? 'Yes' : 'No'}</p>
          </div>

          <div style={{ marginTop: '15px' }}>
            <p><strong>Signature Score:</strong> {(result.signature.score * 100).toFixed(1)}%</p>
            <p><strong>Signature Verified:</strong> {result.signature.verified ? 'Yes' : 'No'}</p>
          </div>

          <div style={{ marginTop: '15px' }}>
            <p><strong>Identity Score:</strong> {(result.identity.score * 100).toFixed(1)}%</p>
          </div>

          <div style={{ 
            marginTop: '15px', 
            padding: '15px', 
            backgroundColor: 'white', 
            borderRadius: '4px',
            textAlign: 'center'
          }}>
            <p style={{ fontSize: '24px', fontWeight: 'bold', margin: 0 }}>
              Final Score: {(result.final_score * 100).toFixed(1)}%
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default Verification;
