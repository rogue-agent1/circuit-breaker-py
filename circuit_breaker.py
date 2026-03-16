import time
class CircuitBreaker:
    CLOSED,OPEN,HALF_OPEN=0,1,2
    NAMES=["CLOSED","OPEN","HALF_OPEN"]
    def __init__(s, threshold=5, timeout=10):
        s.threshold=threshold;s.timeout=timeout;s.failures=0
        s.state=s.CLOSED;s.last_fail=0;s.successes=0
    def call(s, fn, *args):
        if s.state==s.OPEN:
            if time.monotonic()-s.last_fail>s.timeout:
                s.state=s.HALF_OPEN;s.successes=0
            else: raise Exception("Circuit OPEN")
        try:
            result=fn(*args);s._on_success();return result
        except Exception as e: s._on_failure();raise
    def _on_success(s):
        if s.state==s.HALF_OPEN:
            s.successes+=1
            if s.successes>=2: s.state=s.CLOSED;s.failures=0
        else: s.failures=max(0,s.failures-1)
    def _on_failure(s):
        s.failures+=1;s.last_fail=time.monotonic()
        if s.failures>=s.threshold: s.state=s.OPEN
    def status(s): return s.NAMES[s.state]
def demo():
    cb=CircuitBreaker(threshold=3,timeout=1)
    def ok(): return "OK"
    def fail(): raise ValueError("fail")
    for i in range(5):
        try: cb.call(fail);print(f"{i}: success")
        except: print(f"{i}: failed (state={cb.status()})")
    print(f"Final state: {cb.status()}")
    import time as t;t.sleep(1.1)
    try: print(f"After timeout: {cb.call(ok)} (state={cb.status()})")
    except: print("Still failing")
if __name__ == "__main__": demo()
