"""Cohort research endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..services.analysis_engine import cohort

router = APIRouter(prefix="/api/cohort", tags=["cohort"])


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    return cohort.overview(db)


@router.get("/correlation-matrix")
def correlation_matrix(db: Session = Depends(get_db)):
    return cohort.correlation_matrix(db)


@router.get("/domain-patterns")
def domain_patterns(db: Session = Depends(get_db)):
    return cohort.domain_patterns(db)
