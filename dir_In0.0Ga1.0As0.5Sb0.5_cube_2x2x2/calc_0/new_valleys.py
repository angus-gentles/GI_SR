#!/usr/bin/env python3
import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from numpy.linalg import lstsq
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

# Inputs you already have:
# distances: (Nk,) cumulative k-path or k in 1/Å
# freqs:     (Nw,) frequency axis (eV or THz or cm^-1; use eV for m*)
# intens:    (Nw, Nk) = array1.T  (spectral weight at each (ω, k))
# fermilevel: float (shift if you want E-EF)
# -----------------------------------------------------------------------------

def extract_peaks_per_k(intens, freqs, prominence=0.1, max_peaks=4, smooth_sigma=1.0):
    """
    For each k-column, smooth along frequency and find top peaks.
    Returns: list of arrays of (E, A) for each k-index.
    """
    Nk = intens.shape[1]
    out = []
    for j in range(Nk):
        spec = intens[:, j]
        if smooth_sigma and smooth_sigma > 0:
            spec = gaussian_filter1d(spec, smooth_sigma)
        # normalize to make 'prominence' relative and portable
        scale = spec.max() if np.isfinite(spec.max()) and spec.max() > 0 else 1.0
        peaks, props = find_peaks(spec, prominence=prominence*scale)
        E = freqs[peaks]
        A = spec[peaks]
        # keep strongest peaks
        if len(A) > max_peaks:
            idx = np.argsort(A)[-max_peaks:]
            E, A = E[idx], A[idx]
            order = np.argsort(E)
            E, A = E[order], A[order]
        out.append(np.stack([E, A], axis=1) if len(E) else np.empty((0,2)))
    return out  # length Nk; each item shape (n_peaks, 2)


r=(0.0,0.5)
x,y=r
base=f"In{x}Ga{1-x}As{1-y}Sb{y}_cube_2x2x2"
i=0
path_bands=f"{base}.{i}.unfold.dat"
path_scf=f"{base}.{i}.scf.out"

npts = 601
nkpt = -1
fermilevel=find_fermi(path_scf)
data1 = np.fromfile(path_bands)
B = data1.reshape([nkpt, npts, 3])

gamma_axis=B[90,:,:].copy()
gamma_axis[:,1]-=fermilevel
print(gamma_axis[:,1])

extract_peaks_per_k(B[:,:,2], gamma_axis[:,1])
