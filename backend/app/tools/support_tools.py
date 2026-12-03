import uuid

def create_handoff(message: str, reason: str, confidence: float):
    return {
        "ticket_id": "TCK-" + uuid.uuid4().hex[:8].upper(),
        "reason": reason,
        "confidence": confidence,
        "customer_message": message,
        "status": "OPEN",
    }
