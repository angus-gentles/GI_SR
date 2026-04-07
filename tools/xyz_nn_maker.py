#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Relabel atoms in an XYZ file according to their nearest-neighbor environment.
"""

import numpy as np
import pandas as pd


def make_nn_numbers(xyz_data,lattice):
    # Build a small translated supercell so nearest neighbors can be counted with PBC-like wrapping.
    a=xyz_data
    c=lattice
    els=a[:,0]
    coord=a[:,1:4].astype(float)
    gens=c
    group=c.copy()
    for i,g1 in enumerate(gens):
        for s1 in [+1,-1]:
            l=s1*g1
            ifs1=np.all(group==l,axis=1)
            if not np.any(ifs1):
                group=np.append(group,[l],axis=0)
    for i,g1 in enumerate(gens):
        for s1 in [+1,-1]:
            for j,g2 in enumerate(gens):
                for s2 in [+1,-1]:
                    if i!=j:
                        g3=s1*g1+s2*g2
                        ifs1=np.all(group==g3,axis=1)
                        if not np.any(ifs1):
                            group=np.append(group,[g3],axis=0)
                        
    for i,g1 in enumerate(gens):
        for s1 in [+1,-1]:
            for j,g2 in enumerate(gens):
                for s2 in [+1,-1]:
                    for k,g3 in enumerate(gens):
                        for s3 in [+1,-1]:
                            if i!=k and j!=k and i!=j:
                                g4=s1*g1+s2*g2+s3*g3
                                ifs1=np.all(group==g4,axis=1)
                                if not np.any(ifs1):
                                    group=np.append(group,[g4],axis=0)
                                    
    sc_coord=coord.copy()
    for g in group:
        sc_coord=np.append(sc_coord,coord+g,axis=0)
    new_els=els.copy()

    for i in range(len(coord)):
        diff=sc_coord-coord[i]
        diff_norms=np.linalg.norm(diff,axis=1)
        D=np.argsort(diff_norms)[1:5]
        D=np.mod(D,len(els))
        if els[i]=='As' : 
            new_els[i]='As%s'%np.sum(els[D]=='Ga')
        elif els[i]=='Sb':
            new_els[i]='Sb%s'%np.sum(els[D]=='Ga')
        elif els[i]=='In':
            new_els[i]='In%s'%np.sum(els[D]=='As')
        elif els[i]=='Ga':
            new_els[i]='Ga%s'%np.sum(els[D]=='As')
        else:
            new_els[i]='Nan'
    out=a

    out[:,0]=new_els
    return out


def main():
    import sys
    if len(sys.argv) != 3:
        print("Usage: python script.py file1 file2")
        sys.exit(1)
    filein= sys.argv[1]
    fileout=sys.argv[2]

    a=np.loadtxt(filein,skiprows=2,dtype=str)
    out=make_nn_numbers(a,np.array([[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]))
    with open(fileout,'w') as fi:
        s='54\ntest\n'
        for line in out:
            s+='%s %s %s %s\n'%tuple(line)
        fi.write(s)
        fi.close()

if __name__ == "__main__":
    main()
