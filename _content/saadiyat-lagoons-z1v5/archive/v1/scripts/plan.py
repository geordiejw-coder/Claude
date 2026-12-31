"""Single source of truth for the Z1 V5 geometry, in metres.

World axes follow plans/z1v5_dimensioned_plan_p48.png: +X = plan right, +Y = plan up
(rear garden), origin at the bottom-left (street/driveway) corner of the 22 x 36 m plot.
Values were scaled off the 1:100 plan (31.8 px/m at the 22 000 mm dimension line) and
snapped to the printed room sizes.
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('SAADIYAT_WORK', os.path.join(ROOT, 'work'))
TEX = os.path.join(WORK, 'tex')
FPS, W, H = 30, 1080, 1920
F_TOTAL, F_3D_END, F_CARD = 900, 810, 795   # 3D runs to 810 under the fade; card from 795

PLOT = (0, 22.0, 0, 36.0)
GF_CEIL = 3.4                 # clear height, ground floor
FF = 3.6                      # first-floor finished level
FF_CEIL = 6.8                 # 3.6 + 3.2 clear -> also the 6.8 m void height
RISERS = 22
RISER = FF / RISERS

# rooms: x0, x1, y0, y1 (inner faces)
KITCHEN  = (2.61, 5.56, 25.25, 30.25)   # 2.95 x 5.00
FDINING  = (5.56, 9.21, 25.25, 30.25)   # 3.65 x 5.00
FLIVING  = (9.21, 13.71, 25.25, 30.25)  # 4.50 x 5.00, void to 6.8
ENTRANCE = (7.67, 11.35, 12.33, 17.07)
CORRIDOR = (7.67, 9.18, 17.07, 25.25)
STAIR    = (2.61, 7.67, 19.25, 21.90)
LIFT     = (5.77, 7.47, 17.00, 18.60)   # 1.70 x 1.60
FORMAL   = (11.60, 18.00, 5.95, 10.95)  # 6.40 x 5.00
DINING   = (13.05, 17.95, 12.95, 16.90) # 4.90 x 3.95
COURT    = (9.28, 11.35, 17.17, 24.95)
MASTER   = (2.30, 9.20, 25.90, 30.20)   # 6.90 x 4.30
OFFICE   = (11.47, 18.27, 12.35, 15.95) # 6.80 x 3.60
ENT_VOID = (7.67, 11.35, 12.33, 14.80)
POD      = (17.50, 21.70, 27.35, 35.58) # 4.20 x 8.23 = 34.57 m2
SUN_ELEV, SUN_AZ_N_OF_W = 19.0, 30.0    # deg; sun sits low over the rear-left of the plot
