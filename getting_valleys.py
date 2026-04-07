#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 10:20:45 2025

@author: aget
"""
from os import path
import re
import numpy as np
from scipy.signal import find_peaks
#from GI_SR_4D.cube_2.get_bandgaps import Eg
#from U_valley_lower_resolution.interpolate_from_data import Egs
from second_EBS import qe_scf_bandgap_SR
from get_eigs_xml import get_eigs_xml, eigs_xml_LGX
import h5py

def find_fermi(scfout):
    fermilevel=0.
    p1=re.compile(r"highest occupied, lowest unoccupied level \(ev\):\s+([0-9.\-]+)\s+[0-9.\-]+")
    with open(scfout) as fi:
        s=fi.read()
        q1=p1.search(s)
        if q1:
            fermilevel=float(q1.group(1))
    #print(fermilevel)
    return fermilevel



def find_first_peak(y_vals, z_vals):
    """
    Finds the first peak in z_vals where corresponding y_vals > 0.

    Parameters:
    - y_vals (1D array): y-axis values
    - z_vals (1D array): z values (same shape as y_vals)

    Returns:
    - y_peak (float): y value of the first peak where y > 0
    - z_peak (float): corresponding z value
    - peak_index (int): index of the peak in original array
    """
    # Only consider y > 0
    mask = y_vals > 0
    y_pos = y_vals[mask]
    z_pos = z_vals[mask]

    # Find peaks
    peaks, _ = find_peaks(z_pos)

    if len(peaks) == 0:
        print("No peaks found for y > 0.")
        return None, None, None

    # First peak (smallest y)
    first_peak_idx = peaks[0]
    y_peak = y_pos[first_peak_idx]
    z_peak = z_pos[first_peak_idx]

    # Get the index in the original arrays
    global_indices = np.where(mask)[0]
    peak_index = global_indices[first_peak_idx]

    return y_peak, z_peak, peak_index


def local_peak(path_bands,path_scf,x0,y_close,radius=0.2):
    data1 = np.fromfile(path_bands)
    #print(data1.shape)
    npts = 601
    nkpt = -1
    fermilevel=find_fermi(path_scf)
    B = data1.reshape([nkpt, npts, 3])
    # Shift x-axis values to place segments side by side
    x_vals = B[:, 0, 0] #+ x_offset
    y_vals = B[0, :, 1]-fermilevel
    z_vals = B[:, :, 2].T  # Transposed for pcolormesh
    
    
    index = np.argmin(np.abs(x_vals - x0))
    #print(index)
    x_vals_this=x_vals[index]
    
    y_vals_this = y_vals
    z_vals_this=z_vals[:,index]
    #print(z_vals_this.shape)
    
    # Define the target y and the neighborhood radius
    target_y = y_close
    radius = radius  # You can adjust this based on resolution
    
    # Step 1: Find indices where y is within radius of target_y
    mask = (y_vals - target_y)**2 <= radius**2
    
    # Step 2: Get the z values in that range
    z_near = z_vals_this[mask]
    y_near = y_vals[mask]
    #print(y_near)
    
    # Step 3: Find the index of the max z in this region
    if len(z_near) > 0:
        peak_idx = np.argmax(z_near)
        y_peak = y_near[peak_idx]
        z_peak = z_near[peak_idx]
        return z_peak, y_peak
    else:
        print('none found')
        return None
    
xs=[0.0,0.25,0.375,0.5,0.625,0.75,1.0,1.0,1.0,1.0,1.0,1.0,1.0,0.75,0.625,0.5,0.375,0.25,0.0,0.0,0.0,0.0,0.0,0.0]
ys=[]
# X0,L0
ternaries={"In1.0Ga0.0As0.25Sb0.75_cube_2x2x2":[1.,1.75],
           "In1.0Ga0.0As0.375Sb0.625_cube_2x2x2":[1.,1.75],
           "In1.0Ga0.0As0.5Sb0.5_cube_2x2x2":[1.1,1.9],
           "In1.0Ga0.0As0.625Sb0.375_cube_2x2x2":[1.2,2.0],
           "In1.0Ga0.0As0.75Sb0.25_cube_2x2x2":[1.25,2.0],
           
           "In0.0Ga1.0As0.25Sb0.75_cube_2x2x2":[1.1,1.4],
           "In0.0Ga1.0As0.375Sb0.625_cube_2x2x2":[1.1,1.5],
           "In0.0Ga1.0As0.5Sb0.5_cube_2x2x2":[1.25,1.5],
           "In0.0Ga1.0As0.625Sb0.375_cube_2x2x2":[1.0,1.6],
           "In0.0Ga1.0As0.75Sb0.25_cube_2x2x2":[1.5,1.9],
           
           "In0.25Ga0.75As1.0Sb0.0_cube_2x2x2":[1.9,2.4],
           "In0.375Ga0.625As1.0Sb0.0_cube_2x2x2":[1.8,2.4],
           "In0.5Ga0.5As1.0Sb0.0_cube_2x2x2":[1.7,2.3],
           "In0.625Ga0.375As1.0Sb0.0_cube_2x2x2":[1.6,2.4],
           "In0.75Ga0.25As1.0Sb0.0_cube_2x2x2":[1.6,2.2],
           
           "In0.25Ga0.75As0.0Sb1.0_cube_2x2x2":[1.,1.3],
           "In0.375Ga0.625As0.0Sb1.0_cube_2x2x2":[1.,1.5],
           "In0.5Ga0.5As0.0Sb1.0_cube_2x2x2":[0.9,1.5],
           "In0.625Ga0.375As0.0Sb1.0_cube_2x2x2":[0.9,1.5],
           "In0.75Ga0.25As0.0Sb1.0_cube_2x2x2":[1.0,1.6]}

#estimates={"In0.0Ga1.0As0.5Sb0.5_cube_2x2x2":{0:[1.25,1.55]}
           
#x=0.0;y=0.0
def get_binary_vals(x,y):
    
    if x==0.0 and y==0.0:
        bina="GaAs"
    if x==1.0 and y==0.0:
        bina="InAs"
    if x==0.0 and y==1.0:
        bina="GaSb"
    if x==1.0 and y==1.0:
        bina="InSb"
    k,eigs,occs=get_eigs_xml(f"./bands/{bina}.xml")
    L_val=eigs[0,14]-eigs[90,13]
    X_val=eigs[190,14]-eigs[90,13]
    return L_val,X_val
    

bases=["In0.0Ga1.0As0.25Sb0.75_cube_2x2x2",
        "In0.0Ga1.0As0.375Sb0.625_cube_2x2x2",
        "In0.0Ga1.0As0.5Sb0.5_cube_2x2x2",
        "In0.0Ga1.0As0.625Sb0.375_cube_2x2x2",
        "In0.0Ga1.0As0.75Sb0.25_cube_2x2x2",
        "In0.25Ga0.75As1.0Sb0.0_cube_2x2x2",
        "In0.375Ga0.625As1.0Sb0.0_cube_2x2x2",
        "In0.5Ga0.5As1.0Sb0.0_cube_2x2x2",
        "In0.625Ga0.375As1.0Sb0.0_cube_2x2x2",
        "In0.75Ga0.25As1.0Sb0.0_cube_2x2x2",
        "In1.0Ga0.0As0.25Sb0.75_cube_2x2x2",
        "In1.0Ga0.0As0.375Sb0.625_cube_2x2x2",
        "In1.0Ga0.0As0.5Sb0.5_cube_2x2x2",
        "In1.0Ga0.0As0.625Sb0.375_cube_2x2x2",
        "In1.0Ga0.0As0.75Sb0.25_cube_2x2x2",
        "In0.25Ga0.75As0.0Sb1.0_cube_2x2x2",
        "In0.375Ga0.625As0.0Sb1.0_cube_2x2x2",
        "In0.5Ga0.5As0.0Sb1.0_cube_2x2x2",
        "In0.625Ga0.375As0.0Sb1.0_cube_2x2x2",
        "In0.75Ga0.25As0.0Sb1.0_cube_2x2x2"]

p1=re.compile(r"In([0-9.]+)Ga[0-9.]+As[0-9.]+Sb([0-9.]+)_cube_2x2x2")
xs,ys,L_vals,X_vals=[],[],[],[]

import os
base=f"In0.0Ga1.0As0.5Sb0.5_cube_2x2x2"

y_est_L={"In0.0Ga1.0As0.25Sb0.75_cube_2x2x2":1.1,
        "In0.0Ga1.0As0.375Sb0.625_cube_2x2x2":1.25,
        "In0.0Ga1.0As0.5Sb0.5_cube_2x2x2":1.25,
        "In0.0Ga1.0As0.625Sb0.375_cube_2x2x2":1.5,
        "In0.0Ga1.0As0.75Sb0.25_cube_2x2x2":1.5,

        "In0.25Ga0.75As1.0Sb0.0_cube_2x2x2":1.8,
        "In0.375Ga0.625As1.0Sb0.0_cube_2x2x2":1.75,
        "In0.5Ga0.5As1.0Sb0.0_cube_2x2x2":1.75,
        "In0.625Ga0.375As1.0Sb0.0_cube_2x2x2":1.6,
        "In0.75Ga0.25As1.0Sb0.0_cube_2x2x2":1.6,

        "In1.0Ga0.0As0.25Sb0.75_cube_2x2x2":1.0,
        "In1.0Ga0.0As0.375Sb0.625_cube_2x2x2":1.05,
        "In1.0Ga0.0As0.5Sb0.5_cube_2x2x2":1.15,
        "In1.0Ga0.0As0.625Sb0.375_cube_2x2x2":1.2,
        "In1.0Ga0.0As0.75Sb0.25_cube_2x2x2":1.3,

        "In0.25Ga0.75As0.0Sb1.0_cube_2x2x2":1.,
        "In0.375Ga0.625As0.0Sb1.0_cube_2x2x2":0.9,
        "In0.5Ga0.5As0.0Sb1.0_cube_2x2x2":0.9,
        "In0.625Ga0.375As0.0Sb1.0_cube_2x2x2":0.9,
        "In0.75Ga0.25As0.0Sb1.0_cube_2x2x2":1.}

y_est_X={"In0.0Ga1.0As0.25Sb0.75_cube_2x2x2":1.3,
        "In0.0Ga1.0As0.375Sb0.625_cube_2x2x2":1.4,
        "In0.0Ga1.0As0.5Sb0.5_cube_2x2x2":1.5,
        "In0.0Ga1.0As0.625Sb0.375_cube_2x2x2":1.65,
        "In0.0Ga1.0As0.75Sb0.25_cube_2x2x2":1.75,

        "In0.25Ga0.75As1.0Sb0.0_cube_2x2x2":2.3,
        "In0.375Ga0.625As1.0Sb0.0_cube_2x2x2":2.25,
        "In0.5Ga0.5As1.0Sb0.0_cube_2x2x2":2.3,
        "In0.625Ga0.375As1.0Sb0.0_cube_2x2x2":2.4,
        "In0.75Ga0.25As1.0Sb0.0_cube_2x2x2":2.4,

        "In1.0Ga0.0As0.25Sb0.75_cube_2x2x2":1.75,
        "In1.0Ga0.0As0.375Sb0.625_cube_2x2x2":1.8,
        "In1.0Ga0.0As0.5Sb0.5_cube_2x2x2":1.9,
        "In1.0Ga0.0As0.625Sb0.375_cube_2x2x2":1.9,
        "In1.0Ga0.0As0.75Sb0.25_cube_2x2x2":2.1,

        "In0.25Ga0.75As0.0Sb1.0_cube_2x2x2":1.3,
        "In0.375Ga0.625As0.0Sb1.0_cube_2x2x2":1.3,
        "In0.5Ga0.5As0.0Sb1.0_cube_2x2x2":1.3,
        "In0.625Ga0.375As0.0Sb1.0_cube_2x2x2":1.4,
        "In0.75Ga0.25As0.0Sb1.0_cube_2x2x2":1.5}

with h5py.File("GI_SR.valley.results.hdf5", 'w') as f:
    for r in [(0.0,0.0),(1.0,0.0),(0.0,1.0),(1.0,1.0)]:
        x,y=r
        L_y,X_y=get_binary_vals(x, y)
        group_name = f"x_{x}_y_{y}"
        grp = f.create_group(group_name)
        Ls_grp=grp.create_dataset("EL", data=[L_y])
        Ls_grp.attrs['mean'] = L_y
        Ls_grp.attrs['std'] = 0.0
        Xs_grp=grp.create_dataset("EX", data=[X_y])
        Xs_grp.attrs['mean'] = X_y
        Xs_grp.attrs['std'] = 0.0
        grp.attrs['x'] = x
        grp.attrs['y'] = y

    for base in bases:
        x=float(p1.search(base).group(1))
        y=float(p1.search(base).group(2))
        print(f"base: {base} - x: {x}, y: {y}")
        Ls=[]
        Xs=[]
        Egs=[]
        for i in range(10):
            if os.path.exists(f"dir_{base}/calc_{i}/{base}.{i}.scf.out") and os.path.exists(f"dir_{base}/calc_{i}/{base}.{i}.unfold.dat"):
                path_bands=f"dir_{base}/calc_{i}/{base}.{i}.unfold.dat"
                path_scf=f"dir_{base}/calc_{i}/{base}.{i}.scf.out"
                bandgap=qe_scf_bandgap_SR(path_scf)
                _,L_y=local_peak(path_bands,path_scf, 0.125, y_est_L[base],radius=0.2)
                _,X_y=local_peak(path_bands,path_scf, 1.45, y_est_X[base],radius=0.2)
                Egs.append(bandgap)
                Ls.append(L_y)
                Xs.append(X_y)

                print(f"calc {i} -  E_g : {bandgap} ; L: {L_y} ; X:{X_y}")
        Egs=np.array(Egs)
        Ls=np.array(Ls)
        Xs=np.array(Xs)
        group_name = f"x_{x}_y_{y}"
        grp = f.create_group(group_name)
        Egs_grp=grp.create_dataset("Eg", data=Egs)
        Egs_grp.attrs['mean'] = Egs.mean()
        Egs_grp.attrs['std'] = Egs.std()
        Ls_grp=grp.create_dataset("EL", data=Ls)
        Ls_grp.attrs['mean'] = Ls.mean()
        Ls_grp.attrs['std'] = Ls.std()
        Xs_grp=grp.create_dataset("EX", data=Xs)
        Xs_grp.attrs['mean'] = Xs.mean()
        Xs_grp.attrs['std'] = Xs.std()
        grp.attrs['x'] = x
        grp.attrs['y'] = y

    
'''
for i in range(len(xs)):
    x=xs[i]
    y=ys[i]
    #q1=p1.search(base)
    if (x==0.0 or x==1.0) and (y==1.0 or y==0.0):
        L_y,X_y=get_binary_vals(x, y)
        #print(x,y,L_y,X_y)
    else:
        base=f"In{x}Ga{1-x}As{1-y}Sb{y}_cube_2x2x2"
        #print(base)
        _,L_y=local_peak(base, 0.125, ternaries[base][0],radius=0.2)
        _,X_y=local_peak(base, 1.45, ternaries[base][1],radius=0.2)
        #print(f"L: {L_y}, X:{X_y}, Eg: {Egs[i]}")
        #break
    
    L_vals.append(L_y)
    X_vals.append(X_y)
    

L_vals=np.array(L_vals)
X_vals=np.array(X_vals)

with h5py.File("valley.results.hdf5", 'a') as fo:
    for name, data in [("EL", L_vals), ("EX", X_vals)]:
        if f"/{name}" in fo:
            del fo[f"/{name}"]  # remove old dataset first if it exists
        fo.create_dataset(name, data=data)
    #fo.create_dataset("EL",shape=L_vals.shape,data=L_vals)
    #fo.create_dataset("EX",shape=X_vals.shape,data=X_vals)
'''
