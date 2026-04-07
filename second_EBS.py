#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Apr  9 15:27:46 2025

@author: aget
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import re
from bandgap_qescf import qe_scf_bandgap_SR

def find_fermi(scfout):
    fermilevel=0.
    p1=re.compile(r"highest occupied, lowest unoccupied level \(ev\):\s+([0-9.\-]+)\s+[0-9.\-]+")
    with open(scfout) as fi:
        s=fi.read()
        q1=p1.search(s)
        if q1:
            fermilevel=float(q1.group(1))
    print(fermilevel)
    return fermilevel

def unfold_graph(filein,fileout,ax,fermilevel=0.,colour='Greys',bandgap=0):
    data1 = np.fromfile(filein)
    print(data1.shape)
    npts = 601
    nkpt = -1 
    B = data1.reshape([nkpt, npts, 3])

    # Define segments as (start, end) index ranges
    segments = [(0, 90), (90, B.shape[0])]
    labels = ['L', r'$\Gamma$', 'X']

    # Initialize plot
    plt.figure(figsize=(4, 5))
    x_offset = 0
    ticks_posn = []
    tick_labels = []

    for i, (start, end) in enumerate(segments):
        segment = B[start:end]
        
        # Shift x-axis values to place segments side by side
        x_vals = segment[:, 0, 0] #+ x_offset

        y_vals = B[0, :, 1]-fermilevel-bandgap
        z_vals = segment[:, :, 2].T  # Transposed for pcolormesh
        
        # Plot the segment
        ax.pcolormesh(x_vals, y_vals, z_vals, shading='auto', cmap=colour,rasterized=True)

        # Vertical line to mark segment boundary
        if x_vals[0]!=0:
            ax.axvline(x=x_vals[0], color='k', linestyle='--',lw=0.75)
        ticks_posn.append(x_vals[0])
        tick_labels.append(labels[i])
        
        # Compute offset for next segment
        segment_width = x_vals[-1] - x_vals[0]
        x_offset += segment_width

    # Add final tick at the end
    ax.set_xlim(0,x_vals[-1])
    ticks_posn.append(x_vals[-1])
    tick_labels.append(labels[-1])
    ax.axhline(y=0, color='white', linestyle='--', lw=0.75)
    ax.axhline(y=0.7, color='white', linestyle='--', lw=0.75)

    # Set ticks and labels
    #plt.xticks(ticks_posn, tick_labels)
    #plt.title('EBS of In0.5Ga0.5As (2)')
    ax.set_ylabel('Energy (eV)')
    ax.set_xlabel('k-path segment')
    ax.set_ylim(-2,3)
    ax.grid(True, which='major', linestyle='-', color='white', alpha=1)
    ax.yaxis.set_minor_locator(ticker.MultipleLocator(0.25))
    ax.grid(True, which='minor', linestyle='--', color='grey', alpha=0.5)
    #plt.ylim([5, 11])
    ax.set_xticks(ticks_posn, labels)

    # Save and show
    #plt.tight_layout()
    #plt.savefig(fileout, format='pdf', dpi=300)
    #plt.show()
    #plt.close() 
#colours=['Greens','Blues','Reds']
#fig1,ax=plt.subplots(1,1,figsize=(4,4))

#base="In0.0Ga1.0As0.5Sb0.5_cube_2x2x2"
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
#bases=[f"In0.0Ga1.0As0.5Sb0.5_cube_2x2x2.{i}" for i in range(7)]
import os
for base in bases:
    fig2,axes2=plt.subplots(1,10,figsize=(40,4))
    for i in range(9):
        if os.path.exists(f"dir_{base}/calc_{i}/{base}.{i}.scf.out") and os.path.exists(f"dir_{base}/calc_{i}/{base}.{i}.unfold.dat"):
            print(i)
            fig1,ax=plt.subplots(1,1,figsize=(4,4))
            fermilevel=find_fermi(f"dir_{base}/calc_{i}/{base}.{i}.scf.out")
            bandgap=qe_scf_bandgap_SR(f"dir_{base}/calc_{i}/{base}.{i}.scf.out")
            unfold_graph(f"dir_{base}/calc_{i}/{base}.{i}.unfold.dat",f"Figures/{base}.{i}.EBS.pdf",ax,fermilevel=fermilevel,colour='plasma',bandgap=0)
            unfold_graph(f"dir_{base}/calc_{i}/{base}.{i}.unfold.dat",f"Figures/{base}.{i}.EBS.pdf",axes2[i],fermilevel=fermilevel,colour='plasma',bandgap=0)
            fig1.tight_layout()
            fig1.savefig(f"Figures/{base}.{i}.EBS.png",format='png',bbox_inches='tight')
            #fig1.tight_layout()
            #fig1.savefig(f"Figures/all.EBS.pdf",format='pdf',bbox_inches='tight')
            plt.close('all')
    fig2.tight_layout()
    fig2.savefig(f"Figures/{base}.EBS.pdf",format='pdf',bbox_inches='tight')
    #fig2.tight_layout()
