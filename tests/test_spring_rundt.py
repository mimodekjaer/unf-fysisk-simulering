"""
test_spring_rundt.py  —  den vigtigste test.

Eleverne skal kunne åbne en notebook, køre setup-cellen, og derefter springe DIREKTE til
en hvilken som helst opgave. Denne test tjekker, at det faktisk holder:

For hver opgave startes et HELT FRISKT namespace. Kun setup-cellen køres — og derefter
netop den opgaves kodeceller. Ingen NameError må forekomme.

Den tjekker også for NAVNEKOLLISIONER: at ingen to opgaver binder det samme globale navn
til noget forskelligt (det er den fælde, der giver tavse fejl — en graf, der kører uden
fejl og viser noget helt andet, end overskriften påstår).

Kør:  python tests/test_spring_rundt.py      (fra rodmappen)

Testen kræver, at pakken er installeret, fx med ``pip install -e ".[byg]"`` —
den kører jo notebookenes setup-celle, og den importerer
``unf_fysisk_simulering``.
"""

import io
import json
import contextlib
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")

HER = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK_MAPPE = os.path.join(HER, os.pardir, "Numerisk")
NOTEBOOKS = ["01_ligninger_og_tilfaeldighed.ipynb",
             "02_haendelser_og_komplekse_systemer.ipynb"]


def uden_magi(kilde):
    """Fjern notebook-magi ("!pip install ...") fra en celle.

    Setup-cellen installerer pakken med ``!pip``. Det er Colab-syntaks, ikke
    Python, så exec() ville fejle på linjen. Her i testen er pakken allerede
    installeret, så vi springer den bare over. Kun linjer, der BEGYNDER med
    ! eller % (uden indrykning), fjernes — ellers ville vi kunne komme til at
    smadre en fortsat linje som "    % b)".
    """
    return "\n".join(l for l in kilde.split("\n") if not re.match(r"[!%]", l))


def celler(nb):
    return [(c["metadata"].get("id", c.get("id", "")), c["cell_type"],
             "".join(c["source"])) for c in nb["cells"]]


def opgave_grupper(nb):
    """Gruppér kodeceller efter opgave ud fra celle-id'et (opgave-07-kode0)."""
    grupper = {}
    for cid, slags, kilde in celler(nb):
        if slags != "code":
            continue
        m = re.match(r"(opgave-\d+)-kode\d+$", cid)
        if m:
            grupper.setdefault(m.group(1), []).append((cid, kilde))
    return grupper


def setup_kode(nb):
    for cid, slags, kilde in celler(nb):
        if cid == "setup":
            return kilde
    raise SystemExit("ingen setup-celle!")


def spring_rundt(fil):
    nb = json.load(open(os.path.join(NOTEBOOK_MAPPE, fil)))
    setup = setup_kode(nb)
    grupper = opgave_grupper(nb)
    fejl = []

    for opg, koder in sorted(grupper.items()):
        rum = {"__name__": "__main__"}          # HELT frisk namespace
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(uden_magi(setup), "<setup>", "exec"), rum)
                for cid, kilde in koder:
                    exec(compile(kilde, "<%s>" % cid, "exec"), rum)
        except Exception as e:
            fejl.append((opg, type(e).__name__, str(e).split("\n")[0][:90]))
        matplotlib.pyplot.close("all")

    print("  %-44s %2d opgaver med kode" % (fil, len(grupper)))
    for opg, slags, besked in fejl:
        print("     ✗ %s  %s: %s" % (opg, slags, besked))
    return len(grupper), fejl


def navnekollisioner(fil):
    """Hvilke globale navne bindes i MERE END ÉN opgave? Kun advarsel — men vigtig."""
    nb = json.load(open(os.path.join(NOTEBOOK_MAPPE, fil)))
    binder = {}
    for opg, koder in opgave_grupper(nb).items():
        for cid, kilde in koder:
            for m in re.finditer(r"^(\w+)\s*=[^=]|^def (\w+)|^class (\w+)",
                                 kilde, re.M):
                navn = m.group(1) or m.group(2) or m.group(3)
                binder.setdefault(navn, set()).add(opg)
    delte = {n: o for n, o in binder.items() if len(o) > 1}
    return delte


if __name__ == "__main__":
    print("SPRINGE-RUNDT-TEST — hver opgave køres i et frisk namespace")
    print("(kun setup-cellen er kørt først)\n")
    i_alt, alle_fejl = 0, 0
    for fil in NOTEBOOKS:
        n, fejl = spring_rundt(fil)
        i_alt += n
        alle_fejl += len(fejl)

    print("\nNAVNE, DER BINDES I FLERE OPGAVER (ufarligt, da hver opgave selv definerer")
    print("dem før brug — men her er de, hvis du vil se dem):")
    for fil in NOTEBOOKS:
        delte = navnekollisioner(fil)
        if delte:
            print("  %s:" % fil)
            for navn in sorted(delte):
                print("     %-22s %s" % (navn, ", ".join(sorted(delte[navn]))))

    print()
    if alle_fejl:
        print("✗ %d af %d opgaver FEJLEDE. Eleverne kan ikke springe frit rundt."
              % (alle_fejl, i_alt))
        sys.exit(1)
    print("✓ ALLE %d opgaver kan køres for sig selv. Man kan springe frit rundt." % i_alt)
