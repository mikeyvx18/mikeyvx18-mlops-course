import pandas as pd

from fleet.ingest import (
    TELEMETRY_REQUIRED,
    load_telemetry_file,
)


def test_incoming_synthetic_batch_passes_validation(tmp_path):
    path = tmp_path / "telemetry_2025-07.csv"

    row = dict.fromkeys(TELEMETRY_REQUIRED, 1)
    row.update({
        "vehicle_id": "V001",
        "date": "2025-07-15",
        "last_service_date": "2025-07-01",
        "max_engine_temp_c": 95,
    })

    # Deliberately omit a required column for the CI demonstration.
    row.pop("km_today")

    pd.DataFrame([row]).to_csv(path, index=False)

    load_telemetry_file(path, {"V001": "V001"})
