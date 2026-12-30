# Naksha v2: poora luxury ghar

- `2-15_AM_naksha.pdf`: saare 22 page ek saath
- `1_` poori property, `2` neeche, `3` upar, `4` tehkhana, `5` naye kamron ki list
- Rang: hara = 3D mein ban chuka, sunehra = naya, laal = chhupa raasta

Abhi sirf naksha hai: naye kamre 3D mein nahi bane. Raat wali lines sirf ideas hain.

Dobara banana (`pip install shapely img2pdf pillow`, Playwright + Chromium):
`cd tools/naksha && python banao.py OUT && for f in OUT/*.svg; do node shot.cjs $f ${f%.svg}.png; done && python kitaab.py OUT ../../docs/naksha`
`python check.py` overlap, darwaze aur raaste jaanchta hai.

Kamron ke coordinates `neeche.py`, `upar.py`, `tehkhana.py`, `sthal.py` mein hain (game wala frame). Ghar jodte waqt yahi use karo.
