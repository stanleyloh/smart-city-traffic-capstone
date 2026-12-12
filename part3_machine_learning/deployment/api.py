
"""
Milestone 10: FastAPI model deployment.

Provides REST endpoints for traffic predictions and
intelligent departure-time recommendations.
"""

import json
import logging
import time

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from ..config import FEATURE_COLUMNS, LOG_DIR

from ..recommendation_system.engine import (
    PredictionEngine,
    build_scenario,
    recommend_departures,
    RANKING_WEIGHTS,
    TRAINING_VOLUME_REFERENCE,
)

from part2_python.feature_engineering import (
    WEATHER_CONDITIONS,
)


LOGGER = logging.getLogger(__name__)

API_VERSION = "1.0.0"

API_LOG_FILE = LOG_DIR / "api_requests.jsonl"

MODEL_CONTEXT = (
    "Historical single-corridor traffic models based on "
    "2012-2018 observations. Weather inputs are supplied "
    "scenarios, not live forecasts. The risk proxy is not "
    "an actual accident probability. Results do not "
    "establish travel safety or journey-time savings."
)


# ============================================================
# Request schemas
# ============================================================

class ScenarioRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    travel_date: date = Field(
        examples=["2018-07-18"]
    )

    weather: str = Field(
        default="Clear",
        min_length=1,
        max_length=128,
        description=(
            "Weather conditions separated by commas."
        ),
        examples=["Clear", "Rain, Mist"],
    )

    temp_celsius: float = Field(
        default=20.0,
        ge=-60,
        le=60,
        allow_inf_nan=False,
    )

    rain_1h: float = Field(
        default=0.0,
        ge=0,
        le=200,
        allow_inf_nan=False,
    )

    snow_1h: float = Field(
        default=0.0,
        ge=0,
        le=200,
        allow_inf_nan=False,
    )

    clouds_all: float = Field(
        default=0.0,
        ge=0,
        le=100,
        allow_inf_nan=False,
    )

    is_holiday: bool = Field(
        default=False,
        description=(
            "User-specified holiday scenario indicator."
        ),
    )


class PredictionRequest(ScenarioRequest):

    hour: int = Field(
        ge=0,
        le=23,
        strict=True,
        examples=[16],
    )


class RecommendationRequest(ScenarioRequest):

    start_hour: int = Field(
        ge=0,
        le=23,
        strict=True,
        examples=[6],
    )

    end_hour: int = Field(
        ge=0,
        le=23,
        strict=True,
        examples=[20],
    )

    top_n: int = Field(
        default=5,
        ge=1,
        le=24,
        strict=True,
    )


# ============================================================
# Response schemas
# ============================================================

class PredictionResult(BaseModel):

    date_time: datetime

    predicted_traffic_volume: float

    predicted_congestion: str

    congestion_class_probability: float

    severe_congestion_probability: float

    predicted_risk_proxy: str

    risk_proxy_class_probability: float

    elevated_risk_proxy_probability: float


class RankedPrediction(PredictionResult):

    rank: int

    traffic_pressure: float

    recommendation_score: float


class PredictionResponse(BaseModel):

    prediction: PredictionResult

    model_context: str


class RecommendationResponse(BaseModel):

    candidate_count: int

    returned_count: int

    best_departure: RankedPrediction

    recommendations: list[RankedPrediction]

    ranking_weights: dict[str, float]

    model_context: str


# ============================================================
# Application lifecycle
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    LOGGER.info(
        "Loading traffic intelligence models."
    )

    app.state.engine = PredictionEngine()

    LOGGER.info(
        "Model loading completed successfully."
    )

    try:

        yield

    finally:

        app.state.engine = None

        LOGGER.info(
            "Traffic intelligence service stopped."
        )


def get_engine(request: Request):

    engine = getattr(
        request.app.state,
        "engine",
        None,
    )

    if engine is None:

        raise HTTPException(
            status_code=503,
            detail="Prediction service is not ready.",
        )

    return engine


# ============================================================
# Application factory
# ============================================================

def create_app(environment="local_service"):

    app = FastAPI(
        title="Smart City Traffic Intelligence API",
        description=(
            "Machine learning traffic prediction, "
            "congestion classification, accident-risk proxy "
            "classification and departure recommendations. "
            + MODEL_CONTEXT
        ),
        version=API_VERSION,
        lifespan=lifespan,
    )

    # --------------------------------------------------------
    # Operational request logging
    # --------------------------------------------------------

    @app.middleware("http")
    async def request_logging(request, call_next):

        started = time.perf_counter()

        status_code = 500

        try:

            response = await call_next(request)

            status_code = response.status_code

            return response

        finally:

            duration_ms = (
                time.perf_counter() - started
            ) * 1000

            route = request.scope.get("route")

            route_path = getattr(
                route,
                "path",
                "unmatched",
            )

            event = {
                "timestamp_utc": datetime.now(
                    timezone.utc
                ).isoformat(),
                "environment": environment,
                "method": request.method,
                "endpoint": route_path,
                "status_code": status_code,
                "duration_ms": round(duration_ms, 3),
            }

            try:

                API_LOG_FILE.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                with open(
                    API_LOG_FILE,
                    "a",
                    encoding="utf-8",
                ) as file:

                    file.write(
                        json.dumps(event) + "\n"
                    )

            except OSError:

                LOGGER.warning(
                    "Unable to write API request log."
                )

    # --------------------------------------------------------
    # Application overview
    # --------------------------------------------------------

    @app.get("/", tags=["General"])
    def root():

        return {
            "application": (
                "Smart City Traffic Intelligence API"
            ),
            "version": API_VERSION,
            "documentation": "/docs",
            "health": "/health",
            "model_information": "/model-info",
            "model_context": MODEL_CONTEXT,
        }

    # --------------------------------------------------------
    # Health and readiness
    # --------------------------------------------------------

    @app.get("/health", tags=["General"])
    def health(request: Request):

        get_engine(request)

        return {
            "status": "healthy",
            "version": API_VERSION,
            "models_loaded": 3,
            "preprocessor_loaded": True,
        }

    # --------------------------------------------------------
    # Model information
    # --------------------------------------------------------

    @app.get("/model-info", tags=["General"])
    def model_info(request: Request):

        get_engine(request)

        return {
            "api_version": API_VERSION,
            "feature_count": len(FEATURE_COLUMNS),
            "features": list(FEATURE_COLUMNS),
            "models": {
                "traffic_volume": (
                    "Deep Neural Network - PyTorch"
                ),
                "congestion": (
                    "Random Forest Classifier"
                ),
                "accident_risk_proxy": (
                    "Random Forest Classifier"
                ),
            },
            "training_period": {
                "start": "2012-10-02",
                "end": "2017-05-10",
            },
            "independent_test_period": {
                "start": "2018-01-19",
                "end": "2018-09-30",
            },
            "supported_weather_conditions": list(
                WEATHER_CONDITIONS
            ),
            "recommendation_weights": RANKING_WEIGHTS,
            "training_volume_reference": (
                TRAINING_VOLUME_REFERENCE
            ),
            "weather_source": "user_supplied_scenario",
            "model_context": MODEL_CONTEXT,
        }

    # --------------------------------------------------------
    # Single-hour prediction
    # --------------------------------------------------------

    @app.post(
        "/predict",
        response_model=PredictionResponse,
        tags=["Machine Learning"],
    )
    def predict(
        payload: PredictionRequest,
        request: Request,
    ):

        engine = get_engine(request)

        parameters = payload.model_dump(
            exclude={"hour"}
        )

        try:

            raw = build_scenario(
                start_hour=payload.hour,
                end_hour=payload.hour,
                **parameters,
            )

        except ValueError as error:

            raise HTTPException(
                status_code=422,
                detail=str(error),
            ) from error

        result = engine.predict(raw)

        prediction = result.to_dict(
            orient="records"
        )[0]

        return {
            "prediction": prediction,
            "model_context": MODEL_CONTEXT,
        }

    # --------------------------------------------------------
    # Ranked departure recommendations
    # --------------------------------------------------------

    @app.post(
        "/recommend",
        response_model=RecommendationResponse,
        tags=["Recommendations"],
    )
    def recommend(
        payload: RecommendationRequest,
        request: Request,
    ):

        engine = get_engine(request)

        parameters = payload.model_dump(
            exclude={"top_n"}
        )

        try:

            ranked = recommend_departures(
                engine,
                **parameters,
            )

        except ValueError as error:

            raise HTTPException(
                status_code=422,
                detail=str(error),
            ) from error

        recommendations = ranked.head(
            payload.top_n
        ).to_dict(orient="records")

        return {
            "candidate_count": len(ranked),
            "returned_count": len(recommendations),
            "best_departure": recommendations[0],
            "recommendations": recommendations,
            "ranking_weights": RANKING_WEIGHTS,
            "model_context": MODEL_CONTEXT,
        }

    return app


app = create_app()
