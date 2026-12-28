"""Statistical articulated-chain estimator for eight measured joint angles."""
__version__='1.0.0'
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from sklearn.base import BaseEstimator,ClassifierMixin
from sklearn.utils.validation import check_is_fitted

def geometry(X):
    a=np.asarray(X,dtype=np.float64).T.copy()
    if a.shape[0]!=8 or not np.isfinite(a).all():
        raise ValueError('Eight finite joint angles are required')
    return np.cos(a),np.sin(a)

def chain(w,X,training=False):
    # Denavit-Hartenberg transformations, using vectors in local coordinates.
    # The target z offset is absorbed by d[0]; the final twist has no effect.
    c,s=X
    C=np.cos(w[16:23]);S=np.sin(w[16:23])
    x,y,z=0.,0.,0.
    cache=[None]*7 if training else None
    for i in range(7,-1,-1):
        if i!=7:
            y,z=C[i]*y-S[i]*z,S[i]*y+C[i]*z
            if training:cache[i]=(y,z)
        u=x+w[i]
        x,y,z=c[i]*u-s[i]*y,s[i]*u+c[i]*y,z+w[8+i]
    return x+w[23],y+w[24],z,cache

def nll(w,X,truth,penalty):
    c,s=X
    x,y,z,cache=chain(w,X,True)
    f=w[25]-(x*x+y*y+z*z)
    diff=(expit(f)-truth)/len(f)
    loss=np.logaddexp(0.,(1.-2.*truth)*f).mean()
    grad=np.zeros_like(w)
    grad[25]=diff.sum()
    gx=-2.*x*diff;gy=-2.*y*diff;gz=-2.*z*diff
    grad[23]=gx.sum();grad[24]=gy.sum()
    C=np.cos(w[16:23]);S=np.sin(w[16:23])
    for i in range(8):
        u=c[i]*gx+s[i]*gy
        grad[i]=u.sum();grad[i+8]=gz.sum()
        if i!=7:
            v=c[i]*gy-s[i]*gx
            y,z=cache[i]
            grad[16+i]=np.dot(y,gz)-np.dot(z,v)
            gx,gy,gz=u,C[i]*v+S[i]*gz,C[i]*gz-S[i]*v
    if penalty:
        loss+=.5*penalty*(w[:16]@w[:16]+w[23:25]@w[23:25])
        grad[:16]+=penalty*w[:16];grad[23:25]+=penalty*w[23:25]
    return loss,grad

def initialize(rng):
    # No known robot lengths, offsets, target coordinates or class cut point.
    w=rng.normal(0.,0.6,26)
    w[16:23]=rng.uniform(-np.pi,np.pi,7)
    w[25]=4.
    return w

def optimize(w,X,y,it=220,penalty=.00001):
    return minimize(nll,w,args=(X,y,penalty),jac=True,method='L-BFGS-B',
                    options={'maxiter':it,'ftol':2.e-10,'gtol':5.e-7,'maxcor':20})

class LearnedArmClassifier(ClassifierMixin,BaseEstimator):
    """Fit link lengths, offsets, twists, target and radial cutoff to binary outcomes only."""
    def __init__(self,n_starts=18,random_state=810,penalty=.00001):
        self.n_starts=n_starts
        self.random_state=random_state
        self.penalty=penalty

    def fit(self,X,y):
        self.classes_,target=np.unique(np.asarray(y).astype(str),return_inverse=True)
        assert list(self.classes_)==['N','P']
        trig=geometry(X)
        truth=target.astype(np.float64)
        self.n_features_in_=8
        rng=np.random.default_rng(self.random_state)
        out=[]
        for i in range(self.n_starts):
            ids=rng.choice(len(truth),min(len(truth),1500),replace=False)
            sub=(trig[0][:,ids].copy(),trig[1][:,ids].copy())
            res=optimize(initialize(rng),sub,truth[ids],140,self.penalty)
            out.append((nll(res.x,trig,truth,self.penalty)[0],i,res.x))
        res=optimize(min(out)[2],trig,truth,400,self.penalty)
        self.weights_=res.x
        self.objective_=res.fun
        self.start_scores_=[float(z[0])for z in out]
        return self

    def decision_function(self,X):
        check_is_fitted(self,'weights_')
        x,y,z,_=chain(self.weights_,geometry(X))
        return self.weights_[25]-(x*x+y*y+z*z)

    def predict_proba(self,X):
        p=expit(self.decision_function(X))
        return np.column_stack((1.-p,p))

    def predict(self,X):
        return self.classes_[(self.decision_function(X)>0).astype(int)]
