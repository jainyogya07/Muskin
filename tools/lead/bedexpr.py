def cl(n, mat, under=None, tile=None):
    d = cloth.get(n); F = cloth.tri(d["F"]); s = np.r_[d["S"], d["S"]]; T = TILE.get(mat, 1.); g = Geo(d["V"], F, d["UV"] / T, mat, 80); return g
