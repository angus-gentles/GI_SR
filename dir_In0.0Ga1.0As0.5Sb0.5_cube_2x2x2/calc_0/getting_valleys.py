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
#from get_eigs_xml import get_eigs_xml, eigs_xml_LGX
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

#estimates={"In0.0Ga1.0As0.5Sb0.5_cube_2x2x2":{0:[1.25,1.55]}
           
#x=0.0;y=0.0
#def get_binary_vals(x,y):
#    if x==0.0 and y==0.0:
#        bina="GaAs"
#    if x==1.0 and y==0.0:
#        bina="InAs"
#    if x==0.0 and y==1.0:
#        bina="GaSb"
#    if x==1.0 and y==1.0:
#        bina="InSb"
#    k,eigs,occs=get_eigs_xml(f"./bands/{bina}.xml")
#    L_val=eigs[0,14]-eigs[90,13]
#    X_val=eigs[190,14]-eigs[90,13]
#    return L_val,X_val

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

r=(0.0,0.5)
x,y=r
base=f"In{x}Ga{1-x}As{1-y}Sb{y}_cube_2x2x2"
i=0
path_bands=f"{base}.{i}.unfold.dat"
path_scf=f"{base}.{i}.scf.out"
_,L_y=local_peak(path_bands,path_scf, 0.125, y_est_L[base],radius=0.2)

gam_val=0.8660
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

npts = 601
nkpt = -1
fermilevel=find_fermi(path_scf)
data1 = np.fromfile(path_bands)
B = data1.reshape([nkpt, npts, 3])

cutoff=0.5

def plot_first(ax):
    #fig,ax=plt.subplots(1,1,figsize=(4,4))

        #print(data1.shape)

    x_vals = B[:, 0, 0] #+ x_offset

    y_vals = B[0, :, 1]-fermilevel
    z_vals = B[:, :, 2].T  # Transposed for pcolormesh

    # Plot the segment
    ax.pcolormesh(x_vals, y_vals, z_vals, shading='auto', rasterized=True)
    #ax.axvline(x=0.8660, color='white', linestyle='--', lw=0.75)

    # X-axis: keep major ticks every 0.5
    #ax.set_xticks(np.arange(x_vals.min(), x_vals.max(), 0.5))

    # Y-axis: major ticks every 2, minor ticks every 0.5
    ax.yaxis.set_major_locator(ticker.MultipleLocator(2.0))
    ax.yaxis.set_minor_locator(ticker.MultipleLocator(0.5))

    # Add grid lines
    ax.grid(True, which='major', axis='x', linestyle='--', color='gray', alpha=0.7)
    ax.grid(True, which='major', axis='y', linestyle='--', color='gray', alpha=0.8)
    ax.grid(True, which='minor', axis='y', linestyle=':', color='gray', alpha=0.5)

    region=(-8,5)

    ax.set_ylim(region)

    #fig.savefig("test.png",dpi=300)

from matplotlib.ticker import MultipleLocator
from sklearn.cluster import DBSCAN
gama_axis=B[90,:,:]
print(gama_axis.shape)
def make_scat_plot_clust(single_axis,ax1):
    #fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
    mask = single_axis[:, 2] > cutoff
    coords = single_axis[mask, :2]  # use x and y
    clustering = DBSCAN(eps=0.2, min_samples=5).fit(coords)
    labels = clustering.labels_  # cluster IDs (-1 = noise)
    for label in set(labels):
        mask1 = labels == label
        ax1.scatter(single_axis[mask1, 0],
                    single_axis[mask1, 1] - fermilevel,
                    s=20)#, label=f"Cluster {label}")

    # Logarithmic x-axis
    #ax1.set_xscale("log")
    #ax1.set_xlim(1e0, 1e2)
    ax1.set_ylim(-8, 5)

    # Grid every 1 unit on y-axis
    #ax1.yaxis.set_major_locator(MultipleLocator(1))
    #ax1.grid(which='major', axis='y', linestyle='--', linewidth=0.7, alpha=0.7)



def make_scat_plot(single_axis,ax1):
    #fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
    mask = single_axis[:, 2] > cutoff
    ax1.scatter(single_axis[mask, 0],
                single_axis[mask, 1] - fermilevel,
                facecolors="none", edgecolors="red", s=20, label="Region 1")
    ax1.set_ylim(-8, 5)

def make_line_plot(single_axis,ax1):
    #fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
    mask = single_axis[:, 2] > cutoff
    ax1.scatter(single_axis[mask, 2],
                single_axis[mask, 1] - fermilevel,
                color="red", linewidth=0.7, label="Region 1")
    ax1.set_ylim(-8, 5)

from sklearn.cluster import DBSCAN

#coords = single_axis[:, :2]  # use x and y
#clustering = DBSCAN(eps=0.2, min_samples=5).fit(coords)

#labels = clustering.labels_  # cluster IDs (-1 = noise)

# Plot clusters with different colors
#for label in set(labels):
#    mask = labels == label
#    ax1.scatter(single_axis[mask, 0],
#                single_axis[mask, 1] - fermilevel,
#                s=20, label=f"Cluster {label}")

colours=['C0','C1','C2','C3','C4','C5','C6','C7','C8','C9']


def make_line_fit(single_axis,ax1):
    #fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
    mask = single_axis[:, 2] > cutoff

    new_axis=single_axis[mask].copy()
    #coords = new_axis[:, :2]  # use x and y
    clustering = DBSCAN(eps=0.2, min_samples=2).fit(new_axis[:, 1].reshape(-1, 1)-fermilevel)
    #print(new_axis.shape)
    #print(clustering.labels_)
    labels=clustering.labels_
    for label in set(labels):
        mask = labels == label
        ax1.scatter(new_axis[mask, 2],
                    new_axis[mask, 1] - fermilevel,
                    s=20, label=f"Cluster {label}",c=colours[label%10])
    #ax1.scatter(single_axis[mask, 2],
    #            single_axis[mask, 1] - fermilevel,
    #            color="red", linewidth=0.7, label="Region 1") 
    ax1.set_ylim(-8, 5)  
    #ax1.legend() 

def make_scat_plot_clust(single_axis, ax1, cutoff=1, yrange=(-8, 5)):
    # mask on cutoff
    mask = single_axis[:, 2] > cutoff
    new_axis = single_axis[mask].copy()

    # additional mask: only keep points in given y-range (before fitting)
    fit_mask = (new_axis[:, 1]-fermilevel >= yrange[0]) & (new_axis[:, 1]-fermilevel <= yrange[1])
    fit_axis = new_axis[fit_mask]

    # clustering only on fit_axis
    clustering = DBSCAN(eps=0.2, min_samples=2).fit(fit_axis[:, 1].reshape(-1, 1)-fermilevel)
    labels = clustering.labels_

    # assign labels back into full set of new_axis (non-fitted points = -1)
    all_labels = -1 * np.ones(new_axis.shape[0], dtype=int)
    all_labels[fit_mask] = labels

    for label in set(all_labels):
        mask1 = all_labels == label
        ax1.scatter(new_axis[mask1, 0],
                    new_axis[mask1, 1] - fermilevel,
                    s=20, label=f"Cluster {label}", c=colours[label % 10])

    ax1.set_ylim(-8, 5)


fig, axes = plt.subplots(1, 2, figsize=(4, 4))
plot_first(axes[0])
#for i in range(20):
i=2
make_scat_plot_clust(B[i*10,:,:],axes[0])
make_line_fit(B[i*10,:,:],axes[1])
fig.savefig("thing_fit.pdf",format='pdf', dpi=300)
plt.close('all')

#fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
#make_line_plot(B[i*10,:,:],axes[1])
#fig.savefig("map_with_others.pdf",format='pdf', dpi=300)
#plt.close('all')
fig1, ax1 = plt.subplots(1, 1, figsize=(4, 4))
make_line_fit(B[i*10,:,:],ax1)
fig1.savefig("line_fit.pdf",format='pdf', dpi=300)
plt.close('all')

fig2, ax2 = plt.subplots(1, 1, figsize=(4, 4))
plot_first(ax2)
for i in range(20):
    make_scat_plot_clust(B[i*10,:,:],ax2)
fig2.savefig("all_fit.pdf",format='pdf', dpi=300)
plt.close('all')

'''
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
