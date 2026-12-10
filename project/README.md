# Fleet Maintenance Prediction — MLOps Final Project

## Objective
Predict whether a vehicle will experience an unplanned repair within 14 days using synthetic course-provided fleet data.

## Environment
Python 3.11 is required.
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r project/requirements.txt
```
Place course data in project/data/history and project/data/batches. Raw data is excluded from Git.

## Workflow
1. Ingest and validate telemetry and repair data.
2. Clean data and generate target labels.
3. Engineer point-in-time features.
4. Create chronological train, validation, and test splits.
5. Train and compare candidate models.
6. Select a model and threshold using validation data.
7. Evaluate on the held-out test set.
8. Track and register the model using MLflow.
9. Serve predictions through FastAPI.

## Final test results
Selected model: Logistic Regression. Validation-selected threshold: 0.501029.

| Metric | Test result |
|---|---:|
| Accuracy | 0.6582 |
| Precision | 0.3491 |
| Recall | 0.8324 |
| F1 | 0.4919 |
| ROC-AUC | 0.8057 |
| Average precision | 0.5245 |
| Brier score | 0.2154 |

The test set was not used for model selection. False-positive alerts are possible; human review is required.

## Model registration and API
The selected Logistic Regression model was registered with MLflow as
FleetMaintenanceModel, version 1. MLflow is used for experiment tracking
and model registration.

The FastAPI service loads the packaged, trained model from
`project/artifacts/models/logistic_regression.joblib`. This makes API
deployment independent of the original machine's local MLflow tracking
directory. The deployment threshold and feature configuration are stored
in `project/artifacts/reports/deployment_config.json`.

Start the API from the repository root:
```bash
export FLEET_API_KEY='replace-with-a-long-random-secret'
uvicorn project.src.api:app --host 127.0.0.1 --port 8000
```
Endpoints: GET /health, POST /predict, POST /predict/batch. Prediction endpoints require the X-API-Key header. Batch size is limited to 500.

## Serving benchmark
100 individual requests: 0.625382 seconds median. One batch of 100: 0.009173 seconds median. Measured locally; results include HTTP overhead.

## Tests and CI
Run: python -m pytest project/tests/test_api.py -v
The API test suite covers authentication, input validation, single
predictions, and batch predictions. The packaged model artifact is included
in the repository. GitHub Actions workflow:
`.github/workflows/fleet-project-ci.yml`.

## Limitations and responsible use
The dataset is synthetic and does not establish real-world performance. Driver identity fields are excluded from model inputs. Predictions are not causal findings and must not be used for driver scoring or employment decisions. Maintenance professionals must review alerts.

## AI assistance disclosure
Generative AI assistance supported implementation, debugging, and documentation. The project owner is responsible for reviewing and understanding the submitted work.
