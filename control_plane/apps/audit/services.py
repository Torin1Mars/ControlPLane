from ..audit.models import AuditEvent

def record_audit_event(
        *,
        event_type,
        description,
        actor=None,
        company=None,
        severity="info",
        metadata=None,
        ip_address=None,
):
    return AuditEvent.objects.create(
        actor=actor,
        company=company,
        event_type=event_type,
        description=description,
        severity=severity,
        metadata=metadata or {},
        ip_address=ip_address,
    )

def get_client_ip(request):
    return request.META.get("REMOTE_ADDR")