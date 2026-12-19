import time
INTERNAL_SEARCH_LIMIT_MS=1500
SAFETY_MARGIN_MS=100
class TimeManager:
    def __init__(self,budget_ms): self.deadline=time.monotonic()+max(0,budget_ms)/1000
    def expired(self): return time.monotonic()>=self.deadline
