from compare_views import score
import numpy as np

a = np.zeros((4, 4, 4), np.uint8)
b = a.copy()
a[1:3, 1:3, :] = 255
b[1:3, 2:4, :] = 255
assert score(a, a)["exact_RGBA_px_fraction"] == 1
assert abs(score(a, b)["silhouette_IoU"] - 1/3) < 1e-10
for x, y in [(a, np.zeros_like(a)), (a, np.ones_like(a)*255)]:
    try:
        score(x, y)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid mask accepted")
print("compare_views: PASS")
