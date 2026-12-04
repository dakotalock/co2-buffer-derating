import random
import unittest
from buffer import solve


def oracle(a,s,b,initial):
    dp={initial:0}
    for x,y,h in zip(a,s,b):
        nxt={}
        for inventory,c in dp.items():
            for admitted in range(x+1):
                for sent in range(min(y,inventory+admitted)+1):
                    z=inventory+admitted-sent
                    if z<=h:
                        nxt[z]=min(nxt.get(z,float('inf')),c+x-admitted)
        dp=nxt
    return min(dp.values(),default=None)


class BufferTests(unittest.TestCase):
    def check_witnesses(self,a,s,b,i,r):
        prev=i
        self.assertEqual(len(r.inventory),len(a))
        for A,S,B,u,v,x in zip(a,s,b,r.accepted,r.delivered,r.inventory):
            self.assertTrue(0<=u<=A and 0<=v<=S and 0<=x<=B)
            self.assertEqual(x,prev+u-v)
            prev=x
        self.assertEqual(r.stranded,sum(a)-sum(r.accepted))
        total,last=0,-1
        for j,k in r.windows:
            self.assertTrue(last<j<=k<len(a))
            total+=sum(a[t]-s[t] for t in range(j,k+1))-b[k]+(i if j==0 else 0)
            last=k
        self.assertEqual(r.stranded,total)

    def test_second_outage_derates(self):
        a,s=[10,0,10,0],[0,10,0,10]
        self.assertEqual(solve(a,s,[8]*4).stranded,4)
        z=solve(a,s,[8,8,5,8])
        self.assertEqual((z.stranded,z.windows),(7,((0,0),(2,2))))
        self.check_witnesses(a,s,[8,8,5,8],0,z)

    def test_plan_before_drop(self):
        z=solve([8,0],[0,0],[8,4])
        self.assertEqual((z.accepted,z.stranded,z.inventory,z.delivered),
                         ((4,0),4,(4,4),(0,0)))

    def test_initial_stock_protected(self):
        a,s,b=[8,0],[2,2],[8,1]
        z=solve(a,s,b,5)
        self.check_witnesses(a,s,b,5,z)
        self.assertEqual(z.stranded,8)
        with self.assertRaisesRegex(ValueError,"Starting inventory"):
            solve(a,s,b,6)

    def test_initial_contributes_to_prefix(self):
        a,s,b=[5,0],[1,10],[6,6]
        z=solve(a,s,b,4)
        self.assertEqual((z.stranded,z.windows),(2,((0,0),)))
        self.check_witnesses(a,s,b,4,z)

    def test_empty_and_invalid(self):
        self.assertEqual(solve([],[],[],4).stranded,0)
        for args in [([1],[],[1]),([-1],[0],[0]),([1.0],[0],[0])]:
            with self.assertRaises(ValueError):
                solve(*args)

    def test_independent_policy_oracle(self):
        rng=random.Random(3511)
        for _ in range(1000):
            n=rng.randrange(1,8)
            a,s,b=([rng.randrange(7) for _ in range(n)] for _ in range(3))
            i=rng.randrange(7)
            expected=oracle(a,s,b,i)
            if expected is None:
                with self.assertRaises(ValueError):
                    solve(a,s,b,i)
            else:
                z=solve(a,s,b,i)
                self.assertEqual(z.stranded,expected)
                self.check_witnesses(a,s,b,i,z)


if __name__=="__main__":
    unittest.main()
