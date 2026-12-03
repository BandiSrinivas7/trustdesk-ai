import hashlib,json
from app.core.config import settings
try:
    import redis
except Exception:
    redis=None

class ResponseCache:
    def __init__(self):
        self.client=None
        if redis:
            try:self.client=redis.Redis.from_url(settings.redis_url,decode_responses=True,socket_connect_timeout=0.2,socket_timeout=0.5)
            except Exception:pass
    def key(self,message): return 'td:v5:'+hashlib.sha256(message.strip().lower().encode()).hexdigest()
    def get(self,message):
        if not self.client:return None
        try:
            value=self.client.get(self.key(message)); return json.loads(value) if value else None
        except Exception:return None
    def set(self,message,value,ttl=120):
        if not self.client:return
        try:self.client.setex(self.key(message),ttl,json.dumps(value))
        except Exception:pass
