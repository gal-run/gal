"""Exhibit two four-spheres with identical triangle-order histograms and different scalar weights."""
from collections import Counter
from itertools import combinations
from math import log
import json
import numpy as np
import sympy as sp
from matter_complexes import bits, triangles
from matter_ensemble import adjacency

def refinements(facets,label,maxlabel):
    if label==maxlabel:
        yield facets
        return
    v=1<<label
    for i,f in enumerate(facets):
        new=tuple(sorted(facets[:i]+facets[i+1:]+tuple(v | (f ^ u) for u in bits(f))))
        yield from refinements(new,label+1,maxlabel)

def find():
    base=tuple(sorted(63 ^ u for u in bits(63)))
    visited=0
    for nv in range(8,12):
        by_order={}
        for facets in refinements(base,6,nv):
            visited+=1
            signature=tuple(sorted(Counter(triangles(facets).values()).items()))
            A=adjacency(facets);P=A.copy();mom=[]
            for k in range(1,9):
                mom.append(int(P.trace()));P=P@A
            previous=by_order.get(signature)
            if previous and mom!=previous[0]:
                return previous[1],facets,signature,visited
            if previous is None:by_order[signature]=(mom,facets)
    raise RuntimeError("No distinct pair in the searched range")

def bareiss(data):
    """Independent fraction-free elimination for positive leading principal minors."""
    M=[list(map(int,row)) for row in data];n=len(M);previous=1
    for k in range(n-1):
        pivot=M[k][k];assert pivot>0
        for i in range(k+1,n):
            for j in range(k+1,n):
                top=pivot*M[i][j]-M[i][k]*M[k][j];value,remainder=divmod(top,previous)
                assert remainder==0;M[i][j]=value
        previous=pivot
    return M[-1][-1]

def run():
    a,b,orders,visits=find()
    mats=[adjacency(f) for f in (a,b)]
    x=sp.symbols("x")
    polynomials=[sp.Matrix(M).charpoly(x).as_poly() for M in mats]
    factors=[str(sp.factor(p.as_expr())) for p in polynomials]
    # Degree-N identity independently checked at N+1 different integer arguments.
    exact=[]
    for shift in range(len(a)+1):
        vals=[bareiss((5+shift)*np.eye(len(M),dtype=int)-M) for M in mats]
        assert all(v==p.eval(5+shift) for v,p in zip(vals,polynomials))
        exact.append([shift,*map(str,vals)])
    positive=sp.Poly((polynomials[1].as_expr()-polynomials[0].as_expr()).subs(x,x+5),x)
    assert positive.all_coeffs()[-1]==0 and all(c>0 for c in positive.all_coeffs()[:-1])
    profiles=[]
    for rank in range(1,6):
        def hist(fs):
            degrees=Counter(sum(z) for f in fs for z in combinations(bits(f),rank))
            return sorted(Counter(degrees.values()).items())
        assert hist(a)==hist(b)
        profiles.append(hist(a))
    # det[(5+m^2)I-A] with two exact integer evaluations and independent LU.
    odds=[]
    for q in (sp.Rational(1,10),sp.Integer(1),sp.Integer(4),sp.Integer(16),sp.Integer(64)):
        determinants=[p.eval(5+q) for p in polynomials]
        ratio=sp.sqrt(determinants[1]/determinants[0])
        numerical=(np.linalg.slogdet(float(5+q)*np.eye(len(b))-mats[1])[1]-np.linalg.slogdet(float(5+q)*np.eye(len(a))-mats[0])[1])/2
        lr=float(sp.log(ratio))
        assert abs(numerical-lr)<2e-13
        odds.append(dict(m2=float(q),log_odds=lr,odds=float(ratio),det_A=str(determinants[0]),det_B=str(determinants[1])))
    for j,mat in enumerate(mats):
        assert sp.Matrix(6*np.eye(len(a),dtype=int)-mat).det(method="domain-ge")==polynomials[j].eval(6)
    moments=[]
    matrices=[np.eye(len(a),dtype=np.int64),np.eye(len(a),dtype=np.int64)]
    for n in range(1,13):
        matrices=[M@A for M,A in zip(matrices,mats)]
        moments.append([int(M.trace()) for M in matrices])
    first=next(i+1 for i,row in enumerate(moments) if row[0]!=row[1])
    coeff=(moments[first-1][0]-moments[first-1][1])/(2*first)
    q=sp.Integer(10)**5
    hi=float(sp.N(sp.log(polynomials[1].eval(q)/polynomials[0].eval(q))*q**first/2,50))
    assert abs(hi-coeff)<max(1,abs(coeff))*1e-3
    onsite=[sp.factor(p.diff().eval(6)/p.eval(6)/len(a)) for p in polynomials]
    direct=[np.linalg.inv(6*np.eye(len(M))-M).trace()/len(M) for M in mats]
    assert max(abs(float(p)-v) for p,v in zip(onsite,direct))<1e-15
    return_six=[sp.Rational(moments[5][i],len(a)*5**6) for i in (0,1)]
    interior=dict(onsite_scalar_variance=[float(v) for v in onsite],onsite_exact=[str(v) for v in onsite],
                  signed_A_minus_B=float(onsite[0]-onsite[1]),required_sigma_on_difference_for_3sigma=float(abs(onsite[0]-onsite[1])/3),
                  six_step_return_probabilities=[float(v) for v in return_six],
                  return_probability_difference=str(return_six[0]-return_six[1]))
    return dict(interior_observable=interior,facets_A=list(a),facets_B=list(b),N4=len(a),N2=sum(c for _,c in orders),triangle_order_histogram=orders,
                inspected_growth_histories=visits,characteristic_polynomials=factors,all_face_order_histograms=profiles,independent_interpolation=exact,positive_shifted_gap=str(sp.factor(positive.as_expr())),thru_length12=moments,
                first_different_closed_walk=first,leading_log_odds_coefficient=coeff,large_mass_check=hi,masses=odds,
                interpretation="Induced odds ratio relative to the quenched odds, at fixed matter and gravitational couplings. Any action additive in a function of individual triangle orders cancels between these two geometries. Nonlocal terms and other local invariants remain possible.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
