#!/usr/bin/env gnuplot

set key above
set xrange[0.:]
set yrange[0.:690]
set xlabel "Ext (mm/mm)"
set ylabel "Force/S0 (MPa)"
set label "Rp02=600 MPa" at 0.03,600.177984739599
set label "Rm=640 MPa" at 0.0006997658181253572,590.8135222974204
plot "X70P_mST_TDP_BM_P25_AIR_E5_MI0017.res" u 2:5 w l, 414404.2974944038*x w l t "E=414404 MPa"
repl 320.4067611487102 w l lt 5 lc 3 t "Eloadmax=0.5"
repl 192.2440566892261 w l lt 5 lc 4 t "Eloadmin=0.3"
pause -1
