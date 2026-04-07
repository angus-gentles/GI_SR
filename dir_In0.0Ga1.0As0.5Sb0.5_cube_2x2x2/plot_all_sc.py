#!/usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
import matplotlib.lines as mlines

def normalize_dos(x, y):
    """Normalize DOS so that the integral over x is 1."""
    area = np.trapz(y, x)
    return y / area if area > 0 else y

def extract_all_sc(file1,normalize=True):
    # ==== Input files ====
    #phonon_file = "phonon.dos"
    sc_file = file1

    # ==== Parameters ====
    #normalize = True   # normalize DOS so that integral = 1

    # Conversion factor
    cm1_to_THz = 1/ 33.356
    #cm1_to_THz = 1  # more precise

    # ==== Load phonon.dos ====
    #phonon_data = np.loadtxt(phonon_file, comments="#")
    #freq_ph_cm1, dos_total, dos_p1, dos_p2 = phonon_data.T
    #freq_ph = freq_ph_cm1 * cm1_to_THz  # convert to THz

    # ==== Load sc_dos.dat ====
    sc_data = np.loadtxt(sc_file, comments="#")
    freq_sc, dos_sc = sc_data.T  # already in THz
    #freq_sc*= cm1_to_THz  # convert to THz
    # ==== Normalization ====
    if normalize:
        #dos_total = normalize_dos(freq_ph, dos_total)
        #dos_p1    = normalize_dos(freq_ph, dos_p1)
        #dos_p2    = normalize_dos(freq_ph, dos_p2)
        dos_sc    = normalize_dos(freq_sc, dos_sc)
    return freq_sc, dos_sc

def extract_all_ps(phonon_file,normalize=True):
    cm1_to_THz = 1/ 33.356
    phonon_data = np.loadtxt(phonon_file, comments="#")
    freq_ph_cm1, dos_total, dos_p1, dos_p2 = phonon_data.T
    freq_ph = freq_ph_cm1 * cm1_to_THz  # convert to THz
    if normalize:
        #dos_total = normalize_dos(freq_ph, dos_total)
        #dos_p1    = normalize_dos(freq_ph, dos_p1)
        #dos_p2    = normalize_dos(freq_ph, dos_p2)
        dos_norm    = normalize_dos(freq_ph, dos_total)
    return freq_ph,dos_norm

plasma = plt.get_cmap('plasma')
# ==== Plot ====
#plt.figure(figsize=(8,6))
fig1, ax1 = plt.subplots(1,1, figsize=(6,4))
#plt.plot(freq_ph, dos_total, 'k-', lw=2, label="VCA ph.x Phonon DOS")
for i in range(10):
    file1=f"calc_{i}/phonopy/total_dos.dat"
    file2=f"calc_{i}/tmp_best/phonon.dos"
    freq_sc, dos_sc = extract_all_sc(file1,normalize=True)
    freq_pc, dos_pc = extract_all_ps(file2)
    ax1.plot(freq_sc, dos_sc, lw=1, color=plasma(i/20))
    ax1.plot(freq_pc, dos_pc, lw=1, color=plasma(0.5+i/20))

# Create proxy artists for legend
vca_line = mlines.Line2D([], [], color=plasma(0.9), lw=2, label='VCA')
supercell_line = mlines.Line2D([], [], color=plasma(0.1), lw=2, label='Supercell')

# Add legend to the axis
ax1.legend(handles=[vca_line, supercell_line], loc='best')

#plt.plot(freq_sc, dos_sc, 'g--', lw=2, label="Supercell  Phonopy DOS")
ax1.set_xlim(0,9)
ax1.set_xlabel("Frequency (THz)")
ax1.set_ylabel("Normalized DOS")
ax1.set_title("In0.0Ga1.0As0.5Sb0.5 Phonon DOS vs SC DOS")
ax1.grid(True, linestyle=':')
#ax1.legend()
#ax1.tight_layout()
fig1.savefig("this.png", dpi=300)
#plt.show()
