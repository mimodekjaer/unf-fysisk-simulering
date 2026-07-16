"""
byg_notebooks.py  —  bygger de to elev-notebooks.

Kør:  python byg/byg_notebooks.py     (fra rodmappen)

De færdige .ipynb-filer skrives til ``Numerisk/``, hvor eleverne henter dem.

Hver opgave bliver en SELVSTÆNDIG blok: eleven kan køre setup-cellen og derefter springe
direkte til en hvilken som helst opgave. Ingen opgave låner variable fra en anden.

Tre Colab-detaljer, der er verificeret og IKKE er valgfrie:
  1) Ankerlinks til overskrifter virker ikke i Colab. Kun ``#scrollTo=<celle-id>``, og
     celle-id'et skal stå i ``cell.metadata.id``.
  2) ``attachment:``-billeder virker ikke i Colab. Base64-data-URI gør.
  3) Gennemsigtig baggrund bliver usynlig i Colabs mørke tema -> altid hvid bund.
"""

import json
import os

import diagrammer

HER = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK_MAPPE = os.path.join(HER, os.pardir, "Numerisk")

SETUP = """# Kør denne celle FØRST! Den henter alle simulerings-værktøjerne.
# (Du skal IKKE uploade nogen filer — pip henter det hele.)
!pip install -q unf-fysisk-simulering

import numpy as np
import matplotlib.pyplot as plt
from unf_fysisk_simulering import *

print("Klar! numba aktiv:", HAR_NUMBA)"""

_BILLED_CACHE = {}


def billede(navn, alt):
    if navn not in _BILLED_CACHE:
        _BILLED_CACHE[navn] = diagrammer.som_base64(navn)
    return "![%s](data:image/png;base64,%s)" % (alt, _BILLED_CACHE[navn])


class Opgave:
    def __init__(self, nr, titel, fag, diagram, alt, system, metode, koder,
                 dintur, ekstra_md=None):
        self.nr = nr
        self.titel = titel
        self.fag = fag
        self.diagram = diagram
        self.alt = alt
        self.system = system
        self.metode = metode
        self.koder = koder            # liste af (kode, valgfri markdown foran)
        self.dintur = dintur
        self.ekstra_md = ekstra_md or {}

    @property
    def id(self):
        return "opgave-%02d" % self.nr


def celler_for(o):
    ud = []
    hoved = ["---", "",
             "## Opgave %d — %s" % (o.nr, o.titel),
             "*%s*" % o.fag, ""]
    hoved += ["**Systemet.** " + o.system.strip(), ""]
    if o.diagram:
        hoved += [billede(o.diagram, o.alt), ""]
    hoved += ["**Metoden.** " + o.metode.strip()]
    ud.append(("markdown", o.id, "\n".join(hoved)))

    for i, k in enumerate(o.koder):
        if isinstance(k, tuple):
            md, kode = k
            ud.append(("markdown", "%s-md%d" % (o.id, i), md.strip()))
        else:
            kode = k
        ud.append(("code", "%s-kode%d" % (o.id, i), kode.strip()))

    ud.append(("markdown", "%s-dintur" % o.id,
               "### 🔧 DIN TUR\n" + o.dintur.strip() +
               "\n\n[↑ Tilbage til indholdsfortegnelsen](#scrollTo=indhold)"))
    return ud


def byg(filnavn, titel, intro, dele, opgaver):
    """dele: liste af (deltitel, [opgavenumre]).  opgaver: liste af Opgave."""
    pr_nr = {o.nr: o for o in opgaver}

    # --- indholdsfortegnelse ---
    toc = ["## Indholdsfortegnelse", "",
           "Kør **setup-cellen** lige nedenfor, og spring så direkte til den opgave, du "
           "har lyst til. **Hver opgave kan køres for sig** — du behøver ikke have kørt "
           "de foregående.", ""]
    for deltitel, numre in dele:
        toc.append("**%s**" % deltitel)
        toc.append("")
        for n in numre:
            o = pr_nr[n]
            toc.append("* [Opgave %d — %s](#scrollTo=%s) · *%s*"
                       % (o.nr, o.titel, o.id, o.fag))
        toc.append("")
    toc.append("> 💡 I Colab kan du også slå **indholdsfortegnelsen** til i panelet "
               "til venstre — så kan du hoppe rundt derfra.")

    celler = [("markdown", "titel", "# %s\n\n%s" % (titel, intro.strip())),
              ("markdown", "indhold", "\n".join(toc)),
              ("code", "setup", SETUP)]

    for deltitel, numre in dele:
        slug = "del-" + deltitel.split(".")[0].strip().lower()
        celler.append(("markdown", slug,
                       "---\n# %s" % deltitel))
        for n in numre:
            celler += celler_for(pr_nr[n])

    # --- til nbformat ---
    ud = []
    for slags, cid, kilde in celler:
        linjer = kilde.split("\n")
        src = [l + "\n" for l in linjer[:-1]] + [linjer[-1]]
        c = {"cell_type": slags, "id": cid,
             "metadata": {"id": cid},          # <- det er DENNE, Colab bruger
             "source": src}
        if slags == "code":
            c["execution_count"] = None
            c["outputs"] = []
        ud.append(c)

    nb = {"cells": ud,
          "metadata": {
              "colab": {"provenance": [], "toc_visible": True},
              "kernelspec": {"display_name": "Python 3", "language": "python",
                             "name": "python3"},
              "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}

    os.makedirs(NOTEBOOK_MAPPE, exist_ok=True)
    sti = os.path.join(NOTEBOOK_MAPPE, filnavn)
    with open(sti, "w") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    kb = os.path.getsize(sti) / 1024
    print("  %-42s %3d celler  %6.0f KB  (%d opgaver)"
          % (filnavn, len(ud), kb, len(opgaver)))


if __name__ == "__main__":
    import opgaver_nb1
    import opgaver_nb2
    print("Bygger notebooks…")
    opgaver_nb1.byg_den(byg)
    opgaver_nb2.byg_den(byg)
    print("Færdig.")
