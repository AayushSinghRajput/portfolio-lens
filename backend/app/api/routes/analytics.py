from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analytics import (
    CorrelationResponse,
    ExposureResponse,
    RiskMetricsResponse,
    SectorExposureResponse,
    StockExposureResponse,
    StressTestRequest,
    StressTestResponse,
)
from app.services.analytics.service import (
    get_portfolio_correlation,
    get_portfolio_exposure,
    get_portfolio_risk,
    run_portfolio_stress_test,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/risk", response_model=RiskMetricsResponse)
def get_risk(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> RiskMetricsResponse:
    try:
        portfolio, risk = get_portfolio_risk(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return RiskMetricsResponse(portfolio_id=portfolio.id, **asdict(risk))


@router.get("/exposure", response_model=ExposureResponse)
def get_exposure(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ExposureResponse:
    try:
        portfolio, exp = get_portfolio_exposure(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return ExposureResponse(
        portfolio_id=portfolio.id,
        stock_exposures=[StockExposureResponse(**asdict(s)) for s in exp.stock_exposures],
        sector_exposures=[SectorExposureResponse(**asdict(s)) for s in exp.sector_exposures],
        largest_sector=(
            SectorExposureResponse(**asdict(exp.largest_sector))
            if exp.largest_sector
            else None
        ),
        largest_holding=(
            StockExposureResponse(**asdict(exp.largest_holding))
            if exp.largest_holding
            else None
        ),
        top_3_weight_pct=exp.top_3_weight_pct,
        hhi=exp.hhi,
        concentration_observations=exp.concentration_observations,
    )


@router.get("/correlation", response_model=CorrelationResponse)
def get_correlation(
    portfolio_id: int | None = Query(default=None),
    include_universe: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> CorrelationResponse:
    try:
        portfolio, corr = get_portfolio_correlation(
            db, portfolio_id=portfolio_id, include_universe=include_universe
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return CorrelationResponse(portfolio_id=portfolio.id, **asdict(corr))


@router.post("/stress-test", response_model=StressTestResponse)
def post_stress_test(
    payload: StressTestRequest,
    db: Session = Depends(get_db),
) -> StressTestResponse:
    try:
        portfolio, result = run_portfolio_stress_test(
            db,
            scenario_type=payload.scenario_type,
            decline_pct=payload.decline_pct,
            ticker=payload.ticker,
            portfolio_id=payload.portfolio_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return StressTestResponse(portfolio_id=portfolio.id, **asdict(result))
