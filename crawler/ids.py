"""Stable, collision-free record ids.
id = crc32(normalised url) & 0x7fffffff (31 bits). With ~50k records a collision is expected sooner or later (birthday bound ~ n^2 / 2^32),
and text.json / affinity.bin / saved lists / the website are all keyed by id, so ids MUST be unique.
Rule: the oldest record (first_seen, then url key) keeps its id; a later colliding record gets crc32(url + '#' + n) for the first free n.
Once assigned, the id is stored in state.json and never changes again."""
import zlib
MASK = 0x7fffffff

def base_id(nurl):
    return zlib.crc32(nurl.encode()) & MASK

def salted_id(nurl, n):
    return zlib.crc32(f'{nurl}#{n}'.encode()) & MASK

class IdIndex:
    """owner: id -> url key. Build once from the stored positions (this also repairs existing collisions), then assign() every new record."""
    def __init__(self, pos):
        self.owner = {}
        self.changes = []              # (url key, old id, new id)
        self.resolve(pos)

    def _free(self, key):
        n = 1
        while True:
            i = salted_id(key, n)
            if i not in self.owner:
                return i
            n += 1

    def resolve(self, pos):
        """make every id in `pos` ({url key: record}) unique; returns the number of records re-numbered"""
        groups = {}
        for k, r in pos.items():
            groups.setdefault(r['id'], []).append(k)
        n0 = len(self.changes)
        self.owner = {i: ks[0] for i, ks in groups.items() if len(ks) == 1}
        for i, ks in groups.items():
            if len(ks) == 1:
                continue
            ks.sort(key=lambda k: (pos[k].get('first_seen') or '', k))
            self.owner[i] = ks[0]
            for k in ks[1:]:
                new = self._free(k)
                self.owner[new] = k
                self.changes.append((k, i, new))
                pos[k]['id'] = new
        return len(self.changes) - n0

    def assign(self, key, rec):
        """call right before pos[key] = rec for a NEW record; keeps rec['id'] unique"""
        i = rec.get('id')
        if i is None:
            i = rec['id'] = base_id(key)
        if self.owner.get(i, key) != key:
            rec['id'] = i = self._free(key)
            self.changes.append((key, None, i))
        self.owner[i] = key
        return rec
