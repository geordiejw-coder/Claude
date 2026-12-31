"""Everything that is written on screen, and how. Pure Python. Layout units = 1080 x 1920 pixels.
Change text, colour, size, position or timing here, then run only `python scripts/assemble.py frames ... / mp4 ...` : no re-render needed."""
import os
from .paths import BRAND
from .layout import PRINTED_SIZES

W, H = 1080, 1920
FONT = os.path.join(BRAND, 'fonts', 'Inter-VariableFont_slnt_wght.ttf')         # Inter only
LOCKUP = os.path.join(BRAND, 'logos', 'logo-real-estate.png')                   # official white "sp_ce | Real Estate" file; the small mark is cropped from it
SAFE = (96, 269, 984, 1248)                     # all text stays inside: x 96-984, y 269-1248 (checked by the code)

CLOUD, MIST, BASE = '#E4E8EF', '#8B95A7', '#14161A'         # text, secondary text, shade behind text
END_BLACK = '#000000'
UNICORN = ('#AABCFF', '#E0ADF9')                # brand gradient, only on the word "space"

# top-left corner
LOGO_FULL_UNTIL = 3.0                           # seconds of the full lockup, then it eases to the small mark
LOGO_W_FULL, LOGO_W_SMALL = 190., 118.          # width of the sp_ce wordmark, px
LOGO_SMALL_OPACITY = .70
DISCLOSURE, DISCLOSURE_PX, DISCLOSURE_WEIGHT, DISCLOSURE_OPACITY = 'INDICATIVE VISUALISATION', 16, 500, .45

# opening caption
CAPTION, CAPTION_PX, CAPTION_WEIGHT, CAPTION_Y, CAPTION_TIME = 'For sale · 5-bedroom villa · Saadiyat Lagoons', 30, 500, 470, (.5, 9.)

# room labels, lower third: in 0.5 s after the room starts, out 1 s before it ends
_d = lambda k: '%.2f × %.2f m' % PRINTED_SIZES[k]
ROOM_LABELS = [(15, 24, 'Family living · double height', _d('Family Living')),
               (24, 33, 'Kitchen & family dining', _d('Show Kitchen') + ' · ' + _d('Family Dining')),
               (33, 42, 'Master suite', _d('Master Bedroom'))]
LABEL_X, LABEL_Y, LABEL_PX, LABEL_WEIGHT = 96, 1172, 26, 500
DIMS_Y, DIMS_PX, DIMS_WEIGHT = 1212, 22, 400

# end card, 46-50 s
TAGLINE = 'Find your space.'                    # full stop per brand standard
TAGLINE_MAX_W, TAGLINE_Y, TAGLINE_WEIGHT, TAGLINE_TRACK = 780, 712, 600, -.025
SMALL_PRINT = ['Indicative architectural visualisation · Furniture, styling and landscaping illustrative · Plot boundary wall not shown',
               'The Prop Co Real Estate Space LLC OPC · Broker Licence No. 202400892044',
               'Madhmoun Permit: 20260001582348']
SMALL_PRINT_PX, SMALL_PRINT_Y, SMALL_PRINT_WEIGHT = 20, (1140, 1176, 1212), 400           # line 1 shrinks to fit the safe width (16.25 px)
