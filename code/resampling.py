import numpy as np,pandas as pd
def indexer(df):
    group,labels=pd.factorize(df.id_student)
    pos=np.argsort(group,kind='stable');n=len(labels)
    counts=np.bincount(group);starts=np.cumsum(counts)-counts
    def draw(rng):
        chosen=rng.integers(n,size=n)
        size=counts[chosen]
        idx=np.repeat(starts[chosen]-np.cumsum(size)+size,size)+np.arange(size.sum())
        return pos[idx]
    return draw
def band(v,point):
    lo,hi=np.quantile(v,[.025,.975])
    return dict(estimate=float(point),draws=len(v),mean=np.mean(v),sd=np.std(v,ddof=1),lo=lo,hi=hi)

