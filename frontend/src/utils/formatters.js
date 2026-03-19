// Format timestamp to readable date
export const formatDate = (timestamp) => {
  if (!timestamp) return 'N/A';
  const date = new Date(timestamp);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// Format fraud score to 1 decimal place
export const formatScore = (score) => {
  if (score === null || score === undefined) return 'N/A';
  return Number(score).toFixed(1);
};

// Format percentage
export const formatPercentage = (value) => {
  if (value === null || value === undefined) return 'N/A';
  return `${(value * 100).toFixed(1)}%`;
};

// Truncate hash for display
export const truncateHash = (hash, length = 16) => {
  if (!hash) return 'N/A';
  if (hash.length <= length) return hash;
  return `${hash.substring(0, length)}...`;
};

// Format PAN (mask middle characters)
export const formatPAN = (pan) => {
  if (!pan || pan.length !== 10) return pan;
  return `${pan.substring(0, 3)}***${pan.substring(7)}`;
};
