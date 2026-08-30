from sqlalchemy.orm import Session

from app.models.detection_rule import DetectionRule
from detection_engine.registry import ALL_RULES


def sync_detection_rules(db: Session) -> None:
    """Upserts the detection_rules table from detection_engine/registry.py so
    the catalog the API/UI reads always matches the rules actually running."""
    for rule in ALL_RULES:
        existing = db.get(DetectionRule, rule.id)
        if existing is None:
            db.add(
                DetectionRule(
                    id=rule.id,
                    name=rule.name,
                    description=rule.description,
                    threshold=rule.threshold,
                    severity=rule.severity,
                    enabled=True,
                )
            )
        else:
            existing.name = rule.name
            existing.description = rule.description
            existing.threshold = rule.threshold
            existing.severity = rule.severity
    db.commit()
