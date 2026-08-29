from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.detection_rule import DetectionRule
from app.schemas.detection_rule import DetectionRuleRead

router = APIRouter(prefix="/detection-rules", tags=["detection-rules"])


@router.get("", response_model=list[DetectionRuleRead])
def list_detection_rules(db: Annotated[Session, Depends(get_db)]) -> list[DetectionRuleRead]:
    rules = db.scalars(select(DetectionRule).order_by(DetectionRule.id)).all()
    return [DetectionRuleRead.from_model(rule) for rule in rules]


@router.get("/{rule_id}", response_model=DetectionRuleRead)
def get_detection_rule(rule_id: str, db: Annotated[Session, Depends(get_db)]) -> DetectionRuleRead:
    rule = db.get(DetectionRule, rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail="Detection rule not found")
    return DetectionRuleRead.from_model(rule)
