# Model Card and Threat Model

## Model
Logistic Regression, registered as FleetMaintenanceModel version 1. Predicts unplanned repair within 14 days from 16 telemetry and service features.

## Intended use
Decision-support screening for maintenance review. Not an autonomous repair or safety decision system.

## Evaluation
Chronological held-out test: 4,474 observations. Precision 0.3491, recall 0.8324, F1 0.4919, ROC-AUC 0.8057, average precision 0.5245. Threshold 0.501029 was selected using validation data.

## Limitations
Synthetic course data may not represent real fleets. False positives and false negatives occur. No real-world deployment validation or causal claims are established.

## Privacy
Driver names and identifiers are excluded from model inputs. Do not use predictions to score drivers or make employment decisions.

## Threat model and controls
- Unauthorized API access: API key authentication.
- Secret leakage: keep .env and real keys out of Git.
- Malformed inputs: Pydantic validation and rejection of unknown fields.
- Oversized requests: batch limit of 500.
- Data corruption: ingestion validation and audit outputs.
- Drift: monitor feature distributions and evaluate new labeled data before model promotion.
- False alerts: require qualified human review.

## Monitoring statement
Monitoring and response risks are documented here. A continuously scheduled production drift-monitoring service is not claimed as implemented.
