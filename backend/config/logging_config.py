import logging
import os
from datetime import datetime

# Create logs directory if it doesn't exist
log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(log_dir, exist_ok=True)

# Configure logging
log_file = os.path.join(log_dir, f'fraud_detection_{datetime.now().strftime("%Y%m%d")}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('fraud_detection')

def log_fraud_attempt(identity_hash, final_score, risk_level, reasons):
    """Log fraud detection attempts for audit trail."""
    logger.warning(
        f"FRAUD DETECTION - Hash: {identity_hash[:10]}... | "
        f"Score: {final_score} | Risk: {risk_level} | "
        f"Reasons: {reasons}"
    )

def log_validation_error(field, value, error):
    """Log validation failures."""
    logger.info(f"VALIDATION FAILED - Field: {field} | Error: {error}")

def log_error(operation, error):
    """Log general errors."""
    logger.error(f"ERROR in {operation}: {str(error)}", exc_info=True)

def log_registration(identity_hash, risk_level):
    """Log successful registrations."""
    logger.info(f"REGISTRATION - Hash: {identity_hash[:10]}... | Risk: {risk_level}")
