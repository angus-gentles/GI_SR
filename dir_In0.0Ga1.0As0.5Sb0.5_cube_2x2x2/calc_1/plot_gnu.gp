#!/usr/bin/gnuplot

# Set terminal and output
set terminal png enhanced size 800,600
set output 'bands.png'

# Set plot style
set style line 1 lc rgb "blue" lw 2
set grid

# Set labels
set xlabel "k-point"
set ylabel "Energy (eV)"
set title "Band Structure"

# Set y-axis limits (modify these values as needed)
set yrange [7.4:8.6]

# Plot the band structure as scatter
plot "In0.0Ga1.0As0.5Sb0.5_cube_2x2x2.1.pp.band.gnu" using 1:2 with points pt 7 ps 1.2 lc rgb "blue" notitle

# Close output
unset output