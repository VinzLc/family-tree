# -*- coding: utf-8 -*-
"""L'arbre lui-même : parcours BFS des générations, lignées, rangées et liens FATREE."""
import json

from .constants import AIEUL_TERMS


class TreeViewMixin:
    # ----- generations ------------------------------------------------------
    def generations(self):
        from collections import defaultdict, deque
        gens = defaultdict(list)
        seen, q = set(), deque([(self.R["rootUnionId"], 1)])
        while q:
            uid, g = q.popleft()
            if not uid or uid in seen or uid not in self.unions:
                continue
            seen.add(uid)
            gens[g].append(uid)
            for pid in self.unions[uid]["partners"]:
                puid = (self.people[pid].get("parents") or {}).get("unionId")
                if puid:
                    q.append((puid, g + 1))
        return gens

    @staticmethod
    def gen_label(n):
        if n == 1:
            return "Parents"
        if n == 2:
            return "Grands-parents"
        if n == 3:
            return "Arrière-grands-parents"
        term = AIEUL_TERMS.get(n)
        return ("%s · %dᵉ génération" % (term, n)) if term else ("%dᵉ génération" % n)

    def branches(self, gens):
        """Étiquette chaque union ancestrale selon la lignée à laquelle elle appartient :
        's0'/'s1' = les deux branches issues des grands-parents (ex. Jastrzębski vs Leclercq).
        Renvoie (branch_of{uid->tag}, branch_name{tag->surname})."""
        branch_of, branch_name = {}, {}
        g2 = gens.get(2, [])
        if not g2:
            return branch_of, branch_name
        for i, pid in enumerate(self.unions[g2[0]]["partners"][:2]):
            tag = "s%d" % i
            branch_name[tag] = self.people[pid]["names"]["surname"]
            start = (self.people.get(pid, {}).get("parents") or {}).get("unionId")
            stack = [start]
            while stack:
                u = stack.pop()
                if not u or u in branch_of or u not in self.unions:
                    continue
                branch_of[u] = tag
                for ppid in self.unions[u]["partners"]:
                    stack.append((self.people.get(ppid, {}).get("parents") or {}).get("unionId"))
        return branch_of, branch_name

    def tree_html(self):
        gens = self.generations()
        if not gens:
            return ""
        lo, hi = min(gens), max(gens)
        rendered = {u for uids in gens.values() for u in uids}
        branch_of, self._branch_name = self.branches(gens)
        out = ['<div class="tree-wrap" id="treeWrap">']
        out.append('<div class="tree-scroll" id="treeScroll">')
        out.append('<div class="tree" id="tree">')
        out.append('<svg class="tree-links" id="treeLinks" aria-hidden="true">'
                   '<path class="branch-s0" d=""></path><path class="branch-s1" d=""></path>'
                   '<path d=""></path></svg>')
        labels = []  # étiquettes rendues hors du scroll, positionnées par JS en face de leur rangée
        for g in range(hi, lo - 1, -1):
            uids = gens.get(g, [])
            if not uids:
                continue
            # ancêtres directs au centre (jamais déplacés) ; alliés répartis de part et
            # d'autre pour que le cœur reste visuellement l'axe de la génération suivante
            core = [u for u in uids if self.unions[u].get("tier") != "extended"]
            ext = [u for u in uids if self.unions[u].get("tier") == "extended"]
            left, right = ext[0::2], ext[1::2]
            n_ext = sum(len(self.unions[u]["partners"]) for u in ext)
            out.append('<div class="gen-row" data-gen="%d">' % g)
            out.append('<div class="ancestors">')
            for uid in list(reversed(left)):
                out.append(self.union_stack(uid))
            out.append('<div class="core-anchor">')
            for uid in core:
                out.append(self.union_stack(uid))
            out.append('</div>')
            for uid in right:
                out.append(self.union_stack(uid))
            out.append('</div>')  # ancestors
            out.append('</div>')  # gen-row
            lb = '<div class="gen-side" data-gen="%d"><p class="gen-label">%s</p>' % (g, self.gen_label(g))
            if n_ext:
                lb += ('<button class="gen-ext-btn" data-gen="%d" data-n="%d" aria-expanded="false">'
                       '＋ %d allié%s</button>' % (g, n_ext, n_ext, "s" if n_ext > 1 else ""))
            labels.append(lb + '</div>')
        out.append('</div>')  # tree
        out.append('</div>')  # tree-scroll
        out.append('<div class="gen-labels" id="genLabels">%s</div>' % "".join(labels))
        out.append('</div>')  # tree-wrap
        out.append('<p class="continues">%s</p>' % self.R.get("continues", ""))
        # filiation links : [enfant (personne), union-parent, classe-lignée].
        # On relie chaque couple de parents à LEUR enfant précis (la personne), pas au
        # centre du couple de l'enfant — sinon on ne sait plus qui descend de qui.
        # Les frères/sœurs collatéraux sont inclus : ils forkent du même couple parent.
        rendered_persons = []
        seen = set()
        # ordre stable (générations puis ordre de déclaration) : itérer le set
        # `rendered` rendait le build non déterministe (ordre de FATREE.links)
        ordered_unions = [u for g in range(hi, lo - 1, -1) for u in gens.get(g, [])]
        for U in ordered_unions:
            for pid in self.unions[U]["partners"]:
                for c in [pid] + self.collateral_sibs_for(pid):
                    if c not in seen:
                        seen.add(c)
                        rendered_persons.append(c)
        links = []
        for pid in rendered_persons:
            pu = (self.people.get(pid, {}).get("parents") or {}).get("unionId")
            if pu and pu in rendered:
                links.append([pid, pu, branch_of.get(pu, "")])
        # cousins épinglés (treeCousin) : lien personne -> personne (carte du parent
        # collatéral), coloré comme la lignée dont ce parent descend
        for p in self.data["people"]:
            tc = p.get("treeCousin") or {}
            target = tc.get("linkTo")
            if not target or tc.get("besideUnion") not in rendered:
                continue
            tpu = (self.people.get(target, {}).get("parents") or {}).get("unionId")
            links.append([p["id"], target, branch_of.get(tpu, "")])
        out.append('<script>var FATREE=%s;</script>'
                   % json.dumps({"links": links}, ensure_ascii=False))
        return "\n".join(out)
