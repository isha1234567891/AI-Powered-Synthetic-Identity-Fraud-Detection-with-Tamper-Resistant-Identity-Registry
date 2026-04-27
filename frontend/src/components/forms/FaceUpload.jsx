import React, { useState, useRef } from "react";

const FaceUpload = ({ onImageSelect, error, required = true }) => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [isConverting, setIsConverting] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileSelect = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      alert("Please select a valid image file");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      alert("File size must be less than 5MB");
      return;
    }

    setSelectedFile(file);
    setIsConverting(true);

    try {
      const reader = new FileReader();
      reader.onload = (e) => {
        setPreview(e.target.result);
      };
      reader.readAsDataURL(file);

      const base64Data = await convertToBase64(file);
      const base64Image = base64Data.split(",")[1];
      onImageSelect(base64Image);

    } catch (error) {
      console.error("Error processing image:", error);
      alert("Error processing image. Please try again.");
    } finally {
      setIsConverting(false);
    }
  };

  const convertToBase64 = (file) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  };

  const handleRemove = () => {
    setSelectedFile(null);
    setPreview(null);
    onImageSelect(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const uploadAreaStyle = {
    border: error ? "2px dashed #EF4444" : "2px dashed #D1D5DB",
    borderRadius: "0.5rem",
    padding: "2rem",
    textAlign: "center",
    backgroundColor: error ? "#FEF2F2" : "#F9FAFB",
    cursor: "pointer",
    transition: "all 0.2s"
  };

  const [isHovered, setIsHovered] = useState(false);

  const previewStyle = {
    maxWidth: "200px",
    maxHeight: "200px",
    borderRadius: "0.5rem",
    marginTop: "1rem",
    border: "2px solid #E5E7EB"
  };

  const buttonStyle = {
    backgroundColor: "#3B82F6",
    color: "#FFFFFF",
    border: "none",
    padding: "0.5rem 1rem",
    borderRadius: "0.375rem",
    cursor: "pointer",
    fontSize: "0.875rem",
    fontWeight: "500",
    marginRight: "0.5rem"
  };

  const removeButtonStyle = {
    ...buttonStyle,
    backgroundColor: "#EF4444"
  };

  return (
    <div>
      <label style={{
        display: "block",
        fontSize: "0.875rem",
        fontWeight: "500",
        color: "#374151",
        marginBottom: "0.5rem"
      }}>
        Face Image {required && <span style={{ color: "#EF4444" }}>*</span>}
      </label>

      {!selectedFile ? (
        <div
          style={isHovered ? {...uploadAreaStyle, borderColor: "#3B82F6", backgroundColor: "#EFF6FF"} : uploadAreaStyle}
          onMouseEnter={() => setIsHovered(true)}
          onMouseLeave={() => setIsHovered(false)}
          onClick={() => fileInputRef.current?.click()}
        >
          <div style={{ fontSize: "2rem", marginBottom: "1rem" }}>📷</div>
          <div style={{ fontSize: "1rem", fontWeight: "500", color: "#374151", marginBottom: "0.5rem" }}>
            Upload Face Image
          </div>
          <div style={{ fontSize: "0.875rem", color: "#6B7280" }}>
            Click to select or drag and drop
          </div>
          <div style={{ fontSize: "0.75rem", color: "#9CA3AF", marginTop: "0.5rem" }}>
            PNG, JPG, JPEG up to 5MB
          </div>
        </div>
      ) : (
        <div style={{ textAlign: "center" }}>
          {preview && (
            <img src={preview} alt="Face preview" style={previewStyle} />
          )}
          <div style={{ marginTop: "1rem" }}>
            <div style={{ fontSize: "0.875rem", color: "#374151", marginBottom: "0.5rem" }}>
              {selectedFile.name}
            </div>
            {isConverting && (
              <div style={{ fontSize: "0.875rem", color: "#6B7280", marginBottom: "0.5rem" }}>
                Processing image...
              </div>
            )}
            <div>
              <button type="button" style={buttonStyle} onClick={() => fileInputRef.current?.click()} disabled={isConverting}>
                Change Image
              </button>
              <button type="button" style={removeButtonStyle} onClick={handleRemove} disabled={isConverting}>
                Remove
              </button>
            </div>
          </div>
        </div>
      )}

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileSelect}
        style={{ display: "none" }}
      />

      {error && (
        <div style={{ fontSize: "0.875rem", color: "#EF4444", marginTop: "0.5rem" }}>
          {error}
        </div>
      )}
    </div>
  );
};

export default FaceUpload;
