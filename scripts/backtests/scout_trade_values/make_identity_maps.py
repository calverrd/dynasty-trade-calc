"""m3.py loads map_x.npy / map_y.npy, a value-scale map from the builder's sandbox that no committed script writes.
The numbers m3_out.txt prints don't depend on it: Fable (brief 42) reproduced m3_out.txt exactly with this identity
stand-in. Run order: python3 regrade.py (writes flags.csv), python3 make_identity_maps.py, then
python3 m3.py <a clone of github.com/dynastyprocess/data> (about 70 seconds)."""
import numpy as np

np.save("map_x.npy", np.array([0, 100000]))
np.save("map_y.npy", np.array([0, 100000]))
print("wrote map_x.npy and map_y.npy (identity map, 0 to 100,000)")
