"""Finite-calendar CO2 stranding with time-varying end-of-slot capacity."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    stranded: int
    windows: tuple[tuple[int, int], ...]  # inclusive, zero-based
    accepted: tuple[int, ...]
    delivered: tuple[int, ...]
    inventory: tuple[int, ...]


def solve(arrivals, sink, buffer, initial=0):
    """Exact loss, attaining windows and feasible offline plan; integer mass units."""
    a, s, b = tuple(arrivals), tuple(sink), tuple(buffer)
    if not len(a) == len(s) == len(b):
        raise ValueError("Calendars must have equal lengths")
    if any(type(v) is not int or v < 0 for v in (*a,*s,*b,initial)):
        raise ValueError("Use nonnegative integer units")
    initial_left = initial
    for t, (service,cap) in enumerate(zip(s,b)):
        initial_left=max(0,initial_left-service)
        if initial_left>cap:
            raise ValueError(f"Starting inventory alone cannot fit by end of slot {t}")

    # Drop from the newest cohort first; deliver the oldest first.
    # Backdate each dropped cohort to its own admission decision.
    q = deque([(-1,initial)]) if initial else deque()
    stock = initial
    accepted, delivered = list(a), []
    closed, opened = 0, initial
    path = base = None   # immutable linked pairs, sharing history
    start = 0
    for t,(incoming,service,cap) in enumerate(zip(a,s,b)):
        if incoming:
            q.append((t,incoming))
            stock += incoming
        y = min(stock,service)
        delivered.append(y)
        stock -= y
        take = y
        while take:
            j,m=q.popleft()
            amount=min(take,m)
            take-=amount
            if amount<m:
                q.appendleft((j,m-amount))
        excess=max(0,stock-cap)
        stock-=excess
        while excess:
            j,m=q.pop()
            if j<0:
                raise AssertionError("Feasibility check should protect initial inventory")
            amount=min(m,excess)
            accepted[j]-=amount
            excess-=amount
            if amount<m:
                q.append((j,m-amount))

        tentative=opened+incoming-service
        new_closed=max(closed,tentative-cap)
        new_path=((start,t),base) if tentative-cap>closed else path
        if tentative<=closed:
            opened,start,base=closed,t+1,path
        else:
            opened=tentative
        closed,path=new_closed,new_path

    windows=[]
    while path is not None:
        w,path=path
        windows.append(w)
    inventory=[]
    stock=initial
    for x,y in zip(accepted,delivered):
        stock+=x-y
        inventory.append(stock)
    return Result(closed,tuple(reversed(windows)),tuple(accepted),tuple(delivered),tuple(inventory))


if __name__ == "__main__":
    a,s=(10,0,10,0),(0,10,0,10)
    for label, b in (("always 8 t",(8,8,8,8)),("5 t in second outage",(8,8,5,8))):
        z=solve(a,s,b)
        print(f"{label}: {z.stranded} t stranded; windows {z.windows}; "
              f"admitted {z.accepted}; delivered {z.delivered}; inventory {z.inventory}")
    print("No retrospective disposal necessary:",solve([8,0],[0,0],[8,4]))
