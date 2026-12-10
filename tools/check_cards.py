"""Verify Sieben/Morris's 18-move plain-text certificate by induction on height."""
import hashlib
import sys
from pathlib import Path


if not __debug__:
    raise RuntimeError("Run without -O so every assertion is active.")


ORIENTATIONS = [
    (1, 0, 0, 1), (-1, 0, 0, 1), (0, -1, 1, 0), (0, 1, 1, 0),
    (-1, 0, 0, -1), (1, 0, 0, -1), (0, 1, -1, 0), (0, -1, -1, 0),
]
SHAPE = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (4, 1)]


def moved(points, orientation, dx, dy):
    a, b, c, d = ORIENTATIONS[orientation]
    return {(a*x + b*y + dx, c*x + d*y + dy) for x, y in points}


def won(black):
    for k in range(8):
        shape = moved(SHAPE, k, 0, 0)
        if any(all((cx+x, cy+y) in black for x, y in shape) for cx, cy in black):
            return True
    return False


def parse(line):
    data = iter(map(int, line.split()))
    def point():
        return next(data), next(data)
    def points():
        return {point() for _ in range(next(data))}
    def hint(j):
        return (j, next(data), next(data), next(data)) if j >= 0 else None
    height, play, owned, support = next(data), point(), points(), points()
    outside = hint(next(data))
    replies = {point(): hint(next(data)) for _ in range(next(data))}
    assert next(data, None) is None
    return height, play, owned, support, outside, replies


def verify(filename, profile=False):
    raw = Path(filename).read_bytes()
    header, *lines = filter(str.strip, raw.decode().splitlines())
    magic, rows, cols, root, ori, dx, dy = header.split()
    assert magic == "snaky-cards-txt-v1"
    rows, cols, root, ori, dx, dy = map(int, (rows, cols, root, ori, dx, dy))
    cards = list(map(parse, lines))
    transitions = wins = 0
    for i, (height, play, owned, support, outside, replies) in enumerate(cards):
        assert height >= 1 and play in support
        after = owned | {play}
        if won(after):
            wins += 1
            continue
        for w in [None, *(support-after)]:
            hint = outside if w is None else replies[w]
            assert hint is not None, (i, w)
            j, o, x, y = hint
            assert 0 <= j < len(cards)
            h2, _, owned2, support2, _, _ = cards[j]
            assert h2 < height
            assert moved(owned2, o, x, y) <= after
            mapped = moved(support2, o, x, y)
            assert mapped <= support and w not in mapped, (i, j, w)
            transitions += 1
    height, _, empty, support, _, _ = cards[root]
    assert not empty
    assert all(0 <= x < cols and 0 <= y < rows for x,y in moved(support, ori, dx, dy))
    print(f"VALID: {len(cards)} cards, {wins} terminal cards, {transitions} checked replies incl. pass")
    print(f"Root {root}: {height} Black moves, {len(support)} support cells in {cols}x{rows}")
    print(f"Git blob = {hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()}")
    if profile:
        _,first,_,support,default,replies = cards[root]
        assert default is not None
        bounds = {w: 1+cards[replies[w][0]][0] for w in support-{first}}
        outside = 1+cards[default[0]][0]
        hard = sorted((x-first[0],y-first[1]) for (x,y),v in bounds.items() if v>17)
        print(f"Total Black moves outside root support <= {outside}.")
        print(f"Offsets in root support with bound >17: {hard}")
        for wx,wy in hard:
            w=(first[0]+wx,first[1]+wy)
            j,o,sx,sy=replies[w]
            _,p2,a2,s2,default2,replies2=cards[j]
            p2g=next(iter(moved([p2],o,sx,sy)))
            offset2=(p2g[0]-first[0],p2g[1]-first[1])
            if default2 is None:
                continue
            missing=[]
            for q,t in replies2.items():
                qw=next(iter(moved([q],o,sx,sy)))
                if qw in (first,w,p2g) or 2+cards[t[0]][0]<=17:
                    continue
                missing.append((qw[0]-first[0],qw[1]-first[1]))
            print(f"W1 {(wx,wy)}, B2 {offset2}, W2 exceptions {sorted(missing)}, "
                  f"outside W2 support <= {2+cards[default2[0]][0]} total.")


if __name__ == "__main__":
    args=[a for a in sys.argv[1:] if a!="--profile"]
    verify(args[0] if args else Path(__file__).with_name("cards-17x17-18.txt"), "--profile" in sys.argv)
