
"""
Milestone 10: Automated FastAPI integration validation.
"""

import json
import math
import time
from statistics import median

import pandas as pd

from fastapi.testclient import TestClient

from ..config import REPORTS_DIR, FEATURE_COLUMNS

from ..recommendation_system.engine import (
    build_scenario,
    recommend_departures,
)

from .api import create_app, API_VERSION


VALIDATION_RESULTS = []


def save_json(filename, content):

    with open(
        REPORTS_DIR / filename,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            content,
            file,
            indent=4,
            allow_nan=False,
        )


def check(
    client,
    name,
    method,
    endpoint,
    expected_status=200,
    payload=None,
    verify=None,
):

    started = time.perf_counter()

    actual_status = None

    duration_ms = None

    error_message = ""

    body = None

    try:

        arguments = {}

        if payload is not None:
            arguments["json"] = payload

        response = client.request(
            method,
            endpoint,
            **arguments,
        )

        duration_ms = (
            time.perf_counter() - started
        ) * 1000

        actual_status = response.status_code

        assert actual_status == expected_status, (
            f"Expected {expected_status}, "
            f"received {actual_status}."
        )

        body = response.json()

        if verify is not None:
            verify(body)

        status = "PASS"

    except Exception as error:

        status = "FAIL"

        error_message = str(error)

        if duration_ms is None:

            duration_ms = (
                time.perf_counter() - started
            ) * 1000

    VALIDATION_RESULTS.append({
        "test_name": name,
        "method": method,
        "endpoint": endpoint,
        "expected_status": expected_status,
        "actual_status": actual_status,
        "duration_ms": round(duration_ms, 3),
        "validation_status": status,
        "error_message": error_message,
    })

    print(
        f"{status:5} | "
        f"{actual_status} | "
        f"{duration_ms:8.2f} ms | "
        f"{name}"
    )

    if error_message:
        print(f"       {error_message}")

    return body if status == "PASS" else None


def main():

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    VALIDATION_RESULTS.clear()

    app = create_app(
        environment="validation"
    )

    scenario = {
        "travel_date": "2018-07-18",
        "weather": "Clear",
        "temp_celsius": 22.0,
        "rain_1h": 0.0,
        "snow_1h": 0.0,
        "clouds_all": 5.0,
        "is_holiday": False,
    }

    prediction_payload = {
        **scenario,
        "hour": 16,
    }

    recommendation_payload = {
        **scenario,
        "start_hour": 6,
        "end_hour": 10,
        "top_n": 3,
    }

    samples = {}

    print("=" * 75)
    print("FASTAPI INTEGRATION VALIDATION")
    print("=" * 75)

    with TestClient(app) as client:

        engine = app.state.engine

        def verify_health(body):

            assert body["status"] == "healthy"

            assert body["models_loaded"] == 3

            assert body["preprocessor_loaded"] is True

        def verify_model_info(body):

            assert body["feature_count"] == len(
                FEATURE_COLUMNS
            )

            assert len(body["models"]) == 3

            assert len(
                body["supported_weather_conditions"]
            ) == 11

        def verify_prediction(body):

            prediction = body["prediction"]

            assert prediction[
                "predicted_traffic_volume"
            ] >= 0

            for key in [
                "congestion_class_probability",
                "severe_congestion_probability",
                "risk_proxy_class_probability",
                "elevated_risk_proxy_probability",
            ]:

                assert 0 <= prediction[key] <= 1

            direct = engine.predict(
                build_scenario(
                    start_hour=16,
                    end_hour=16,
                    **scenario,
                )
            ).iloc[0]

            assert math.isclose(
                prediction["predicted_traffic_volume"],
                float(direct["predicted_traffic_volume"]),
                rel_tol=1e-6,
                abs_tol=1e-5,
            )

            assert (
                prediction["predicted_congestion"]
                == direct["predicted_congestion"]
            )

            assert (
                prediction["predicted_risk_proxy"]
                == direct["predicted_risk_proxy"]
            )

        def verify_recommendation(body):

            assert body["candidate_count"] == 5

            assert body["returned_count"] == 3

            results = body["recommendations"]

            assert len(results) == 3

            assert [
                item["rank"]
                for item in results
            ] == [1, 2, 3]

            scores = [
                item["recommendation_score"]
                for item in results
            ]

            assert scores == sorted(scores)

            assert body["best_departure"] == results[0]

            direct = recommend_departures(
                engine,
                start_hour=6,
                end_hour=10,
                **scenario,
            )

            assert (
                results[0]["date_time"]
                == direct.iloc[0]["date_time"].isoformat()
            )

            for item in results:

                assert (
                    0 <= item["recommendation_score"] <= 100
                )

        def verify_single_candidate(body):

            assert body["candidate_count"] == 1

            assert body["returned_count"] == 1

            assert len(body["recommendations"]) == 1

        def verify_openapi(body):

            paths = body["paths"]

            for endpoint in [
                "/health",
                "/model-info",
                "/predict",
                "/recommend",
            ]:

                assert endpoint in paths

        samples["overview"] = check(
            client,
            "Application overview",
            "GET",
            "/",
        )

        samples["health"] = check(
            client,
            "Health and model readiness",
            "GET",
            "/health",
            verify=verify_health,
        )

        samples["model_info"] = check(
            client,
            "Model information",
            "GET",
            "/model-info",
            verify=verify_model_info,
        )

        samples["prediction"] = check(
            client,
            "Single-hour prediction and engine parity",
            "POST",
            "/predict",
            payload=prediction_payload,
            verify=verify_prediction,
        )

        samples["recommendation"] = check(
            client,
            "Ranked recommendations and engine parity",
            "POST",
            "/recommend",
            payload=recommendation_payload,
            verify=verify_recommendation,
        )

        samples["multiple_weather_prediction"] = check(
            client,
            "Multiple weather conditions",
            "POST",
            "/predict",
            payload={
                **prediction_payload,
                "weather": "Rain, Mist",
                "rain_1h": 4.0,
                "clouds_all": 90.0,
            },
        )

        samples["single_candidate"] = check(
            client,
            "Single-candidate departure window",
            "POST",
            "/recommend",
            payload={
                **recommendation_payload,
                "start_hour": 10,
                "end_hour": 10,
                "top_n": 5,
            },
            verify=verify_single_candidate,
        )

        invalid_cases = [
            (
                "Invalid departure window",
                "/recommend",
                {
                    **recommendation_payload,
                    "start_hour": 18,
                    "end_hour": 6,
                },
            ),
            (
                "Hour outside valid range",
                "/predict",
                {
                    **prediction_payload,
                    "hour": 24,
                },
            ),
            (
                "Unsupported weather condition",
                "/predict",
                {
                    **prediction_payload,
                    "weather": "Tornado",
                },
            ),
            (
                "Invalid cloud coverage",
                "/predict",
                {
                    **prediction_payload,
                    "clouds_all": 120,
                },
            ),
            (
                "Negative rainfall",
                "/predict",
                {
                    **prediction_payload,
                    "rain_1h": -1,
                },
            ),
            (
                "Invalid calendar date",
                "/predict",
                {
                    **prediction_payload,
                    "travel_date": "2018-02-30",
                },
            ),
            (
                "Unexpected request field",
                "/predict",
                {
                    **prediction_payload,
                    "unknown_field": 123,
                },
            ),
            (
                "Invalid recommendation count",
                "/recommend",
                {
                    **recommendation_payload,
                    "top_n": 0,
                },
            ),
        ]

        for name, endpoint, payload in invalid_cases:

            check(
                client,
                name,
                "POST",
                endpoint,
                expected_status=422,
                payload=payload,
            )

        missing_hour = prediction_payload.copy()

        missing_hour.pop("hour")

        check(
            client,
            "Missing required field",
            "POST",
            "/predict",
            expected_status=422,
            payload=missing_hour,
        )

        schema = check(
            client,
            "OpenAPI schema",
            "GET",
            "/openapi.json",
            verify=verify_openapi,
        )

        check(
            client,
            "Unknown endpoint handling",
            "GET",
            "/not-a-real-endpoint",
            expected_status=404,
        )

    results = pd.DataFrame(
        VALIDATION_RESULTS
    )

    results.to_csv(
        REPORTS_DIR / "api_validation_results.csv",
        index=False,
    )

    passed = int(
        results["validation_status"]
        .eq("PASS")
        .sum()
    )

    total = len(results)

    failed = total - passed

    inference_results = results[
        results["endpoint"].isin([
            "/predict",
            "/recommend",
        ])
        & results["actual_status"].eq(200)
        & results["validation_status"].eq("PASS")
    ]

    latencies = (
        inference_results["duration_ms"]
        .tolist()
    )

    metadata = {
        "api_version": API_VERSION,
        "deployment_framework": "FastAPI",
        "deployment_scope": "local_prototype",
        "test_method": "in_process_TestClient",
        "total_tests": total,
        "passed_tests": passed,
        "failed_tests": failed,
        "prediction_latency_median_ms": (
            float(median(latencies))
            if latencies
            else None
        ),
        "prediction_latency_maximum_ms": (
            float(max(latencies))
            if latencies
            else None
        ),
        "latency_limitation": (
            "In-process integration test latency; "
            "not production network latency or load testing."
        ),
        "model_retraining_performed": False,
        "validation_status": (
            "PASS" if failed == 0 else "FAIL"
        ),
    }

    save_json(
        "api_validation_metadata.json",
        metadata,
    )

    save_json(
        "api_sample_responses.json",
        samples,
    )

    save_json(
        "api_openapi_schema.json",
        schema,
    )

    print("\n" + "=" * 75)
    print("API VALIDATION SUMMARY")
    print("=" * 75)

    print(f"Total tests  : {total}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")

    if latencies:

        print(
            f"Median inference request latency: "
            f"{median(latencies):.2f} ms"
        )

        print(
            f"Maximum inference request latency: "
            f"{max(latencies):.2f} ms"
        )

    print(
        f"Validation Status: "
        f"{metadata['validation_status']}"
    )

    if failed:

        raise SystemExit(1)


if __name__ == "__main__":
    main()
