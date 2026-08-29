"""Real font metrics. Guessing px-per-character shipped a broken swimlane once."""
from PIL import ImageFont
_F = {}
def _f(size, bold=False):
    k = (size, bold)
    if k not in _F:
        p = ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold
             else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        _F[k] = ImageFont.truetype(p, size)
    return _F[k]
def w(text, size, bold=False):
    """Advance width in px. DejaVu runs wider than system-ui, so this errs safe."""
    return _f(int(round(size)), bold).getlength(text)
def fit(text, size, limit, bold=False):
    """Truncate to an ellipsis that fits inside limit px."""
    if w(text, size, bold) <= limit: return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo+hi)//2
        if w(text[:mid]+'…', size, bold) <= limit: lo = mid+1
        else: hi = mid
    return text[:max(0, lo-1)]+'…'
