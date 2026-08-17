from sqlalchemy import event
from sqlalchemy.orm import Session
from sqlalchemy.inspection import inspect as sa_inspect
from models.audit_log import AuditLog
import json
from datetime import datetime

def log_audit(session: Session, target, action: str, changes: dict = None, reason: str = None):
    if not hasattr(target, 'id'):
        return
    user_id = getattr(target, 'updated_by', None) or getattr(target, 'created_by', None) or 0
    table_name = target.__tablename__
    record_id = target.id

    audit = AuditLog(
        table_name=table_name,
        record_id=record_id,
        field_name=None,
        old_value=json.dumps(changes.get("old", {})) if changes else None,
        new_value=json.dumps(changes.get("new", {})) if changes else None,
        changed_by=user_id,
        changed_at=datetime.utcnow(),
        reason=reason
    )
    session.add(audit)

def after_insert_listener(mapper, connection, target):
    session = Session.object_session(target)
    if session:
        new_data = {col.name: str(getattr(target, col.name)) for col in target.__table__.columns if col.name != 'hashed_password'}
        log_audit(session, target, "CREATE", {"new": new_data})

def before_update_listener(mapper, connection, target):
    session = Session.object_session(target)
    if not session:
        return
    insp = sa_inspect(target)
    if insp and not insp.attrs:
        return
    old_state = {}
    for attr_obj in insp.attrs:
        attr_name = attr_obj.key
        if attr_name == 'hashed_password':
            continue
        hist = attr_obj.load_history()
        if hist.deleted:
            old_state[attr_name] = str(hist.deleted[0]) if hist.deleted else None
        else:
            old_state[attr_name] = str(getattr(target, attr_name))
    target._audit_old_values = old_state

def after_update_listener(mapper, connection, target):
    session = Session.object_session(target)
    if not session:
        return
    old_values = getattr(target, '_audit_old_values', {})
    new_values = {}
    for col in target.__table__.columns:
        if col.name == 'hashed_password':
            continue
        new_values[col.name] = str(getattr(target, col.name))
    changes = {"old": old_values, "new": new_values}
    log_audit(session, target, "UPDATE", changes)

def after_delete_listener(mapper, connection, target):
    session = Session.object_session(target)
    if session:
        old_data = {col.name: str(getattr(target, col.name)) for col in target.__table__.columns if col.name != 'hashed_password'}
        log_audit(session, target, "DELETE", {"old": old_data})