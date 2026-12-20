"""Two equally likely data atoms without a class input. Stop strictly before the singular end."""
from math import pi
import numpy as np
from script import ASSETS


def density(x,t,side):
    s=1-t
    assert s>0
    return np.exp(-.5*((np.asarray(x)-side*t)/s)**2)/(np.sqrt(2*pi)*s)


def posterior(x,t):
    return .5+.5*np.tanh(t*x/(1-t)**2)


def velocity(x,t):
    return (np.tanh(t*x/(1-t)**2)-x)/(1-t)


def toy():
    from scipy.special import ndtr,ndtri
    count=600
    x0=ndtri((np.arange(count)+.5)/count)
    sides=np.random.default_rng(34).permutation(np.tile([-1,1],count//2))
    x=x0.copy()
    dt=.001
    history=[x]
    for k in range(900):
        t=k*dt
        a=velocity(x,t)
        b=velocity(x+a*dt/2,t+dt/2)
        c=velocity(x+b*dt/2,t+dt/2)
        d=velocity(x+c*dt,t+dt)
        x=x+dt*(a+2*b+2*c+d)/6
        history.append(x)
    z=np.array(history)
    t=np.arange(901)[:,None]*dt
    err=abs(.5*ndtr((z-t)/(1-t))+.5*ndtr((z+t)/(1-t))-ndtr(x0)).max()
    assert err<1e-7 and np.all(np.diff(z,axis=1)>0)
    negative=np.where((sides>0)&(x0<0))[0]
    pick=negative[np.argmin(abs(x0[negative]+.72))]
    np.savez_compressed(ASSETS/"toy.npz",points=z,side=sides,pick=pick,cdf_error=err)
    print("CDF residual",err,"tag",pick,x0[pick],sides[pick],z[-1,pick])


def sevens():
    """One PCA basis fitted only to real MNIST sevens; project the three saved sample paths."""
    from dataset import load_train
    images, y = load_train()
    x = images.reshape(-1,784)
    chosen=np.flatnonzero(y==7)
    assert len(y)==len(x)==60000 and len(chosen)==6265
    pixels=x[chosen]
    a=pixels.astype(float)/127.5-1
    center=a.mean(axis=0)
    a-=center
    eig,basis=np.linalg.eigh(a.T@a)
    basis=basis[:,::-1][:,:2].copy()
    for j in range(2):
        if basis[abs(basis[:,j]).argmax(),j]<0:basis[:,j]*=-1
    xy=a@basis
    raw=np.load(ASSETS/"digits.npz")["x"][:,[7,17,27]].reshape(51,3,784)
    paths=(raw-center)@basis
    np.savez_compressed(ASSETS/"sevens.npz",indices=chosen,xy=xy,paths=paths,center=center,
                        basis=basis,pixels=pixels,explained=eig[-2:].sum()/eig.sum())
    print("PCA",len(pixels),xy.min(0),xy.max(0),"explained",eig[-2:].sum()/eig.sum())
    print("three sevens",paths[0],paths[-1])


def alternate(model=None):
    import torch
    if model is None:
        from moons import Velocity
        model=Velocity()
        model.load_state_dict(torch.load(ASSETS/"velocity.pt",map_location="cpu",weights_only=True))
        model.eval()
    path=np.load(ASSETS/"samples.npz")["path"]
    x=torch.tensor(path[0,[98,338,338]])
    label=torch.tensor([0,0,1])
    ret=[x]
    with torch.inference_mode():
        for j in range(10):
            x=x+.1*model(x,torch.full((3,1),j/10),label)
            ret.append(x)
    seq=torch.stack(ret).numpy()
    assert np.max(abs(seq[:,:2]-path[:,[98,338]]))<1e-5
    np.save(ASSETS/"switch.npy",seq)


if __name__=="__main__":
    import sys
    if "--alternate" in sys.argv: alternate()
    else:
        toy()
        sevens()
