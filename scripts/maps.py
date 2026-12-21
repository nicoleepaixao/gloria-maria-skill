from mapgen import make_map
import sys
H = lambda *c: c
MAPS = {
 "exemplo": dict(stops=[("Lisboa", -9.14, 38.72, 0), ("Porto", -8.61, 41.15, 1)],
            colors=["#B9CBA9", "#D9A86C"], legs=[(0, 1, "land")], highlight=("Portugal",)),
}
if __name__ == "__main__":
    for k in (sys.argv[1:] or MAPS):
        m = dict(MAPS[k]); m.pop("world", None)
        m.setdefault("h_in", 4.4); make_map(f"/home/claude/maps/{k}.png", **m, w_in=7.2)
        print("ok", k)
