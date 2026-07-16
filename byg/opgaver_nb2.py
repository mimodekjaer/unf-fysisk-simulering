"""Indholdet til notebook 2 — "Hændelser, gitre og komplekse systemer"."""

from byg_notebooks import Opgave

O = []


def _(nr, titel, fag, diagram, alt, system, metode, koder, dintur):
    O.append(Opgave(nr, titel, fag, diagram, alt, system, metode, koder, dintur))


FARVER_SIR = """from matplotlib.colors import ListedColormap
farver_sir = ListedColormap(["#4C72B0", "#C44E52", "#BBBBBB"])   # blå=rask, rød=syg, grå=immun"""

# ======================================================================
# DEL A — Poisson-processer og Gillespie
# ======================================================================
_(1, "Radioaktivt henfald som tilfældige hændelser", "fysik",
  "poisson_tidslinje", "Hændelser markeret på en tidslinje, med eksponentialfordelte ventetider",
  """
Indtil nu har tilfældigheden været "glidende". Nu ser vi på **diskrete hændelser**, der
sker ét ad gangen på tilfældige tidspunkter: et radioaktivt henfald, en kunde der træder
ind i en butik, en kemisk reaktion.

Sådanne hændelser beskrives af en **Poisson-proces**: hændelser sker med en fast
gennemsnitlig **rate** $\\lambda$, og hver hændelse er helt uafhængig af de forrige —
ligesom en terning er ligeglad med, hvad du slog sidst.

Det er det **samme** henfald som i notebook 1, Opgave 4 — men der så vi det glatte
gennemsnit $N_0e^{-\\lambda t}$, her ser vi de enkelte, tilfældige hændelser bag.
""",
  "`simuler_poisson(rate, t_slut, metode=\"haendelse\")` — springer direkte til næste hændelse.",
  ["""
# ===== Værdier du kan ændre =====
rate   = 1.0    # gennemsnitlig rate (hændelser pr. sekund)
t_slut = 10.0   # hvor længe vi simulerer (s)
seed   = 1      # sæt til None for en ny tilfældig kørsel hver gang
# ================================

tider = simuler_poisson(rate, t_slut, metode="haendelse", seed=seed)
print("antal henfald:", len(tider))

plt.eventplot(tider, colors="C0")
plt.xlabel("tid [s]"); plt.yticks([]); plt.title("Henfald sker tilfældigt i tid");
"""],
  """
1. Kør cellen flere gange (sæt `seed = None`). Kommer der lige mange henfald hver gang?
   Hvorfor ikke?
2. Fordobl raten. Hvad sker der med antallet af streger?
3. **Overslag:** Med $\\lambda = 1$ pr. sekund i 10 sekunder — hvor mange henfald forventer
   du i gennemsnit? Passer det?
""")

_(2, "Hvor mange, og hvor længe imellem?", "metode",
  "poisson_tidslinje", "Hændelser på en tidslinje og fordelingen af ventetider",
  """
Én kørsel af en Poisson-proces fortæller os ikke så meget — den er jo tilfældig. Men kører
vi den **rigtig mange gange**, dukker to tydelige mønstre op: ét for *hvor mange* hændelser
der sker, og ét for *hvor længe* der går imellem dem.

Kører vi processen mange gange, fordeler **antallet** sig pænt omkring
$\\lambda\\cdot t_\\text{slut}$.

Og **ventetiden** mellem to hændelser er *eksponentialfordelt*: korte ventetider er mest
almindelige, lange er sjældne. Det er en direkte konsekvens af, at hændelserne er
uafhængige.
""",
  "`simuler_poisson` kørt mange gange + `plot_histogram`.",
  ["""
# ===== Værdier du kan ændre =====
rate           = 2.0    # gennemsnitlig rate (hændelser pr. sekund)
t_slut         = 20.0   # hvor længe hver kørsel varer (s)
antal_koersler = 2000   # hvor mange gange vi gentager forsøget
# ================================

antal_per_koersel = [len(simuler_poisson(rate, t_slut, metode="haendelse"))
                     for _ in range(antal_koersler)]
plot_histogram(antal_per_koersel, bins=range(0, 80),
               titel=f"Antal hændelser pr. kørsel (forventet ≈ {rate*t_slut:.0f})",
               xlabel="antal hændelser", ylabel="antal kørsler");
""", """
# ===== Værdier du kan ændre =====
rate   = 5.0      # gennemsnitlig rate (hændelser pr. sekund)
t_slut = 1000.0   # lang kørsel, så vi får mange ventetider at måle på (s)
seed   = 2        # skift tal (eller None) for en ny kørsel
# ================================

tider = simuler_poisson(rate, t_slut, metode="haendelse", seed=seed)
ventetider = np.diff(tider)
plt.hist(ventetider, bins=60, density=True, alpha=0.6, label="simuleret")
x = np.linspace(0, ventetider.max(), 200)
plt.plot(x, rate*np.exp(-rate*x), "k--", label="$\\\\lambda e^{-\\\\lambda t}$")
plt.xlabel("ventetid mellem hændelser"); plt.ylabel("tæthed")
plt.title("Ventetiden er eksponentialfordelt"); plt.legend();
"""],
  """
1. Tegn fordelingen af **antal** henfald pr. kørsel. Hvad er gennemsnittet cirka?
   (Sammenlign med $\\lambda\\, t_{\\max}$.)
2. Tegn fordelingen af **ventetiden** mellem henfald. Hvilken kurve er det?
3. **Tænk:** Den mest almindelige ventetid er tæt på **nul**. Er det ikke mærkeligt — burde
   den ikke være omkring gennemsnittet? Forklar.
""")

_(3, "Samme proces, to metoder", "metode",
  "tids_vs_haendelse", "Tids-drevet simulering spilder skridt; hændelses-drevet springer direkte til næste hændelse",
  """
Vi kan simulere den *samme* Poisson-proces på to måder:

| Metode | Idé | Svaghed / styrke |
|---|---|---|
| **Tids-drevet** (`"tid"`) | gå frem med fast $\\Delta t$; en hændelse sker, hvis $u<\\lambda\\Delta t$ | enkel, men **spilder** skridt, når intet sker. Kræver $\\lambda\\Delta t<1$ |
| **Hændelses-drevet** (`"haendelse"`) | spring direkte til næste hændelse: $\\tau=-\\ln(u)/\\lambda$ | ingen spildte skridt — meget hurtigere for sjældne hændelser |

Begge er **korrekte** simuleringer af den samme fysiske proces.
""",
  "`simuler_poisson(..., metode=\"tid\", dt=...)` mod `metode=\"haendelse\"`.",
  ["""
# ===== Værdier du kan ændre =====
rate         = 5.0    # gennemsnitlig rate (hændelser pr. sekund)
t_slut       = 10.0   # hvor længe vi simulerer (s)
dt_for_stort = 0.5    # med vilje FOR stort: lambda*dt = 2.5 > 1  ->  fejl
dt           = 0.01   # et lovligt tidsskridt (lambda*dt < 1)
# ================================

try:
    simuler_poisson(rate=rate, t_slut=t_slut, dt=dt_for_stort, metode="tid")   # for stort dt!
except ValueError as fejl:
    print("Fejl (som forventet):", fejl)

# ret dt her, så lambda*dt < 1:
tider_tid = simuler_poisson(rate=rate, t_slut=t_slut, dt=dt, metode="tid")
tider_hae = simuler_poisson(rate=rate, t_slut=t_slut, metode="haendelse")
print("tids-drevet:      antal =", len(tider_tid))
print("hændelses-drevet: antal =", len(tider_hae), " (begge ≈ 50)")
"""],
  """
1. Cellen bruger med vilje et **for stort** $\\Delta t$. Læs fejlmeddelelsen og forklar med
   egne ord, hvorfor reglen $\\lambda\\Delta t < 1$ findes.
2. Ret `dt`, så det virker, og tjek at antallet passer med det hændelses-drevne resultat.
3. **Overslag (i hovedet):** Et svagt præparat har $\\lambda = 0{,}001$ henfald pr. sekund,
   og vi vil simulere i 1000 sekunder.
   * Hvor mange henfald sker der i gennemsnit?
   * Tids-drevet med $\\Delta t = 0{,}01$ s kræver hvor mange tidsskridt? Hvor mange af dem
     er **spildte**?
   * Forklar med tallene, hvorfor hændelses-drevet simulering er så meget hurtigere for
     sjældne hændelser.
""")

_(4, "Gillespie: flere reaktioner på én gang", "kemi",
  "gillespie_flow", "Gillespie-algoritmen: først hvornår sker den næste reaktion, så hvilken",
  """
Hvad nu, hvis **flere** ting kan ske? Gillespie-algoritmen er den hændelses-drevne metode
udvidet til flere reaktioner. Den stiller to spørgsmål, igen og igen:

1. **Hvornår** sker den næste reaktion? ($\\tau = -\\ln(u)/\\sum r_i$)
2. **Hvilken** af dem er det? (trækkes med chance proportional med raten)

Du beskriver hver reaktion som et par:

* en **rate-funktion** `rate(tilstand)` — hvor hurtigt reaktionen sker lige nu, og
* en **ændring** — hvad der lægges til antallene, når reaktionen sker.

For kæden $A \\to B \\to C$: når $A\\to B$ sker, mister vi ét $A$ og får ét $B$, altså
ændringen `[-1, +1, 0]`.
""",
  "`simuler_gillespie(start_tilstand, reaktioner, t_slut)`",
  ["""
# ===== Værdier du kan ændre =====
k1         = 1.0          # rate for A -> B
k2         = 0.5          # rate for B -> C
start_kemi = [200, 0, 0]  # start: [antal A, antal B, antal C]
t_slut     = 12.0         # hvor længe vi simulerer
seed       = 3            # skift tal (eller None) for en ny kørsel
# ================================

reaktioner_kemi = [
    (lambda s: k1*s[0], np.array([-1, +1,  0])),   # A -> B  (rate = k1 * antal A)
    (lambda s: k2*s[1], np.array([ 0, -1, +1])),   # B -> C  (rate = k2 * antal B)
]

t, y = simuler_gillespie(start_kemi, reaktioner_kemi, t_slut=t_slut, seed=seed)

plt.step(t, y[:,0], where="post", label="A")
plt.step(t, y[:,1], where="post", label="B")
plt.step(t, y[:,2], where="post", label="C")
plt.xlabel("tid"); plt.ylabel("antal molekyler"); plt.title("A → B → C (Gillespie)")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Kør cellen. Hvorfor er kurverne **trapper** og ikke glatte?
2. B stiger først og falder så. Forklar hvorfor ud fra de to reaktioner.
3. Kør cellen igen med et andet `seed`. Får du præcis den samme kurve? Skal du det?
4. ⭐ Skru på `k2`. Hvad sker der med den maksimale mængde af B?
""")

_(5, "Få mod mange molekyler", "kemi",
  "faa_vs_mange", "Med få molekyler dominerer tilfældigheden; med mange bliver kurven glat som en differentialligning",
  """
Her er en af de vigtigste pointer i hele emnet. Den *samme* reaktion ser helt forskellig ud,
alt efter hvor mange molekyler der er:

* **Få** molekyler → hakkede, uforudsigelige kurver. Tilfældigheden dominerer.
* **Mange** molekyler → glatte kurver, der ligner differentialligningen.

Det er derfor, vi *nogle gange* skal bruge en stokastisk simulering frem for en
differentialligning: **når antallene er små, lyver det glatte gennemsnit.**

Og en celle indeholder tit kun en håndfuld kopier af et bestemt molekyle.
""",
  "`simuler_gillespie` med få og mange molekyler — og `simuler_differential` til sammenligning.",
  ["""
# ===== Værdier du kan ændre =====
k1               = 1.0        # rate for A -> B
k2               = 0.5        # rate for B -> C
t_slut           = 12.0       # hvor længe vi simulerer
antal_A_vaerdier = [20, 5000]  # de to molekyle-antal vi sammenligner (få mod mange)
# ================================

reaktioner_kemi = [
    (lambda s: k1*s[0], np.array([-1, +1,  0])),
    (lambda s: k2*s[1], np.array([ 0, -1, +1])),
]

def koer_kemi(antal_A):
    t, y = simuler_gillespie([antal_A, 0, 0], reaktioner_kemi, t_slut)
    return t, y / antal_A      # normalisér, så vi kan sammenligne

fig, akser = plt.subplots(1, 2, figsize=(11, 4))
for ax, A0 in zip(akser, antal_A_vaerdier):
    t, y = koer_kemi(A0)
    ax.step(t, y[:,0], where="post", label="A")
    ax.step(t, y[:,1], where="post", label="B")
    ax.step(t, y[:,2], where="post", label="C")
    ax.set_title(f"{A0} molekyler"); ax.set_xlabel("tid"); ax.legend(); ax.grid(alpha=0.3)
akser[0].set_ylabel("andel");
""",
   ("""Og hvordan ser det ud sammenlignet med **differentialligningen** (metoden fra
notebook 1)?""", """
# ===== Værdier du kan ændre =====
k1              = 1.0    # rate for A -> B
k2              = 0.5    # rate for B -> C
t_slut          = 12.0   # hvor længe vi simulerer
dt              = 0.01   # tidsskridt for differentialligningen
antal_molekyler = 5000   # antal molekyler i Gillespie-kørslen
# ================================

reaktioner_kemi = [
    (lambda s: k1*s[0], np.array([-1, +1,  0])),
    (lambda s: k2*s[1], np.array([ 0, -1, +1])),
]

def kemi_ode(t, y):
    A, B, C = y
    return np.array([-k1*A, k1*A - k2*B, k2*B])

t_ode, y_ode = simuler_differential(kemi_ode, [1.0, 0, 0], t_slut, dt)
t_g, y_g = simuler_gillespie([antal_molekyler, 0, 0], reaktioner_kemi, t_slut)
y_g = y_g / antal_molekyler

plt.plot(t_ode, y_ode[:,1], "k--", lw=2, label="ODE: B (differentialligning)")
plt.step(t_g, y_g[:,1], where="post", alpha=0.7, label=f"Gillespie: B ({antal_molekyler} molekyler)")
plt.xlabel("tid"); plt.ylabel("andel B"); plt.title("Mange molekyler ≈ differentialligningen")
plt.legend(); plt.grid(alpha=0.3);
""")],
  """
1. Kør med få molekyler (20) og med mange (5000). Beskriv forskellen i, hvor "hakkede"
   kurverne er.
2. Sammenlign de mange molekyler med den glatte differentialligning. **Hvornår er det
   vigtigt at bruge en stokastisk simulering frem for en differentialligning?**
3. ⭐ Prøv `A0 = 5`. Kør cellen fem gange. Hvor forskellige bliver kurverne?
""")

_(6, "Stokastisk SIR: dør epidemien ud?", "biologi",
  "sir_kasser", "SIR-modellen som to reaktioner: smitte og helbredelse",
  """
Den **samme** SIR-model som i notebook 1, Opgave 5 — men nu som tilfældige hændelser. To
reaktioner: smitte ($S\\to I$) og helbredelse ($I\\to R$).

Med få smittede i starten kan epidemien **dø ud ved et rent tilfælde**, selvom $R_0>1$.
De første par smittede kan simpelthen nå at blive raske, før de får smittet nogen.

Det "ser" differentialligningen **aldrig** — den får altid en epidemi. Kør cellen flere
gange!
""",
  "`simuler_gillespie` med de samme $\\beta$ og $\\gamma$ som differentialligningen.",
  ["""
# ===== Værdier du kan ændre =====
beta           = 0.4           # smitterate
gamma          = 0.1           # helbredelsesrate
N              = 1000          # befolkningens størrelse
start          = [990, 10, 0]  # start: [S, I, R]
t_slut         = 150           # hvor længe vi simulerer (dage)
antal_koersler = 6             # hvor mange kørsler vi tegner oven i hinanden
# ================================

reaktioner_sir = [
    (lambda s: beta * s[0] * s[1] / N, np.array([-1, +1,  0])),   # smitte: S->I
    (lambda s: gamma * s[1],           np.array([ 0, -1, +1])),   # helbredelse: I->R
]

plt.figure()
for koersel in range(antal_koersler):
    t, y = simuler_gillespie(start, reaktioner_sir, t_slut=t_slut)
    plt.plot(t, y[:,1], alpha=0.8)
plt.xlabel("dage"); plt.ylabel("antal syge (I)")
plt.title(f"{antal_koersler} kørsler af samme epidemi — nogle dør ud, andre eksploderer")
plt.grid(alpha=0.3);
"""],
  """
1. Kør modellen 5–10 gange. Hvorfor giver den **ikke** det samme hver gang, selvom $R_0$ er
   den samme?
2. Start med kun **2** smittede (`[998, 2, 0]`). Cirka hvor ofte dør epidemien helt ud, før
   den tager fart? Diskutér, hvorfor den glatte differentialligning aldrig "ser" den mulighed.
3. ⭐ Sænk $R_0=\\beta/\\gamma$ mod 1 (fx `beta = 0.12`). Hvad sker der med chancen for en
   stor epidemi?
""")

_(7, "✏️ Fyld selv reaktionerne ud: kø i en butik", "samfund",
  "butikskoe", "Kunder ind med raten lambda, ekspederes ud med raten mu gange antallet i køen",
  """
Kunder ankommer til en butik (en Poisson-proces med rate $\\lambda$), og de bliver
ekspederet og går igen — med en rate, der **vokser med antallet i køen** (jo flere kunder,
jo flere bliver færdige pr. minut).

Det er **præcis samme slags model som kemien** ovenfor — bare med kunder i stedet for
molekyler. Skriv selv de to reaktioner.
""",
  "`simuler_gillespie` — men **du** skriver reaktionerne.",
  ["""
# ===== Værdier du kan ændre =====
lam_ind = 3.0     # kunder ind pr. minut
mu_ud   = 1.0     # ekspeditionsrate pr. kunde i køen
start   = [0]     # antal kunder i butikken ved start
t_slut  = 60.0    # hvor længe vi simulerer (min)
seed    = 10      # skift tal (eller None) for en ny kørsel
# ================================

# tilstand = [antal kunder i butikken]
# DIN OPGAVE: udfyld de to reaktioner.
reaktioner_butik = [
    (lambda s: 0.0, np.array([+1])),   # KUNDE IND: erstat 0.0 med lam_ind
    (lambda s: 0.0, np.array([-1])),   # KUNDE UD:  erstat 0.0 med mu_ud * s[0]
]

t, y = simuler_gillespie(start, reaktioner_butik, t_slut=t_slut, seed=seed)
plt.step(t, y[:,0], where="post")
plt.xlabel("tid [min]"); plt.ylabel("antal kunder i butikken")
plt.title("Kø i en butik (fyld reaktionerne ud!)"); plt.grid(alpha=0.3)
print("gennemsnitligt antal kunder:", round(y[:,0].mean(), 2))
"""],
  """
1. **Udfyld de to reaktioner selv:** "kunde ind" med rate $\\lambda$, og "kunde ud" med rate
   $\\mu\\cdot(\\text{antal i køen})$.
2. Kør simuleringen og aflæs det gennemsnitlige antal kunder. Sammenlign med overslaget
   $\\lambda/\\mu$.
3. **Tænk:** Hvad sker der med køen, hvis $\\lambda$ bliver **større** end $\\mu$ — altså hvis
   der kommer kunder ind hurtigere, end butikken kan ekspedere dem? Prøv `lam_ind = 5.0`,
   `mu_ud = 1.0`.
""")

_(8, "Støj i generne: hvorfor er to ens celler ikke ens?", "systembiologi",
  "stoej_i_gener", "To celler med præcis samme gen ender med vidt forskellige antal proteiner",
  """
Det er **præcis den samme model** som i notebook 1, Opgave 10 (fra gen til protein). Men
differentialligningen dér skjuler noget vigtigt: den lader, som om der er *4,0* mRNA i
cellen.

Der er ikke 4,0 mRNA. Der er **4 mRNA — eller 3, eller 6, eller 0.** Molekyler er hele tal,
og de bliver lavet og nedbrudt på tilfældige tidspunkter. Når der kun er en håndfuld af
dem, er tilfældigheden ikke en detalje: den er hele historien.

| Hændelse | Rate | Ændring |
|---|---|---|
| der laves et mRNA | $k_m$ | mRNA $+1$ |
| et mRNA nedbrydes | $d_m \\cdot m$ | mRNA $-1$ |
| der laves et protein | $k_p \\cdot m$ | protein $+1$ |
| et protein nedbrydes | $d_p \\cdot p$ | protein $-1$ |
""",
  "`simuler_gillespie` — samme model, anden motor.",
  ["""
# ===== Værdier du kan ændre =====
k_m    = 2.0          # der laves mRNA med denne rate (samme som notebook 1, Opgave 10)
d_m    = 0.5          # nedbrydningsrate pr. mRNA
k_p    = 5.0          # proteiner lavet pr. mRNA pr. tid
d_p    = 0.2          # nedbrydningsrate pr. protein
start  = [0.0, 0.0]   # start: [antal mRNA, antal proteiner]
t_slut = 60.0         # hvor længe vi simulerer (min)
seed   = 1            # skift tal (eller None) for en ny kørsel
# ================================

p_stjerne = k_p * (k_m/d_m) / d_p        # differentialligningens svar: 100 proteiner

reaktioner_gen = [
    (lambda s: k_m,          np.array([+1.0,  0.0])),   # der laves et mRNA
    (lambda s: d_m * s[0],   np.array([-1.0,  0.0])),   # et mRNA nedbrydes
    (lambda s: k_p * s[0],   np.array([ 0.0, +1.0])),   # der laves et protein
    (lambda s: d_p * s[1],   np.array([ 0.0, -1.0])),   # et protein nedbrydes
]

t_g, tilstand = simuler_gillespie(start, reaktioner_gen, t_slut=t_slut, seed=seed)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.step(t_g, tilstand[:, 0], where="post")
ax1.axhline(k_m/d_m, color="k", ls="--", label="differentialligningen")
ax1.set_xlabel("tid (min)"); ax1.set_ylabel("antal mRNA")
ax1.set_title("mRNA i ÉN celle — hele tal, og de hopper!")
ax1.legend(); ax1.grid(alpha=0.3)
ax2.step(t_g, tilstand[:, 1], where="post", color="#C44E52")
ax2.axhline(p_stjerne, color="k", ls="--", label="differentialligningen")
ax2.set_xlabel("tid (min)"); ax2.set_ylabel("antal proteiner")
ax2.set_title("Protein i ÉN celle")
ax2.legend(); ax2.grid(alpha=0.3);
""",
   ("""Kør cellen ovenfor igen med et andet `seed` — du får en helt anden kurve. Det er ikke
en fejl. **Sådan er cellen.**

Nu det vigtige spørgsmål: hvis vi kigger på **mange celler med præcis det samme gen**, hvor
forskellige er de så?""", """
# ===== Værdier du kan ændre =====
k_m          = 2.0    # mRNA-produktionsrate
d_m          = 0.5    # mRNA-nedbrydningsrate
k_p          = 5.0    # proteiner pr. mRNA pr. tid
d_p          = 0.2    # protein-nedbrydningsrate
antal_celler = 120    # hvor mange celler vi kigger på
t_slut       = 60.0   # hvor længe hver celle simuleres (min)
# ================================

p_stjerne = k_p * (k_m/d_m) / d_p

reaktioner_gen = [
    (lambda s: k_m,          np.array([+1.0,  0.0])),
    (lambda s: d_m * s[0],   np.array([-1.0,  0.0])),
    (lambda s: k_p * s[0],   np.array([ 0.0, +1.0])),
    (lambda s: d_p * s[1],   np.array([ 0.0, -1.0])),
]

proteintal = []
for celle in range(antal_celler):
    t_g, tilstand = simuler_gillespie([0.0, 0.0], reaktioner_gen, t_slut=t_slut, seed=celle)
    proteintal.append(tilstand[-1, 1])
proteintal = np.array(proteintal)

ax = plot_histogram(proteintal, bins=20,
                    titel=f"{antal_celler} celler med præcis det SAMME gen",
                    xlabel="antal proteiner i cellen", ylabel="antal celler")
ax.axvline(p_stjerne, color="k", ls="--", lw=2, label="differentialligningens svar")
ax.legend()

print("Differentialligningen siger:  %.0f proteiner i ALLE celler" % p_stjerne)
print("Gillespie siger:              i gennemsnit %.0f, men spredning ±%.0f"
      % (proteintal.mean(), proteintal.std()))
print("Laveste celle: %d proteiner. Højeste celle: %d proteiner."
      % (proteintal.min(), proteintal.max()))
""")],
  """
1. Differentialligningen ramte gennemsnittet ret godt. Men den sagde, at *alle* celler har
   det samme. **Hvor forkert er det?** Kig på den laveste og den højeste celle i udskriften.
2. **Gæt først:** Cellen vil have de samme 100 proteiner, men med *mindre* støj. Skal den
   lave **mange mRNA, der hver giver få proteiner**, eller **få mRNA, der hver giver
   mange**? Test dine to muligheder (husk at køre **begge** celler igen):
   * `k_m = 10.0, k_p = 1.0` (mange mRNA, få proteiner hver)
   * `k_m = 0.4, k_p = 25.0` (få mRNA, mange proteiner hver)
3. Det, du fandt, hedder **burst-støj**: laver cellen sine proteiner i store portioner fra
   få mRNA, bliver den meget mere uforudsigelig. Forklar med dine egne ord hvorfor.
4. ⭐ Nogle celler i din krop skal *ikke* være ens — fx immunceller, der skal dække mange
   forskellige trusler. Kan støj i generne være en **fordel**? Diskutér.
""")

# ======================================================================
# DEL B — Gitre, trafik og faseovergange
# ======================================================================
_(9, "Trafikpropper opstår af sig selv (TASEP)", "kompleks fysik",
  "tasep_regel", "TASEP: en bil hopper ét felt frem, hvis feltet foran er tomt",
  """
Nu det sjove: **trafik**. Helt simple regler — biler, der ikke kan overhale — giver
overraskende kompleks opførsel, fx trafikpropper der opstår *af sig selv*. Det kaldes
**emergens**.

**Reglerne (TASEP):**

* Vejen er en række felter. Hvert felt er enten tomt eller har én bil.
* En bil rykker ét felt frem — men **kun hvis feltet forude er tomt**.
* Nye biler kommer ind i venstre ende med rate $\\alpha$ (hvis der er plads).
* Biler forlader i højre ende med rate $\\beta$.

`plot_rumtid` tegner et **rum-tid-diagram**: hver vandret linje er vejen på ét tidspunkt,
og tiden løber **nedad**. **Sort = en bil.** Skrå sorte striber, der hælder ned-mod-venstre,
er trafikpropper, der breder sig *baglæns* — præcis som i virkelig kø-trafik.
""",
  "`simuler_tasep(L, alpha, beta, t_slut, dt)` + `plot_rumtid`",
  ["""
# ===== Værdier du kan ændre =====
L      = 100    # vejens længde (antal felter)
alpha  = 0.6    # rate for nye biler ind i venstre ende
beta   = 0.6    # rate for biler ud i højre ende
t_slut = 300    # hvor længe vi simulerer
dt     = 0.1    # tidsskridt
seed   = 0      # skift tal (eller None) for en ny kørsel
# ================================

res = simuler_tasep(L=L, alpha=alpha, beta=beta, t_slut=t_slut, dt=dt, seed=seed)
plot_rumtid(res, titel=f"Trafik (TASEP):  α = {alpha},  β = {beta}")
print("Gennemsnitlig biltæthed:", round(res.middel_taethed, 3),
      "   Bilstrøm:", round(res.stroem, 3))
"""],
  """
1. Find trafikpropperne i diagrammet. Hvilken vej bevæger de sig — **med** eller **mod**
   trafikken?
2. Diskutér, hvad det betyder, at en trafikprop kan opstå, uden at **nogen** enkelt bilist
   gør noget forkert. Det er et eksempel på **emergent** adfærd.
3. ⭐ I Opgave 16 møder du præcis den samme model igen — men så er bilerne **ribosomer**, og
   vejen er et mRNA.
""")

_(10, "De tre trafikfaser", "kompleks fysik",
  "tasep_faser", "Lav tæthed, høj tæthed og maksimal strøm — tre forskellige tilstande for vejen",
  """
Afhængigt af indkørsels-raten $\\alpha$ og udkørsels-raten $\\beta$ havner vejen i tre
forskellige tilstande:

* **Lav tæthed** ($\\alpha$ lille): få biler, fri trafik — motorvej søndag morgen.
* **Høj tæthed** ($\\beta$ lille): biler hober sig op ved udgangen — trafikprop.
* **Maksimal strøm**: vejen kører med flest mulige biler pr. tid.
""",
  "`simuler_tasep` med tre forskellige $(\\alpha, \\beta)$.",
  ["""
# ===== Værdier du kan ændre =====
L      = 100    # vejens længde
t_slut = 300    # hvor længe vi simulerer
dt     = 0.1    # tidsskridt
seed   = 1      # skift tal (eller None) for en ny kørsel
faser = [       # (navn, alpha, beta) for hver fase
    ("Lav tæthed",     0.2, 0.9),
    ("Høj tæthed",     0.9, 0.2),
    ("Maksimal strøm", 0.9, 0.9),
]
# ================================

for navn, a, b in faser:
    r = simuler_tasep(L=L, alpha=a, beta=b, t_slut=t_slut, dt=dt, seed=seed)
    plot_rumtid(r, titel=f"{navn}: α={a}, β={b}   (tæthed={r.middel_taethed:.2f}, strøm={r.stroem:.2f})")
"""],
  """
1. **Gæt først:** Hvilken kombination af $\\alpha$ og $\\beta$ giver en trafikprop?
2. Kør de tre faser og find trafikpropperne. Havde du ret?
3. Mål bilstrømmen, mens du langsomt øger $\\alpha$ (med fast $\\beta$). Hvorfor stiger den
   først og flader så ud?
""")

_(11, "Gitterstørrelsen betyder noget", "metode",
  "tasep_faser", "Tæthedsprofilen langs vejen for forskellige vejlængder",
  """
Hvad sker der, hvis vejen kun er ti felter lang? Kan man overhovedet stole på et resultat
fra så lille et system? Det er et helt centralt spørgsmål i al simulering.

Mange resultater i fysik afhænger af systemets **størrelse**, når det er lille. Det kaldes
*endelig-størrelse-effekter*, og det er en af de vigtigste faldgruber i al simulering.

Kør TASEP med forskellige vejlængder $L$ og se på tætheds-profilen langs vejen.
""",
  "`simuler_tasep` med $L = 10, 30, 100, 300$.",
  ["""
# ===== Værdier du kan ændre =====
L_vaerdier = [10, 30, 100, 300]  # vejlængder vi sammenligner
alpha      = 0.5                 # rate for biler ind
beta       = 0.5                 # rate for biler ud
t_slut     = 300                 # hvor længe vi simulerer
dt         = 0.1                 # tidsskridt
seed       = 4                   # skift tal (eller None) for en ny kørsel
# ================================

for L in L_vaerdier:
    r = simuler_tasep(L, alpha=alpha, beta=beta, t_slut=t_slut, dt=dt, seed=seed)
    plt.plot(np.linspace(0, 1, L), r.taethedsprofil, label=f"L = {L}")
plt.xlabel("position langs vejen (0 = start, 1 = slut)"); plt.ylabel("biltæthed")
plt.title("Tætheds-profil for forskellige vejlængder L")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Sammenlign tætheds-profilerne. Bliver de glattere eller skarpere for store $L$?
2. **Tænk:** Hvorfor er det vigtigt at tjekke, om ens resultat ændrer sig med
   systemstørrelsen, **før** man konkluderer noget om "den rigtige" fysik?
3. Du møder det samme igen i Opgave 14 (Ising) — dér bliver faseovergangen skarpere for et
   større gitter.
""")

_(12, "✏️ Skriv din egen hastighedsmodel", "kompleks fysik",
  "hastighedsmodel", "Bilen ser afstanden til bilen foran og vælger selv sin nye fart",
  """
I TASEP hopper bilerne bare ét felt ad gangen. I virkeligheden har biler en **fart**: de
accelererer, holder afstand og bremser. Nu bestemmer **du** reglen.

Vi bruger en **ringvej** (vejen bider sig selv i halen). Du skriver funktionen

```python
def hastighedsmodel(fart, afstand):
    ...
    return ny_fart
```

* `fart` er bilens nuværende fart (hvor mange felter den rykkede sidst).
* `afstand` er antal **tomme felter frem til bilen foran**.

Du behøver ikke tænke på sammenstød: farten begrænses automatisk til `afstand`, så ingen
biler kører ind i hinanden. **Du kan frit lege.**
""",
  "`simuler_trafik(hastighedsmodel, L, antal_biler, antal_skridt)`",
  [("""**Model A — uendelig acceleration.** "Kør altid så hurtigt, som afstanden tillader."
Som om bilen kan accelerere uendeligt hurtigt.""", """
# ===== Værdier du kan ændre =====
L            = 120   # vejens længde (en ringvej)
antal_biler  = 30    # hvor mange biler på vejen
antal_skridt = 200   # hvor mange tidsskridt vi simulerer
seed         = 1     # skift tal (eller None) for en ny kørsel
# ================================

def uendelig_acceleration(fart, afstand):
    return afstand          # kør så langt frem der er plads

res = simuler_trafik(uendelig_acceleration, L=L, antal_biler=antal_biler,
                     antal_skridt=antal_skridt, seed=seed)
plot_rumtid(res, titel="Model A: uendelig acceleration (fart = afstand)")
print("middel-fart:", round(res.middel_fart, 2), "  strøm:", round(res.stroem, 2))
"""),
   ("""**Model B — langsom acceleration.** Mere realistisk: bilen kan kun sætte farten **ét
trin op** ad gangen.""", """
# ===== Værdier du kan ændre =====
L            = 120   # vejens længde (en ringvej)
antal_biler  = 30    # hvor mange biler på vejen
antal_skridt = 200   # hvor mange tidsskridt vi simulerer
seed         = 1     # skift tal (eller None) for en ny kørsel
# ================================

def langsom_acceleration(fart, afstand):
    return fart + 1         # sæt farten ét op (begrænses automatisk af afstanden)

res = simuler_trafik(langsom_acceleration, L=L, antal_biler=antal_biler,
                     antal_skridt=antal_skridt, seed=seed)
plot_rumtid(res, titel="Model B: langsom acceleration (fart = fart + 1)")
print("middel-fart:", round(res.middel_fart, 2), "  strøm:", round(res.stroem, 2))
"""),
   ("""**Og nu det fede.** Tilføj en **fartgrænse** og en lille smule **tilfældig bremsning**
(en chauffør, der lige tager foden af speederen). Det er den berømte
*Nagel-Schreckenberg-model*. Med den opstår der **trafikbølger**: en prop, der driver
baglæns gennem trafikken — helt uden ulykke og uden vejarbejde.""", """
# ===== Værdier du kan ændre =====
fartgraense   = 5     # højeste fart en bil kan køre
bremse_chance = 0.25  # chance for at en chauffør pludselig letter på speederen
L             = 140   # vejens længde
antal_biler   = 42    # hvor mange biler
antal_skridt  = 260   # hvor mange tidsskridt
seed          = 1     # skift tal (eller None) for en ny kørsel
# ================================

np.random.seed(0)            # så vi alle ser den samme flotte prop

def trafikboelger(fart, afstand):
    ny = min(fart + 1, fartgraense)        # accelerér mod fartgrænsen
    if np.random.random() < bremse_chance: # tag tilfældigt foden af speederen
        ny = ny - 1
    return ny

res = simuler_trafik(trafikboelger, L=L, antal_biler=antal_biler, antal_skridt=antal_skridt, seed=seed)
plot_rumtid(res, titel="Din model: trafikbølger opstår af sig selv")
print("middel-fart:", round(res.middel_fart, 2), "  strøm:", round(res.stroem, 2))
""")],
  """
1. Beskriv forskellen mellem model **A** og **B** i rum-tid-diagrammerne.
2. Find proppen i den sidste celle — den brede sorte stribe, der driver **baglæns**. Den
   opstod af sig selv.
3. **Eksperimentér:** Hvad gør propperne værre — flere biler (tæthed), mere tilfældig
   bremsning, eller en lavere fartgrænse? Find ud af det ved at ændre på tallene.
4. ⭐ **Find selv på en model.** Hvad nu, hvis bilerne overreagerer og bremser ekstra hårdt?
   Eller holder ekstra stor afstand? Skriv din egen `hastighedsmodel` og se, hvad der sker.
""")

_(13, "Det fundamentale diagram", "kompleks fysik",
  "fundamentalt_diagram", "Strømmen mod tætheden: for få biler er vejen tom, for mange giver myldretid",
  """
Mål nu **strømmen** (biler pr. tid) som funktion af, hvor mange biler der er på vejen.

* For **få** biler: alle kører frit, men der er ikke ret mange af dem.
* For **mange** biler: prop, lav fart.
* Et sted midt imellem er strømmen størst — det er **den ideelle tæthed**.
""",
  "`simuler_trafik` kørt for mange forskellige antal biler.",
  ["""
# ===== Værdier du kan ændre =====
fartgraense       = 5                 # højeste fart
bremse_chance     = 0.25              # chance for tilfældig bremsning
L                 = 140               # vejens længde
antal_biler_liste = range(5, 130, 8)  # de antal biler vi tester
antal_skridt      = 300               # hvor mange tidsskridt pr. kørsel
seed              = 2                 # skift tal (eller None) for en ny kørsel
# ================================

def trafikboelger(fart, afstand):
    ny = min(fart + 1, fartgraense)
    if np.random.random() < bremse_chance:
        ny = ny - 1
    return ny

stroemme = []
for n in antal_biler_liste:
    np.random.seed(0)
    r = simuler_trafik(trafikboelger, L=L, antal_biler=n, antal_skridt=antal_skridt, seed=seed)
    stroemme.append(r.stroem)

taetheder = [n/L for n in antal_biler_liste]
plt.plot(taetheder, stroemme, "o-")
plt.xlabel("tæthed (biler pr. felt)"); plt.ylabel("strøm (biler pr. tid)")
plt.title("Fundamentalt diagram: strømmen er størst ved en mellem-tæthed")
plt.grid(alpha=0.3);
"""],
  """
1. Ved hvilken tæthed er strømmen størst? Det er "den ideelle trafikmængde".
2. Hvad sker der med strømmen, hvis vejen bliver **for** fyldt med biler? Hænger det sammen
   med din egen erfaring med myldretid?
3. ⭐ Prøv at skrive **din helt egen** hastighedsmodel (en idé, du selv finder på), og se,
   hvordan kurven ændrer sig.
""")

_(14, "Magnetisme og en faseovergang (Ising)", "fysik",
  "ising_flip", "Ved lav temperatur ensretter spinnene sig; ved høj temperatur bliver det rod",
  """
Et gitter af bittesmå magneter ("spins"), der hver peger **op** (+1) eller **ned** (−1).
Hver magnet vil helst pege samme vej som sine naboer, men varmen (temperaturen $T$) roder
rundt i det:

* **Lav temperatur:** magneterne ensretter sig → materialet er magnetisk.
* **Høj temperatur:** varmen vinder, det hele bliver til rod → ingen magnetisme.

Måler man magnetiseringen $|M|$ for mange temperaturer, falder den **brat** omkring den
kritiske temperatur $T_c \\approx 2{,}27$. Det er en **faseovergang** — ligesom is, der
smelter til vand ved 0 °C.
""",
  "`simuler_ising(L, T, antal_fejecyklusser)` + `vis_gitter`",
  ["""
# ===== Værdier du kan ændre =====
L                   = 80    # gitterets sidelængde (L x L spins)
T_lav               = 1.5   # lav temperatur (materialet er magnetisk)
T_hoej              = 4.0   # høj temperatur (magnetismen forsvinder)
antal_fejecyklusser = 200   # hvor længe systemet får lov at falde til ro
seed                = 5     # skift tal (eller None) for en ny kørsel
# ================================

lav  = simuler_ising(L=L, T=T_lav,  antal_fejecyklusser=antal_fejecyklusser, seed=seed)
hoej = simuler_ising(L=L, T=T_hoej, antal_fejecyklusser=antal_fejecyklusser, seed=seed+1)
vis_gitter(lav,  titel=f"Lav temperatur (T={T_lav}): ensrettet")
vis_gitter(hoej, titel=f"Høj temperatur (T={T_hoej}): rod");
""", """
# ===== Værdier du kan ændre =====
L                   = 24    # gitterets sidelængde (prøv 8 og 48)
temperaturer        = np.linspace(1.0, 4.0, 16)  # de temperaturer, vi måler ved
antal_fejecyklusser = 300   # hvor længe hvert punkt får at falde til ro
seed                = 7     # skift tal (eller None) for en ny kørsel
# ================================

magnet = [simuler_ising(L=L, T=T, antal_fejecyklusser=antal_fejecyklusser, seed=seed).middel_magnetisering
          for T in temperaturer]

plt.plot(temperaturer, magnet, "o-")
plt.axvline(2.27, color="k", linestyle="--", label="$T_c ≈ 2.27$")
plt.xlabel("temperatur T"); plt.ylabel("magnetisering |M|")
plt.title("Magnetismen forsvinder brat ved den kritiske temperatur")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Vis et øjebliksbillede ved lav og ved høj temperatur. Hvornår er magneterne ensrettede?
2. Tegn magnetiseringen $|M|$ mod temperaturen. Hvor ligger den kritiske temperatur $T_c$,
   hvor magnetismen brat forsvinder?
3. ⭐ Gentag kurven for `L=8` og `L=48`. Bliver "knækket" ved $T_c$ **skarpere** for det
   større gitter? (Endnu et eksempel på, at størrelsen betyder noget — se Opgave 11.)
4. ⭐ Du møder præcis den samme figur igen i Opgave 20 — men der er magneterne **fugle**.
""")

_(15, "Skovbrand (bonus)", "økologi",
  "skovbrand_regel", "Træer vokser, lyn antænder, og ild springer kun til naboer",
  """
En skov, hvor der nu og da slår et lyn ned. Nogle gange brænder kun ét træ; andre gange
fejer en flammefront hen over hele skoven. Hvad afgør forskellen?

Træer vokser tilfældigt, lyn antænder, og ild spreder sig **kun til nabotræer**. Det giver
bølger af brand, der fejer hen over skoven.

Læg mærke til reglen: ilden kan kun springe til en **nabo**. Derfor breder den sig som en
bølge — den kan ikke eksplodere. Det er **præcis den samme model som en epidemi på et
gitter** (Opgave 17).

0 = tom (brun), 1 = træ (grøn), 2 = ild (rød).
""",
  "`simuler_skovbrand(L, p_vaekst, p_lyn, antal_skridt)` + `animer_gitter`",
  ["""
# ===== Værdier du kan ændre =====
L            = 80      # skovens sidelængde (L x L felter)
p_vaekst     = 0.02    # chance for at et nyt træ vokser frem pr. felt pr. skridt
p_lyn        = 0.0006  # chance for at lynet antænder et træ
antal_skridt = 150     # hvor mange tidsskridt animationen viser
seed         = 8       # skift tal (eller None) for en ny kørsel
# ================================

from matplotlib.colors import ListedColormap
skovfarver = ListedColormap(["#5b3a1a", "#2e8b2e", "#e23b1e"])   # jord, træ, ild

historik = simuler_skovbrand(L=L, p_vaekst=p_vaekst, p_lyn=p_lyn, antal_skridt=antal_skridt, seed=seed)
animer_gitter(historik, cmap=skovfarver, titel="Skovbrand", interval=120)
"""],
  """
1. Eksperimentér med vækstraten og lynraten. Kan du finde værdier, hvor skoven brænder i
   store, sammenhængende bølger frem for små pletter?
2. ⭐ Diskutér, hvordan den samme slags model kunne bruges til at forstå spredning af en
   skovbrand i virkeligheden — eller af et rygte på et socialt medie.
""")

_(16, "Ribosomer på mRNA — TASEP inde i cellen", "molekylærbiologi",
  "ribosom_paa_mrna", "Ribosomer på en mRNA-streng: samme billede som TASEP, bare med nye etiketter",
  """
Husker du TASEP fra Opgave 9 — bilerne på den ensrettede vej?

Her kommer en overraskelse: **TASEP blev ikke opfundet til trafik.** Den blev opfundet i
1968 til at beskrive **ribosomer, der læser mRNA**.

| Trafik | Cellen |
|---|---|
| vejen | mRNA-strengen |
| en bil | et ribosom |
| et felt på vejen | en kodon (tre DNA-bogstaver) |
| bilen kører ind på vejen (rate $\\alpha$) | ribosomet sætter sig på mRNA'et |
| bilen kører af (rate $\\beta$) | ribosomet slipper — **et protein er færdigt** |
| biler kan ikke køre igennem hinanden | ribosomer kan ikke overhale |
| **trafikprop** | **ribosom-prop** |

Og det bedste: **trafikstrømmen er cellens proteinproduktion.** Hver gang et ribosom når
enden, er der lavet ét protein.

Vi bruger `simuler_tasep` **helt uændret** — bare med nye ord på.
""",
  "`simuler_tasep` — nøjagtig den samme funktion som i Opgave 9.",
  ["""
# ===== Værdier du kan ændre =====
alfa   = 0.6    # hvor tit et nyt ribosom sætter sig på mRNA'et (initiering)
beta   = 0.2    # hvor tit et færdigt ribosom slipper igen (terminering)
L      = 100    # mRNA'ets længde (antal kodoner)
t_slut = 400.0  # hvor længe vi simulerer
dt     = 0.1    # tidsskridt
seed   = 1      # skift tal (eller None) for en ny kørsel
# ================================

res = simuler_tasep(L=L, alpha=alfa, beta=beta, t_slut=t_slut, dt=dt, seed=seed)

plot_rumtid(res, titel="Ribosomer på et mRNA (sort = et ribosom)",
            xlabel="kodon nr. (position på mRNA'et)", ylabel="tid  →")

print("Proteinproduktion (strømmen): %.3f proteiner pr. tidsenhed" % res.stroem)
print("Hvor tætpakket er mRNA'et:    %.2f" % res.middel_taethed)
""", """
# ===== Værdier du kan ændre =====
alfaer = np.linspace(0.05, 0.95, 19)  # initierings-rater vi tester
L      = 100    # mRNA'ets længde
beta   = 0.5    # termineringsrate (fast her)
t_slut = 400.0  # hvor længe hver kørsel varer
dt     = 0.1    # tidsskridt
seed   = 2      # skift tal (eller None) for en ny kørsel
# ================================

# Hvor meget protein får cellen ud af det, hvis den skruer op for initieringen?
produktion = [simuler_tasep(L=L, alpha=a, beta=beta, t_slut=t_slut, dt=dt, seed=seed).stroem
              for a in alfaer]

plt.plot(alfaer, produktion, "o-")
plt.xlabel("initiering α (hvor tit et ribosom sætter sig på)")
plt.ylabel("proteinproduktion (strøm)")
plt.title("Mere initiering hjælper — indtil mRNA'et er proppet")
plt.grid(alpha=0.3);
"""],
  """
1. Find ribosom-propperne i rum-tid-diagrammet. Hvilken vej bevæger de sig?
2. **Gæt først:** cellen vil have dobbelt så meget protein og skruer derfor op for
   initieringen `alfa`. Virker det? Kig på den anden graf: hvor stopper gevinsten, og hvorfor?
3. Sæt `beta = 0.1` (ribosomerne har svært ved at slippe til sidst). Hvordan ser et proppet
   mRNA ud?
4. **Skriv ned:** En genetisk sygdom kan skyldes en mutation, der gør termineringen `beta`
   langsom. Forklar ud fra din simulering, hvorfor cellen så får **mindre** protein — selvom
   genet er helt intakt, og der er masser af ribosomer.
5. ⭐ Nogle mRNA'er har en "langsom kodon" på midten, hvor ribosomet tøver. Det svarer til
   vejarbejde midt på vejen. Hvad ville det gøre ved produktionen?
""")

# ======================================================================
# DEL C — Rumlige og komplekse systemer
# ======================================================================
_(17, "Epidemi i rummet: flokimmunitet", "epidemiologi",
  "velblandet_vs_gitter", "Velblandet model hvor alle smitter alle, mod et gitter hvor man kun smitter sine naboer",
  """
SIR-modellen i notebook 1, Opgave 5 bygger på en meget kraftig antagelse: at befolkningen
er **velblandet** — at enhver kan smitte enhver. Som om hele Danmark stod i den samme kø.

Sådan er verden ikke. Du smitter dem, du **er i nærheden af**.

Her lægger vi derfor hver person i sit eget felt på et gitter — præcis som skovbranden i
Opgave 15 (og det er ikke tilfældigt: en skovbrand og en epidemi er den samme model!).

* **Modtagelig** (blå): kan blive smittet af sine naboer.
* **Smittet** (rød): smitter sine naboer med sandsynligheden `p_smitte` hvert skridt.
* **Immun** (grå): har haft den og kan ikke få den igen.

Én smittet kan kun nå sine 4 naboer. Så epidemien **kan ikke eksplodere** — den må brede
sig som en bølge.
""",
  "`simuler_epidemi_gitter(L, p_smitte, p_rask, p_vaccineret, ...)` + `animer_gitter`",
  ["""
""" + FARVER_SIR + """

# ===== Værdier du kan ændre =====
L                    = 100   # gitterets sidelængde (L x L personer)
p_smitte             = 0.3   # chance for at smitte en bestemt nabo pr. skridt
p_rask               = 0.1   # chance for selv at blive rask pr. skridt
p_vaccineret         = 0.0   # andel der er immune fra start
antal_smittede_start = 3     # hvor mange der er syge ved start
antal_skridt         = 200   # hvor mange tidsskridt
seed                 = 1     # skift tal (eller None) for en ny kørsel
# ================================

epidemi = simuler_epidemi_gitter(L=L, p_smitte=p_smitte, p_rask=p_rask,
                                 p_vaccineret=p_vaccineret, antal_smittede_start=antal_smittede_start,
                                 antal_skridt=antal_skridt, seed=seed)

animer_gitter(epidemi, cmap=farver_sir, interval=60,
              titel="Epidemien breder sig som en bølge (blå=rask, rød=syg, grå=immun)")
""", """
# ===== Værdier du kan ændre =====
L                    = 100   # gitterets sidelængde
p_smitte             = 0.3   # smitte-chance pr. nabo pr. skridt
p_rask               = 0.1   # helbredelses-chance pr. skridt
p_vaccineret         = 0.0   # andel immune fra start
antal_smittede_start = 3     # antal syge ved start
antal_skridt         = 200   # hvor mange tidsskridt
seed                 = 1     # skift tal (eller None) for en ny kørsel
# ================================

epidemi = simuler_epidemi_gitter(L=L, p_smitte=p_smitte, p_rask=p_rask,
                                 p_vaccineret=p_vaccineret, antal_smittede_start=antal_smittede_start,
                                 antal_skridt=antal_skridt, seed=seed)
plot_baner(epidemi.tid, epidemi.antal, labels=["S (modtagelige)", "I (syge)", "R (immune)"],
           titel="Den samme epidemi som kurver", xlabel="tid (skridt)", ylabel="antal personer");
""",
   ("""**Flokimmunitet.** Hvad sker der, hvis en del af befolkningen er vaccineret?""", """
# ===== Værdier du kan ændre =====
andele               = np.linspace(0.0, 0.8, 17)  # vaccinations-andele vi tester
L                    = 100   # gitterets sidelængde
p_smitte             = 0.3   # smitte-chance pr. nabo pr. skridt
p_rask               = 0.1   # helbredelses-chance pr. skridt
antal_smittede_start = 3     # antal syge ved start
antal_skridt         = 300   # hvor mange tidsskridt pr. kørsel
seed                 = 2     # skift tal (eller None) for en ny kørsel
# ================================

ramt, top = [], []

for pv in andele:
    r = simuler_epidemi_gitter(L=L, p_smitte=p_smitte, p_rask=p_rask, p_vaccineret=pv,
                               antal_smittede_start=antal_smittede_start, antal_skridt=antal_skridt, seed=seed)
    ramt.append((r.R[-1] - r.R[0]) / max(r.S[0], 1))   # andel af de IKKE-vaccinerede
    top.append(r.I.max())

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(100*andele, 100*np.array(ramt), "o-")
ax1.set_xlabel("andel vaccineret (%)"); ax1.set_ylabel("af de ikke-vaccinerede blev smittet (%)")
ax1.set_title("Flokimmunitet"); ax1.grid(alpha=0.3)
ax2.plot(100*andele, top, "o-", color="#C44E52")
ax2.set_xlabel("andel vaccineret (%)"); ax2.set_ylabel("flest syge på én gang")
ax2.set_title("Hvor hårdt rammer toppen?"); ax2.grid(alpha=0.3);
""")],
  """
1. Kig på animationen. Sammenlign med SIR-kurverne fra notebook 1. **Hvad er den store
   forskel** på, hvordan smitten spreder sig? Hvorfor kan den ikke eksplodere her?
2. Kig på flokimmunitets-grafen. Den falder ikke jævnt — den **styrtdykker** et sted. Aflæs,
   hvor stor en del af befolkningen der skal vaccineres, før epidemien ikke længere kan komme
   igennem. **Bemærk: du behøver slet ikke vaccinere alle.**
3. **Skriv ned:** Forklar, hvorfor de *uvaccinerede* også bliver beskyttet, når nok andre er
   vaccineret. (Tip: hvad skal en smitte bruge for at nå fra den ene side af gitteret til den
   anden?)
4. Sæt `naboer=8` (man smitter også skråt). Flytter tærsklen sig? Gæt først.
5. ⭐ Prøv `p_smitte=0.6`. Skal der nu vaccineres flere eller færre? Hænger det sammen med, at
   en mere smitsom sygdom kræver højere vaccinationsdækning i virkeligheden?
""")

_(18, "Epidemi blandt folk, der bevæger sig", "epidemiologi",
  "epidemi_agenter", "Personer der går tilfældigt rundt i en kasse og smitter hinanden inden for en radius",
  """
På gitteret sad alle stille. Det gør mennesker ikke.

Nu er hver person en **prik, der går tilfældigt rundt** i en kasse — en tilfældig gang, som
i notebook 1, Opgave 14. Kommer en rask person tæt nok på en syg, kan hun blive smittet.

Nu har vi to helt forskellige håndtag at skrue på:

* **`fart`** — hvor langt folk bevæger sig. Sæt den ned = folk bliver mere hjemme.
* **`andel_vaccineret`** — hvor mange der er immune fra start.

Det er præcis de to redskaber, et samfund har under en epidemi.
""",
  "`simuler_epidemi_agenter(...)` + `animer_partikler`",
  ["""
# ===== Værdier du kan ændre =====
antal_personer       = 400   # hvor mange personer i kassen
L                    = 20.0  # kassens sidelængde
fart                 = 0.25  # hvor langt folk bevæger sig pr. skridt
radius               = 0.5   # hvor tæt man skal være for at kunne smitte
p_smitte             = 0.3   # smitte-chance ved kontakt pr. skridt
p_rask               = 0.02  # helbredelses-chance pr. skridt
antal_smittede_start = 5     # antal syge ved start
antal_skridt         = 600   # hvor mange tidsskridt
seed                 = 1     # skift tal (eller None) for en ny kørsel
# ================================

epi = simuler_epidemi_agenter(antal_personer=antal_personer, L=L, fart=fart, radius=radius,
                              p_smitte=p_smitte, p_rask=p_rask, antal_smittede_start=antal_smittede_start,
                              antal_skridt=antal_skridt, seed=seed)

animer_partikler(epi, titel="Blå = rask, rød = smittet, grøn = immun")
""",
   ("""**"Flatten the curve":** hvad sker der, hvis folk bevæger sig mindre?""", """
# ===== Værdier du kan ændre =====
farter         = [0.10, 0.25, 0.50, 1.00]  # de farter vi sammenligner
antal_personer = 400   # befolkningens størrelse
antal_skridt   = 600   # hvor mange tidsskridt pr. kørsel
seed           = 3     # skift tal (eller None) for en ny kørsel
# ================================

farver = ["#55A868", "#4C72B0", "#DD8452", "#C44E52"]
for fart, farve in zip(farter, farver):
    r = simuler_epidemi_agenter(antal_personer=antal_personer, fart=fart,
                                antal_skridt=antal_skridt, seed=seed)
    plt.plot(r.tid, r.I, color=farve,
             label="fart %.2f  (top: %d syge, %.0f %% ramt)"
                   % (fart, r.I.max(), 100*(r.R[-1]+r.I[-1])/antal_personer))

plt.xlabel("tid (skridt)"); plt.ylabel("antal syge PÅ ÉN GANG")
plt.title("Flatten the curve: bevæger folk sig mindre, bliver toppen lavere OG senere")
plt.legend(); plt.grid(alpha=0.3);
"""),
   ("""**Vaccination eller nedlukning** — hvad virker bedst?""", """
# ===== Værdier du kan ændre =====
vaccine_andele = [0.0, 0.2, 0.4, 0.6]  # andele vaccineret vi tester
hjemme_andele  = [0.0, 0.3, 0.6, 0.8]  # andele der bliver hjemme vi tester
antal_skridt   = 600   # hvor mange tidsskridt pr. kørsel
seed           = 4     # skift tal (eller None) for en ny kørsel
# ================================

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4), sharey=True)

for pv in vaccine_andele:
    r = simuler_epidemi_agenter(andel_vaccineret=pv, antal_skridt=antal_skridt, seed=seed)
    ax1.plot(r.tid, r.I, label="%.0f %% vaccineret (top %d)" % (100*pv, r.I.max()))
ax1.set_title("Vaccination"); ax1.set_xlabel("tid (skridt)"); ax1.set_ylabel("antal syge")
ax1.legend(); ax1.grid(alpha=0.3)

for ah in hjemme_andele:
    r = simuler_epidemi_agenter(andel_hjemme=ah, antal_skridt=antal_skridt, seed=seed)
    ax2.plot(r.tid, r.I, label="%.0f %% bliver hjemme (top %d)" % (100*ah, r.I.max()))
ax2.set_title("Nedlukning"); ax2.set_xlabel("tid (skridt)")
ax2.legend(); ax2.grid(alpha=0.3);
""")],
  """
1. **Gæt først:** halverer du farten, bliver toppen så halvt så høj? Kig på grafen. Hvad sker
   der *også* med **hvornår** toppen kommer — og hvorfor er netop dét så vigtigt for et
   sygehus?
2. Find ved at prøve dig frem den `fart`, hvor epidemien lige akkurat **ikke** går i gang.
   (Prøv fx 0.10, 0.15, 0.20.)
3. Er 40 % vaccineret bedre eller dårligere end 40 %, der bliver hjemme? **Skriv dit svar
   ned**, og forklar, hvorfor de to ting ikke er lige gode.
4. Skru på `radius` (hvor tæt man skal være for at smitte). Sæt den til 0.25 ("afstand og
   mundbind"). Hvor meget hjælper det sammenlignet med at halvere farten?
5. ⭐ **Vigtig forskel fra gitteret:** her kan du ikke selv *bestemme* $R_0$ — den **kommer
   ud** af, hvor tæt folk går, hvor hurtigt de bevæger sig, og hvor stor smitteradius er.
   Diskutér, hvad det betyder for, hvor meget man kan stole på et $R_0$, man læser i avisen.
""")

_(19, "Hvorfor har geparden pletter og zebraen striber? (bonus)", "udviklingsbiologi",
  "turing_aktivator", "En smal aktivator og en bred, hurtig hæmmer laver et mønster af sig selv",
  """
I 1952 stillede Alan Turing — ham med computeren og Enigma — et spørgsmål, ingen kunne
svare på: hvordan ved cellerne i et dyrefoster, hvor pletterne skal være? Der er ingen
tegning og ingen arkitekt.

Turings svar var forbløffende: **det behøver de ikke.** Mønstret laver sig selv.

Man skal bare bruge to stoffer:

* Et **aktiverende** stof ($V$), der laver mere af sig selv, hvor der allerede er noget af
  det. Det er "farven".
* Et **hæmmende** stof ($U$), som $V$ bruger op. Det er "føden".

…og så det helt afgørende: **de to stoffer diffunderer ikke lige hurtigt.** Føden $U$
spreder sig hurtigt, farven $V$ langsomt. Så en plet farve laver mere farve lokalt, men
støvsuger samtidig føden væk fra området *omkring* sig — så der kan ikke komme en plet lige
ved siden af. Der skal være lidt afstand.

**Det er en plet.** Og gør man det overalt på én gang, får man et helt mønster.

Metoden er **Eulers metode** fra notebook 1 — bare brugt i **hvert eneste punkt på et
gitter** i stedet for i én variabel.
""",
  "`simuler_reaktion_diffusion(L, F, k, ...)` + `animer_gitter`. (Cellerne tager en snes sekunder.)",
  ["""
# ===== Værdier du kan ændre =====
L            = 128    # gitterets sidelængde
F            = 0.035  # hvor hurtigt føden fyldes op
k            = 0.065  # hvor hurtigt farven forsvinder
antal_skridt = 8000   # hvor mange tidsskridt (mønstret skal nå at danne sig)
gem_hvert    = 80     # gem et billede hvert N. skridt (til animationen)
seed         = 1      # skift tal (eller None) for en ny kørsel
# ================================

res = simuler_reaktion_diffusion(L=L, F=F, k=k, antal_skridt=antal_skridt,
                                 gem_hvert=gem_hvert, seed=seed)

vis_gitter(res, cmap="inferno", titel=f"F = {F},  k = {k}  →  PLETTER (gepard)")
""", """
# ===== Værdier du kan ændre =====
L            = 128    # gitterets sidelængde
F            = 0.035  # hvor hurtigt føden fyldes op
k            = 0.065  # hvor hurtigt farven forsvinder
antal_skridt = 8000   # hvor mange tidsskridt
gem_hvert    = 80     # gem et billede hvert N. skridt (til animationen)
seed         = 1      # skift tal (eller None) for en ny kørsel
# ================================

res = simuler_reaktion_diffusion(L=L, F=F, k=k, antal_skridt=antal_skridt,
                                 gem_hvert=gem_hvert, seed=seed)
animer_gitter(res, cmap="inferno", interval=60, titel="Mønstret laver sig selv")
""",
   ("""Der er kun **to tal** at skrue på: `F` (hvor hurtigt føden fyldes op) og `k` (hvor
hurtigt farven forsvinder). Og de to tal alene afgør mønstret:

| Mønster | F | k |
|---|---|---|
| **pletter** (gepard) | 0.035 | 0.065 |
| **striber** (zebra) | 0.035 | 0.060 |
| **labyrint** (kuglefisk) | 0.029 | 0.057 |
| delende pletter ("mitose") | 0.0367 | 0.0649 |
| koraller | 0.055 | 0.062 |
| bobler | 0.014 | 0.054 |
""", """
# ===== Værdier du kan ændre =====
L            = 128    # gitterets sidelængde
antal_skridt = 8000   # hvor mange tidsskridt
seed         = 1      # skift tal (eller None) for en ny kørsel
moenstre = [          # (navn, F, k) for hvert mønster
    ("PLETTER (gepard)",     0.035, 0.065),
    ("STRIBER (zebra)",      0.035, 0.060),
    ("LABYRINT (kuglefisk)", 0.029, 0.057),
]
# ================================

fig, akser = plt.subplots(1, 3, figsize=(14, 4.6))

for ax, (navn, F, k) in zip(akser, moenstre):
    r = simuler_reaktion_diffusion(L=L, F=F, k=k, antal_skridt=antal_skridt,
                                   gem_hvert=antal_skridt, seed=seed)
    ax.imshow(r.gitter, cmap="inferno")
    ax.set_title("%s\\nF=%.3f,  k=%.3f" % (navn, F, k))
    ax.set_xticks([]); ax.set_yticks([])

plt.suptitle("Samme model. Samme kode. To tal ændret.");
""")],
  """
**Ærlig snak om striberne.** Kig godt på den midterste. Striberne *bugter* sig — de er ikke
pæne, parallelle bånd som på en rigtig zebra. Og det er faktisk **rigtigt** af modellen:
Gray-Scott ved ikke, hvilken vej der er op. Den laver stribe-*motivet*, men har ingen grund
til at vælge én retning. På en rigtig zebra får striberne deres retning fra fostrets **form**.
Mønstret kommer fra kemien — retningen kommer fra geometrien.

1. Kør de tre mønstre. **Kun to tal er forskellige** mellem en gepard og en zebra i denne
   model. Lad det synke ind.
2. Prøv dig frem med dine egne `F` og `k` (hold dig tæt på tabellen — udenfor et ret smalt
   område dør alt ud). Kan du finde et mønster, der ikke står i tabellen?
3. **Skru på diffusionen.** Sæt `Dv = 0.16`, så de to stoffer diffunderer **lige hurtigt**.
   Hvad sker der med mønstret? Det er hele Turings pointe — skriv ned, hvad du ser.
4. **Prøv at gå for hurtigt frem:** sæt `dt = 2.0`. Læs fejlmeddelelsen. Det er præcis den
   samme lektie som et for stort tidsskridt i Eulers metode — bare på et gitter.
5. ⭐ Prøv `start="plet"` (én klat i midten) og kør animationen. Nu kan du se mønstret **vokse
   udad som en front**. Sådan gror det faktisk i et foster.
6. ⭐ En gepard har pletter, men dens hale har **ringe**. Modellen forudsiger faktisk, at et
   smalt område giver striber/ringe, selv hvor kroppen giver pletter. Hvordan kunne du teste
   det? (Tip: hvad hvis gitteret var meget smallere?)
""")

_(20, "En fugleflok uden leder (bonus)", "kollektiv adfærd",
  "vicsek_regel", "Vicsek-reglen: flyv i naboernes gennemsnitlige retning, plus lidt støj",
  """
En stær-flok på tusind fugle svinger og drejer som ét væsen. Der er ingen leder. Ingen fugl
kan se hele flokken. Ingen har en plan.

I 1995 viste fysikeren Tamás Vicsek, at der kun skal **én regel** til:

> **Flyv i samme retning som de fugle, du kan se — men du ser ikke helt præcist.**

Det er alt. Hver fugl flyver med konstant fart, kigger på naboerne indenfor en radius,
drejer i deres gennemsnitlige retning, og lægger lidt tilfældig **støj** til.

Ud af den ene regel kommer en flok. Og der sker noget endnu mere interessant, når man skruer
på støjen: ved lav støj flyver alle samme vej (**orden**), ved høj støj flyver de i hver sin
retning (**kaos**) — og skiftet imellem sker **pludseligt**.

Det er en **faseovergang**. Præcis den samme figur som Ising-modellen i Opgave 14 — bare med
fugle i stedet for magneter.
""",
  "`simuler_flok(antal_fugle, stoej, ...)` + `animer_partikler`",
  ["""
# ===== Værdier du kan ændre =====
antal_fugle  = 300   # hvor mange fugle i flokken
L            = 10.0  # kassens sidelængde
fart         = 0.3   # hvor langt hver fugl flyver pr. skridt
radius       = 1.0   # hvor langt en fugl kan se sine naboer
stoej        = 0.4   # hvor upræcist fuglen drejer (lav = orden)
antal_skridt = 400   # hvor mange tidsskridt
seed         = 1     # skift tal (eller None) for en ny kørsel
# ================================

flok = simuler_flok(antal_fugle=antal_fugle, L=L, fart=fart, radius=radius,
                    stoej=stoej, antal_skridt=antal_skridt, seed=seed)

print("Orden (1 = alle flyver samme vej, 0 = kaos): %.2f" % flok.middel_orden)
animer_partikler(flok, titel=f"{antal_fugle} fugle, lav støj — de finder hinanden")
""", """
# ===== Værdier du kan ændre =====
antal_fugle  = 300   # hvor mange fugle
stoej        = 5.0   # HØJ støj — flokken kan ikke holde sammen
antal_skridt = 400   # hvor mange tidsskridt
seed         = 1     # skift tal (eller None) for en ny kørsel
# ================================

kaos = simuler_flok(antal_fugle=antal_fugle, stoej=stoej, antal_skridt=antal_skridt, seed=seed)

print("Orden: %.2f" % kaos.middel_orden)
animer_partikler(kaos, titel="Samme fugle, meget støj — ingen flok")
""",
   ("""**Faseovergangen:** hvor pludseligt går flokken i opløsning?""", """
# ===== Værdier du kan ændre =====
stoejvaerdier = np.linspace(0.2, 6.0, 15)  # de støjniveauer, vi tester
antal_fugle   = 200   # hvor mange fugle
antal_skridt  = 300   # hvor mange tidsskridt pr. kørsel
seed          = 2     # skift tal (eller None) for en ny kørsel
# ================================

ordener = [simuler_flok(antal_fugle=antal_fugle, stoej=st, antal_skridt=antal_skridt, seed=seed).middel_orden
           for st in stoejvaerdier]

plt.plot(stoejvaerdier, ordener, "o-")
plt.axhline(1/np.sqrt(antal_fugle), color="k", ls="--", label="$1/\\\\sqrt{N}$ = rent kaos")
plt.xlabel("støj (hvor upræcist fuglen drejer)"); plt.ylabel("orden")
plt.title("Faseovergang: flokken falder pludseligt fra hinanden")
plt.legend(); plt.grid(alpha=0.3);
""")],
  """
1. Kig på de to animationer. **Ingen af fuglene ved, hvad flokken laver** — de kigger kun på
   naboerne. Alligevel opstår flokken. Sammenlign med trafikpropperne i Opgave 9: hvad har de
   to ting til fælles?
2. Aflæs på faseovergangs-grafen, hvor flokken falder fra hinanden. Sammenlign figuren med
   magnetiseringen mod temperaturen i Ising-modellen (Opgave 14). **Hvad svarer støjen til? Og
   hvad svarer orden til?**
3. Ved meget høj støj lander orden ikke på 0, men på ca. $1/\\sqrt{N}$ (den stiplede linje).
   Det er **ikke** en fejl. Hvorfor er 200 tilfældige retninger ikke helt i balance? (Tip:
   tænk på den tilfældige gang — hvor langt kommer den efter $N$ skridt?)
4. **Gæt først, prøv så:** Gør fuglene mere nærsynede (`radius=0.5`). Bliver det nemmere eller
   sværere at danne en flok?
5. ⭐ De samme regler bruges i dag til at få **droner** til at flyve i formation. Diskutér:
   hvad er fordelen ved, at ingen enkelt drone behøver kende hele flokken?
""")

# ======================================================================
# DEL D — Samme system, flere metoder
# ======================================================================
_(21, "Fire motorer på ét molekyle", "metode",
  "fire_motorer", "Ét system omgivet af fire simuleringsmotorer, hver med sin antagelse",
  """
Nu vender vi det hele på hovedet. I stedet for at lære én metode ad gangen tager vi **ét
system** og kører det gennem **flere motorer på én gang**.

Vi har $N$ molekyler. Hvert af dem har en fast chance for at gå i stykker pr. sekund —
raten $\\lambda$. Vi kender endda **facit** i forvejen: $N(t) = N_0\\, e^{-\\lambda t}$.

| Motor | Idé | Hvad den antager |
|---|---|---|
| **Differentialligning** | $dN/dt = -\\lambda N$ | at $N$ er et *glat tal*, der kan være 7,3 |
| **Monte Carlo** | hvert molekyle slår plat og krone hvert lille tidsskridt | at $\\lambda \\Delta t$ er lille |
| **Gillespie** | spring direkte til næste henfald | intet — den er "eksakt" |
| **Analytisk** | $N_0 e^{-\\lambda t}$ | — (det er facit) |
""",
  "Alle fire motorer på samme parametre, plottet oven i hinanden.",
  ["""
# ===== Værdier du kan ændre =====
lam        = 0.5    # henfaldsrate
N0         = 10000  # antal molekyler
t_slut     = 10.0   # hvor længe vi simulerer (s)
dt         = 0.01   # tidsskridt for differentialligningen (MOTOR 1)
dt_mc      = 0.01   # tidsskridt for Monte Carlo (MOTOR 2)
oploesning = 200    # hvor mange punkter Monte Carlo-kurven tegnes med
# ================================

# ---- MOTOR 1: differentialligning (RK4) ----
t_ode, N_ode = simuler_differential(lambda t, N: -lam * N, start=float(N0),
                                    t_slut=t_slut, dt=dt, metode="rk4")

# ---- MOTOR 2: Monte Carlo -- hvert molekyle for sig, plat og krone ----
def et_molekyle():
    # Slå plat og krone for ÉT molekyle, indtil det henfalder. Returnér tidspunktet.
    t = 0.0
    while np.random.random() > lam * dt_mc:
        t += dt_mc
    return t

henfaldstider = simuler_monte_carlo(et_molekyle, N0, seed=1)
t_mc = np.linspace(0, t_slut, oploesning)
N_mc = np.array([(henfaldstider > tid).sum() for tid in t_mc])   # hvor mange er tilbage?

# ---- MOTOR 3: Gillespie -- spring til næste henfald ----
t_gil, tilstand = simuler_gillespie([float(N0)], [(lambda s: lam * s[0], np.array([-1.0]))],
                                    t_slut=t_slut, seed=2)

plt.plot(t_ode, N_ode, lw=3, alpha=0.6, label="differentialligning (RK4)")
plt.plot(t_mc, N_mc, "o", ms=4, label="Monte Carlo (plat og krone)")
plt.step(t_gil, tilstand[:, 0], where="post", lw=1, label="Gillespie")
plt.plot(t_ode, N0*np.exp(-lam*t_ode), "k--", label="sandt svar $N_0e^{-\\\\lambda t}$")
plt.xlabel("tid (s)"); plt.ylabel("antal molekyler tilbage")
plt.title("10 000 molekyler: alle fire motorer er enige")
plt.legend(); plt.grid(alpha=0.3);
""",
   ("""Fuldstændig enige. Fire vidt forskellige metoder, samme kurve. Man kunne blive fristet
til at sige, at det er lige meget, hvilken man vælger.

**Prøv nu med 10 molekyler.**""", """
# ===== Værdier du kan ændre =====
lam               = 0.5   # henfaldsrate
N0_lille          = 10    # nu KUN få molekyler
t_slut            = 10.0  # hvor længe kurverne vises (s)
dt                = 0.01  # tidsskridt for differentialligningen
antal_koersler    = 6     # hvor mange Gillespie-kurver vi tegner
maaletid          = 5.0   # tidspunkt vi laver statistik på (s)
antal_stikproever = 400   # hvor mange kørsler i statistikken
# ================================

t_ode, N_ode = simuler_differential(lambda t, N: -lam * N, start=float(N0_lille),
                                    t_slut=t_slut, dt=dt, metode="rk4")

plt.plot(t_ode, N_ode, "k-", lw=3, alpha=0.7, label="differentialligningen (ét glat svar)")

for koersel in range(antal_koersler):
    t_g, s_g = simuler_gillespie([float(N0_lille)],
                                 [(lambda s: lam * s[0], np.array([-1.0]))],
                                 t_slut=t_slut, seed=koersel)
    plt.step(t_g, s_g[:, 0], where="post", lw=1.3, alpha=0.85,
             label="Gillespie, kørsel %d" % (koersel+1) if koersel < 3 else None)

plt.xlabel("tid (s)"); plt.ylabel("antal molekyler tilbage")
plt.title(f"{N0_lille} molekyler: nu er de IKKE enige")
plt.legend(); plt.grid(alpha=0.3)

print("Til tiden t = %.0f s siger differentialligningen: %.2f molekyler tilbage."
      % (maaletid, N0_lille*np.exp(-lam*maaletid)))
print("Men et molekyle er et HELT tal. Hvad betyder 0,82 molekyler?")
print()
sidste = []
for k in range(antal_stikproever):
    t_g, s_g = simuler_gillespie([float(N0_lille)],
                                 [(lambda s: lam * s[0], np.array([-1.0]))],
                                 t_slut=maaletid, seed=1000+k)
    sidste.append(s_g[-1, 0])
sidste = np.array(sidste)
print("%d rigtige kørsler til t = %.0f s:" % (antal_stikproever, maaletid))
print("  gennemsnit: %.2f molekyler   (differentialligningen ramte gennemsnittet fint!)"
      % sidste.mean())
print("  men i %.0f %% af kørslerne var der allerede NUL molekyler tilbage."
      % (100*(sidste == 0).mean()))
print("  og i %.0f %% var der 3 eller flere." % (100*(sidste >= 3).mean()))
""")],
  """
1. **Differentialligningen ramte gennemsnittet perfekt.** Alligevel er den ubrugelig her.
   Forklar hvorfor. (Tip: hvis molekylet er den sidste kopi af et gen — er "0,82 molekyler
   tilbage" så et brugbart svar?)
2. Kør cellen med `N0_lille = 100` og `1000`. Ved hvilket antal holder differentialligningen
   op med at lyve? **Der findes ikke ét rigtigt svar — skriv ned, hvor *du* synes grænsen går,
   og hvorfor.**
3. **Overslag (i hovedet):** Monte-Carlo-motoren tager tidsskridt på 0,01 s. Hvor mange
   tidsskridt bruger den i alt for 10 000 molekyler over 10 sekunder? Hvor mange skridt bruger
   Gillespie? (Tip: præcis ét pr. henfald.) Hvorfor er forskellen så stor?
4. Sæt `dt_mc = 3.0`, så $\\lambda\\Delta t = 1{,}5$. Hvad går galt? Sammenlign med reglen
   $\\lambda \\Delta t < 1$ fra Opgave 3.
5. ⭐ Prøv `metode="euler"` med `dt=1.0`. Kan antallet af molekyler blive **negativt**? Er det
   fysisk muligt?
""")

_(22, "Bakterier, der uddør", "biologi",
  "glat_vs_uddoeen", "Den glatte kurve når altid bæreevnen; men en rigtig bestand kan uddø",
  """
En lille bakteriekultur vokser. Det er den logistiske vækst fra notebook 1, Opgave 3:

$$\\frac{dx}{dt} = r\\,x\\left(1 - \\frac{x}{K}\\right)$$

Differentialligningen siger noget meget beroligende: **uanset** hvor lille bestanden er,
vokser den op til $K$ og bliver der. Bestanden kan **aldrig** uddø.

Men bakterier er hele tal, og de formerer sig og dør på tilfældige tidspunkter. Med
Gillespie beskriver vi det samme system som **to hændelser**:

* en bakterie deler sig, rate $= r\\cdot x$
* en bakterie dør (af trængsel), rate $= r\\cdot x^2/K$

Læg dem sammen, og du får præcis den logistiske ligning tilbage. **Det er den samme model.**
Lad os se, om den giver det samme svar.
""",
  "`simuler_differential` mod `simuler_gillespie` — på nøjagtig samme model.",
  ["""
# ===== Værdier du kan ændre =====
r              = 1.0    # væksthastighed
K              = 6.0    # bæreevne -- en lille dråbe med plads til ganske få bakterier
x0             = 2.0    # vi starter med 2 bakterier
t_slut         = 30.0   # hvor længe vi simulerer
dt             = 0.01   # tidsskridt for differentialligningen
antal_koersler = 12     # hvor mange Gillespie-bestande vi kører
# ================================

# ---- MOTOR 1: differentialligningen (glat) ----
t_ode, x_ode = simuler_differential(lambda t, x: r*x*(1 - x/K), start=x0,
                                    t_slut=t_slut, dt=dt, metode="rk4")

# ---- MOTOR 2: Gillespie (hele bakterier, tilfældige hændelser) ----
reaktioner_bakterier = [
    (lambda s: r * s[0],              np.array([+1.0])),   # en bakterie deler sig
    (lambda s: r * s[0]**2 / K,       np.array([-1.0])),   # en bakterie dør af trængsel
]

plt.plot(t_ode, x_ode, "k-", lw=3, label="differentialligningen")
plt.axhline(K, color="gray", ls=":", label="bæreevne K")

uddoede = 0
for koersel in range(antal_koersler):
    t_g, s_g = simuler_gillespie([x0], reaktioner_bakterier, t_slut=t_slut, seed=koersel)
    plt.step(t_g, s_g[:, 0], where="post", lw=1, alpha=0.7)
    if s_g[-1, 0] == 0:
        uddoede += 1

plt.xlabel("tid"); plt.ylabel("antal bakterier")
plt.title("%d kørsler af det SAMME system (K = %.0f)" % (antal_koersler, K))
plt.legend(); plt.grid(alpha=0.3)
print("Differentialligningen ender pænt på K = %.0f og bliver der. Hver gang." % K)
print("%d ud af de %d rigtige bestande UDDØDE — noget den glatte kurve aldrig kan vise."
      % (uddoede, antal_koersler))
""",
   ("""Hvor tit uddør bestanden — og hvordan afhænger det af bæreevnen?""", """
# ===== Værdier du kan ændre =====
r                 = 1.0    # væksthastighed
x0                = 2.0    # startantal bakterier
baereevner        = [4, 6, 8, 10, 15, 20]  # de bæreevner K vi tester
t_slut            = 30.0   # hvor længe hver bestand kører
antal_stikproever = 120    # hvor mange bestande pr. bæreevne
# ================================

andele = []
for K_ in baereevner:
    reaktioner = [
        (lambda s, K_=K_: r * s[0],              np.array([+1.0])),
        (lambda s, K_=K_: r * s[0]**2 / K_,      np.array([-1.0])),
    ]
    doede = 0
    for k in range(antal_stikproever):
        t_g, s_g = simuler_gillespie([x0], reaktioner, t_slut=t_slut, seed=k)
        if s_g[-1, 0] == 0:
            doede += 1
    andele.append(doede / antal_stikproever)
    print("K = %2d  ->  %5.1f %% af bestandene uddøde" % (K_, 100*doede/antal_stikproever))

plt.plot(baereevner, 100*np.array(andele), "o-")
plt.xlabel("bæreevne K (hvor mange der er plads til)")
plt.ylabel("andel af bestande der uddøde (%)")
plt.title("Differentialligningen siger 0 % — for ENHVER værdi af K")
plt.grid(alpha=0.3);
""")],
  """
1. Kør de 12 bestande. Hvor mange uddør? Sammenlign med, hvad differentialligningen
   forudsiger.
2. **Gæt først:** Bliver bestanden mere eller mindre sikker på at overleve, når $K$ er stor?
   Kør så kurven og forklar.
3. **Skriv ned:** Hvor kommer differentialligningens fejl fra? Hvad sker der, når $x$ når ned
   på 0,4 bakterier i en differentialligning — og hvad sker der i virkeligheden?
4. Kør med `K = 100`. Ligner Gillespie-kurverne nu differentialligningen? Formulér selv en
   tommelfingerregel for, hvornår det er i orden at bruge den glatte kurve.
5. ⭐ **En tredje motor.** Indtil nu lå tilfældigheden i *bakterierne*. Men vejret svinger
   også — nogle dage er der mere mad. Det er **miljøstøj**, og den lægges på med
   Euler-Maruyama (notebook 1, Opgave 22):
   ```python
   t, X = simuler_maruyama(drift=lambda t, x: 1.0*x*(1 - x/40),
                           stoej=lambda t, x: 0.3*x,      # miljøet svinger
                           start=5.0, t_slut=20.0, dt=0.001, antal_baner=12, seed=1)
   plot_baner(t, X, titel="Logistisk vækst med miljøstøj (Euler-Maruyama)",
              xlabel="tid", ylabel="antal bakterier")
   ```
   Hvilken slags tilfældighed beskriver hver af de tre motorer?
""")

_(23, "Epidemien: fire motorer, samme R₀, fire verdener", "epidemiologi",
  "velblandet_vs_gitter", "Velblandet mod rumlig: den antagelse afgør, hvordan epidemien forløber",
  """
Det her er den vigtigste opgave i notebooken.

Vi har mødt SIR-modellen fire gange: som **differentialligning** (notebook 1, Opgave 5), som
**Gillespie** (Opgave 6), på et **gitter** (Opgave 17) og blandt **agenter, der bevæger sig**
(Opgave 18).

Det tal, alle taler om under en epidemi, er $R_0$: hvor mange andre smitter én syg person i
gennemsnit, når alle omkring hende er raske.

Nu giver vi **alle fire motorer det samme $R_0$** og lader dem køre. Så må de vel give det
samme?
""",
  "Alle fire motorer, matchet på $R_0$. Vi regner først $R_0$ ud for gitteret.",
  ["""
# ===== Værdier du kan ændre =====
p_smitte = 0.3     # chance for at smitte en bestemt nabo pr. skridt
p_rask   = 0.1     # chance for selv at blive rask pr. skridt
# ================================

# Hvor stor er chancen for, at jeg NÅR at smitte en bestemt nabo,
# før jeg selv bliver rask? (De to ting konkurrerer om at ske først.)
p_naa_at_smitte = 1 - p_rask*(1 - p_smitte) / (1 - (1 - p_rask)*(1 - p_smitte))

R0 = 4 * p_naa_at_smitte        # jeg har 4 naboer på gitteret
gamma = p_rask                  # helbredelsesrate
beta  = R0 * gamma              # smitterate, så de velblandede modeller får SAMME R0

print("På gitteret når jeg at smitte hver enkelt nabo med %.1f %% sandsynlighed."
      % (100*p_naa_at_smitte))
print("Med 4 naboer giver det  R0 = %.2f" % R0)
print()
print("Det giver de velblandede modeller: beta = %.3f, gamma = %.3f  ->  R0 = %.2f"
      % (beta, gamma, beta/gamma))
""", """
# ===== Værdier du kan ændre =====
p_smitte      = 0.3    # smitte-chance pr. nabo pr. skridt (bestemmer R0)
p_rask        = 0.1    # helbredelses-chance pr. skridt
I0            = 3      # antal smittede ved start
L_gitter      = 100    # gitterets sidelængde -> N = L_gitter**2 mennesker
antal_agenter = 1000   # antal personer i agent-modellen
L_agent       = 32.0   # agent-kassens sidelængde
fart          = 1.0    # hvor hurtigt agenterne bevæger sig (prøv 0.25, 1.0, 3.0)
radius        = 0.5    # smitteradius i agent-modellen
t_slut        = 200.0  # hvor længe vi simulerer
dt            = 0.05   # tidsskridt for differentialligningen
# ================================

N = L_gitter**2                 # lige så mange mennesker som felter på gitteret

# alle velblandede modeller matches på det SAMME R0 som gitteret:
p_naa = 1 - p_rask*(1 - p_smitte) / (1 - (1 - p_rask)*(1 - p_smitte))
R0 = 4 * p_naa
gamma = p_rask
beta = R0 * gamma

# ---- MOTOR 1: differentialligning (alle møder alle) ----
def sir(t, y):
    S, I, R = y
    smitte = beta * S * I / N
    rask   = gamma * I
    return np.array([-smitte, smitte - rask, rask])

t_ode, y_ode = simuler_differential(sir, [N-I0, I0, 0.0], t_slut=t_slut, dt=dt)

# ---- MOTOR 2: Gillespie (alle møder alle, men tilfældigt) ----
reaktioner_sir = [
    (lambda s: beta * s[0] * s[1] / N, np.array([-1.0, +1.0,  0.0])),
    (lambda s: gamma * s[1],           np.array([ 0.0, -1.0, +1.0])),
]
t_gil, y_gil = simuler_gillespie([N-I0, I0, 0.0], reaktioner_sir, t_slut=t_slut, seed=1)

# ---- MOTOR 3: gitter (man smitter kun sine naboer) ----
gitter = simuler_epidemi_gitter(L=L_gitter, p_smitte=p_smitte, p_rask=p_rask,
                                antal_smittede_start=I0, antal_skridt=int(t_slut), seed=1)

# ---- MOTOR 4: agenter, der bevæger sig ----
agenter = simuler_epidemi_agenter(antal_personer=antal_agenter, L=L_agent, fart=fart, radius=radius,
                                  p_smitte=p_smitte, p_rask=p_rask,
                                  antal_smittede_start=I0, antal_skridt=int(t_slut), seed=1)

plt.figure(figsize=(9, 5))
plt.plot(t_ode, y_ode[:, 1]/N, "k-", lw=3, label="1. differentialligning (alle møder alle)")
plt.plot(t_gil, y_gil[:, 1]/N, lw=1.5, label="2. Gillespie (alle møder alle, tilfældigt)")
plt.plot(gitter.tid, gitter.I/N, lw=2, label="3. gitter (kun naboer)")
plt.plot(agenter.tid, agenter.I/antal_agenter, lw=2, label="4. agenter (folk der går rundt)")
plt.xlabel("tid"); plt.ylabel("andel af befolkningen, der er syg PÅ ÉN GANG")
plt.title("Samme sygdom. Samme $R_0$ = %.1f. Fire motorer." % R0)
plt.legend(); plt.grid(alpha=0.3)

print("%-42s %10s %10s %12s" % ("motor", "top (%)", "top (tid)", "ramt i alt (%)"))
print("-" * 78)
def opsummer(navn, tid, I, R_slut, N_):
    print("%-42s %9.1f%% %10.0f %11.0f%%"
          % (navn, 100*I.max()/N_, tid[np.argmax(I)], 100*R_slut/N_))
opsummer("1. differentialligning (alle møder alle)", t_ode, y_ode[:,1], y_ode[-1,2], N)
opsummer("2. Gillespie (alle møder alle)", t_gil, y_gil[:,1], y_gil[-1,2], N)
opsummer("3. gitter (kun naboer)", gitter.tid, gitter.I, gitter.R[-1], N)
opsummer("4. agenter (folk der går rundt)", agenter.tid, agenter.I, agenter.R[-1], antal_agenter)
"""],
  """
Kig godt på tallene. **Samme sygdom, samme $R_0$ — og fire helt forskellige verdener.**

De to **velblandede** motorer (1 og 2) er enige med hinanden: en voldsom top, hvor en
tredjedel af befolkningen er syg **på én gang**. De to **rumlige** motorer (3 og 4) giver en
top, der er 2–3 gange lavere, og som kommer senere.

Hvorfor? Fordi $R_0$ kun gælder, **så længe alle mine naboer er raske**. På et gitter er de
det ikke ret længe: naboerne bliver smittet af mig eller af hinanden, og så sidder jeg og
"smitter" folk, der allerede er syge eller immune. Mine smitteforsøg er **spildte**.

Læg så mærke til en detalje, der er værd at stoppe op ved: **den lave top betyder ikke, at
færre bliver syge.** På gitteret ender *alle* med at få den — bølgen skyller ubønhørligt hen
over gitteret, det tager bare lang tid. Blandt agenterne brænder epidemien derimod ud, før den
når alle.

At "flade kurven ud" og at "gøre epidemien mindre" er altså **ikke det samme**.

1. **Skriv ned:** hvilken motor ville du bruge, hvis du var sundhedsmyndighed og skulle vurdere,
   hvor mange **hospitalssenge** der skal bruges? Begrund det ud fra tabellen — og husk, at det
   er *tophøjden*, der fylder sengene.
2. Forklar med dine egne ord, hvorfor de smittede på gitteret "spilder" en stor del af deres
   smitteforsøg — og hvorfor det ikke sker i den velblandede model.
3. **Gæt først:** Du skruer op for `fart` i agent-modellen. Kommer den så til at ligne
   **gitteret** mere eller den **velblandede** model mere? Prøv `fart=0.25`, `1.0` og `3.0`.

   Pointen: `fart` er en knap, der skruer mellem de to yderpunkter. Bevæger folk sig uendelig
   hurtigt, møder alle alle — og så *er* agent-modellen den velblandede model. Bevæger de sig
   slet ikke, er den et gitter. **Virkeligheden ligger et sted imellem.**
4. ⭐ Motor 1 og 2 får det $R_0$, du selv **giver** dem. Men i agent-modellen kan du ikke give
   et $R_0$ — det **kommer ud** af, hvor tæt folk går. Diskutér, hvad det betyder for, hvor meget
   man kan stole på et $R_0$, man læser i avisen.
""")

_(24, "Diffusion: tre motorer, én lov", "biofysik",
  "sqrt_dt", "Den hakkede tilfældige gang og den glatte Euler-Maruyama giver den samme lov",
  """
Den tilfældige gang (notebook 1, Opgave 14) er hakket og diskret. Euler-Maruyama (notebook 1,
Opgave 19) er glat og kontinuert. De ser fuldstændig forskellige ud.

Alligevel opfylder de **den samme lov**: $\\langle x^2 \\rangle = 2Dt$.

Og der er en bro mellem dem. En tilfældig gang med skridtlængde $a$ og skridttid $\\tau$
svarer til en diffusionskonstant

$$D = \\frac{a^2}{2\\tau}$$

Det er en af de smukkeste formler i fysikken: den binder det **mikroskopiske** (ét enkelt
skridt) sammen med det **makroskopiske** (hvordan en blækdråbe breder sig).
""",
  "`simuler_tilfaeldig_gang` mod `simuler_brownsk` — plus den analytiske klokkekurve.",
  ["""
# ===== Værdier du kan ændre =====
a            = 1.0    # skridtlængde i den tilfældige gang
tau          = 1.0    # tid pr. skridt
antal_skridt = 200    # hvor mange skridt / hvor længe
antal_baner  = 3000   # hvor mange partikler vi midler over
dt           = 0.5    # tidsskridt for Euler-Maruyama (MOTOR 2)
# ================================

D = a**2 / (2*tau)         # broen mellem de to beskrivelser
print("En tilfældig gang med a = %.1f og tau = %.1f svarer til D = %.2f" % (a, tau, D))

# ---- MOTOR 1: tilfældig gang på et gitter ----
baner = simuler_tilfaeldig_gang(antal_skridt, antal_baner=antal_baner, dim=1, seed=1)
t_gang = np.arange(antal_skridt + 1) * tau
msd_gang = (baner**2).mean(axis=0) * a**2

# ---- MOTOR 2: Euler-Maruyama ----
t_em, X = simuler_brownsk(D, start=0.0, t_slut=antal_skridt*tau, dt=dt,
                          antal_baner=antal_baner, seed=2)
msd_em = (X**2).mean(axis=0)

plt.plot(t_gang, msd_gang, lw=2, label="1. tilfældig gang (±1 skridt)")
plt.plot(t_em, msd_em, lw=2, label="2. Euler-Maruyama (glat støj)")
plt.plot(t_gang, 2*D*t_gang, "k--", lw=2, label="teorien $\\\\langle x^2\\\\rangle = 2Dt$")
plt.xlabel("tid"); plt.ylabel("$\\\\langle x^2 \\\\rangle$")
plt.title("To vidt forskellige motorer — én lov")
plt.legend(); plt.grid(alpha=0.3);
""",
   ("""**Motor 3:** kig på hele *skyen* af partikler i stedet for på $\\langle x^2\\rangle$.
Diffusionsligningen siger, at skyen skal være en klokkekurve, der breder sig som
$\\sqrt{2Dt}$. Det er den **glatte, makroskopiske** beskrivelse.""", """
# ===== Værdier du kan ændre =====
a            = 1.0            # skridtlængde
tau          = 1.0           # tid pr. skridt
antal_skridt = 200           # hvor mange skridt
antal_baner  = 3000          # hvor mange partikler
tidspunkter  = [20, 80, 200]  # de tidspunkter, vi tegner skyen ved
# ================================

D = a**2 / (2*tau)
baner = simuler_tilfaeldig_gang(antal_skridt, antal_baner=antal_baner, dim=1, seed=1)

fig, akser = plt.subplots(1, 3, figsize=(14, 4), sharey=True)

for ax, tid in zip(akser, tidspunkter):
    n = int(tid / tau)
    ax.hist(baner[:, n] * a, bins=40, density=True, color="#4C72B0",
            edgecolor="white", label=f"{antal_baner} partikler (tilfældig gang)")
    x_glat = np.linspace(-60, 60, 300)
    klokke = np.exp(-x_glat**2 / (4*D*tid)) / np.sqrt(4*np.pi*D*tid)
    ax.plot(x_glat, klokke, "k--", lw=2, label="diffusionsligningen")
    ax.set_title("t = %d   (typisk afstand %.0f)" % (tid, np.sqrt(2*D*tid)))
    ax.set_xlabel("position x"); ax.grid(alpha=0.3)
akser[0].set_ylabel("andel af partiklerne"); akser[0].legend()
plt.suptitle("Skyen af hakkede, tilfældige gange bliver til en glat klokkekurve");
""")],
  """
1. De to motorer i den første graf ligner hinanden — men kig godt efter. Den ene er en
   **trappe** (hele skridt), den anden er glat. Hvorfor er de alligevel enige om
   $\\langle x^2\\rangle$?
2. **Gæt først, regn så:** halvér skridtlængden til `a = 0.5`, men behold `tau = 1.0`. Bliver
   diffusionen to eller fire gange langsommere? Tjek med formlen — og kør så koden.
3. **En enkelt partikel opfører sig fuldstændig tilfældigt. Men 3000 af dem tilsammen følger
   en helt glat, forudsigelig kurve.** Skriv med dine egne ord ned, hvordan det kan lade sig
   gøre.
4. Læg mærke til overskrifterne: den typiske afstand vokser som $\\sqrt{t}$, ikke som $t$.
   Efter 4 gange så lang tid er partiklen kun kommet **dobbelt** så langt. Hvorfor?
5. ⭐ Sæt `dt=5.0` i Euler-Maruyama-motoren (10 gange større tidsskridt). Ændrer
   $\\langle x^2\\rangle$-kurven sig? Hvorfor **ikke**?
""")

_(25, "Trafik og ribosomer: to regelsæt", "kompleks fysik",
  "ribosom_paa_mrna", "Den samme TASEP-model beskriver både biler på en vej og ribosomer på et mRNA",
  """
Til sidst en kort en. I Opgave 9 og 12 simulerede du trafik på **to** måder:

* **TASEP:** bilerne hopper ét felt frem, hvis der er plads. Ingen fart, ingen acceleration.
  Ekstremt simpelt.
* **Din egen hastighedsmodel:** bilerne har en *fart*, de accelererer, holder afstand og
  bremser. Meget mere realistisk.

Begge modeller giver **trafikpropper, der driver baglæns**. Den simple model fanger altså det
væsentlige — selvom den er "forkert" om næsten alle detaljer.

Og i Opgave 16 så du, at TASEP slet ikke handlede om biler til at begynde med: den blev
opfundet til **ribosomer på mRNA**. Samme model. Helt andet system.
""",
  "`simuler_tasep` mod `simuler_trafik` — samme system, to regelsæt.",
  ["""
# ===== Værdier du kan ændre =====
L             = 100    # vejlængde (bruges af begge modeller)
alpha         = 0.6    # TASEP: rate for biler ind
beta          = 0.6    # TASEP: rate for biler ud
t_slut        = 300.0  # TASEP: hvor længe vi simulerer
dt            = 0.1    # TASEP: tidsskridt
fartgraense   = 5      # Nagel-Schreckenberg: højeste fart
bremse_chance = 0.3    # Nagel-Schreckenberg: chance for tilfældig bremsning
antal_biler   = 30     # Nagel-Schreckenberg: antal biler
antal_skridt  = 300    # Nagel-Schreckenberg: antal tidsskridt
seed          = 1      # skift tal (eller None) for en ny kørsel
# ================================

# TASEP: den simple model
res_tasep = simuler_tasep(L=L, alpha=alpha, beta=beta, t_slut=t_slut, dt=dt, seed=seed)

# Nagel-Schreckenberg: fart, fartgrænse og tilfældig bremsning
def hastighedsmodel(fart, afstand):
    ny = min(fart + 1, fartgraense)           # accelerér, men hold fartgrænsen
    if np.random.random() < bremse_chance:    # en chauffør tager foden af speederen
        ny = max(ny - 1, 0)
    return ny

res_ns = simuler_trafik(hastighedsmodel, L=L, antal_biler=antal_biler,
                        antal_skridt=antal_skridt, seed=seed)

plot_rumtid(res_tasep, titel="TASEP: hop ét felt (og ribosomer på mRNA)")
plot_rumtid(res_ns, titel="Nagel-Schreckenberg: rigtig fart og bremsning")
print("Begge viser sorte bånd, der skråner BAGLÆNS. Det er trafikpropper.")
"""],
  """
1. Sammenlign de to rum-tid-diagrammer. Hvad har de til fælles? Hvad er forskelligt?
2. **Skriv ned:** TASEP-modellen er åbenlyst forkert — biler har jo en fart! Alligevel
   forudsiger den trafikpropper korrekt. Hvad fortæller det os om, hvad en model skal kunne
   for at være **nyttig**?
3. ⭐ Den samme model beskriver både biler på en motorvej og ribosomer på et mRNA. Diskutér,
   hvad det egentlig betyder: er det en tilfældighed — eller er der noget dybere på spil, når
   to så forskellige systemer adlyder de samme regler?
""")

_(26, "Hvilken motor ville du vælge? (ingen computer)", "metode",
  "vaelg_din_motor", "Et beslutningstræ: få enheder giver Gillespie, rummet giver gitter, mange og velblandede giver en differentialligning",
  """
Du har nu set det samme system simuleret med op til fire forskellige motorer. Her er det, du
kan tage med dig:

| Spørgsmål om dit system | Vælg |
|---|---|
| Er der **mange** enheder (tusinder af molekyler, en hel befolkning)? | **Differentialligning** — hurtig, glat, og præcis nok |
| Er der **få** enheder (10 molekyler, 5 individer, 2 smittede)? | **Gillespie** — tilfældigheden er hele historien, og kun den kan vise uddøen |
| Sker der noget **sjældent**? | **Hændelses-drevet**, aldrig tids-drevet — ellers spilder du 99,9 % af skridtene |
| Betyder det noget, **hvem der er nabo til hvem**? | **Gitter** eller **agenter** — en velblandet model lyver |
| Vil du bare have et **gennemsnit** over mange forsøg? | **Monte Carlo** |
| Er ligningen glat, og skal svaret være **præcist**? | **RK4** (eller **RK45**, hvis systemet skifter tempo) |
| Svinger **omgivelserne** (vejret, temperaturen)? | **Euler-Maruyama** — støj i selve ligningen |

Og den vigtigste regel af dem alle:

> **Enhver simulering antager noget.** Differentialligningen antager, at der er mange enheder.
> Den velblandede model antager, at alle møder alle. Et stort $\\Delta t$ antager, at der ikke
> sker noget vildt imellem to skridt.
>
> **Du skal kende antagelsen — for den er der, hvor simuleringen lyver.**
""",
  "Ingen. Det her er en tænkeopgave.",
  [],
  """
For hvert af scenarierne nedenfor: **hvilken motor ville du vælge, og hvorfor?** Skriv én-to
sætninger til hver. Der er ikke altid ét rigtigt svar — **begrundelsen** er det vigtige.

1. Du skal forudsige, hvor meget medicin der er tilbage i blodet på en patient 6 timer efter
   en pille. Der er **milliarder** af molekyler.
2. En dyreart er nede på **12 individer** i en zoologisk have. Du skal vurdere, om den uddør
   de næste 50 år.
3. Du skal finde ud af, hvor mange **hospitalssenge** en ny influenza kræver i en by, hvor folk
   pendler mellem bydele.
4. Et Geigertæller-præparat udsender i gennemsnit **ét klik hvert tiende minut**. Du skal
   simulere en hel uge.
5. Du skal beregne banen for en **satellit** på vej til Mars, og NASA vil have den til at ramme.
6. Du skal finde ud af, hvor tit en spiller vinder et bestemt **terningespil**. Reglerne er
   indviklede, men du kan let programmere ét spil.

⭐ **Bonus:** find selv et system fra din hverdag (kø i kantinen, rygter på TikTok, brand i en
bygning, biler ved et lyskryds) og beskriv, hvilken motor du ville vælge — og hvad din model
ville **antage**, som ikke passer i virkeligheden.
""")


DELE = [
    ("A. Poisson-processer og Gillespie", list(range(1, 9))),
    ("B. Gitre, trafik og faseovergange", list(range(9, 17))),
    ("C. Rumlige og komplekse systemer", list(range(17, 21))),
    ("D. Samme system, flere metoder", list(range(21, 27))),
]

INTRO = """
Det her er den **anden halvdel** af værktøjskassen: diskrete **hændelser**, der sker ét ad
gangen, og **gitre**, hvor simple lokale regler giver overraskende kompleks adfærd.

Til sidst — i **Del D** — vender vi det hele på hovedet: dér tager vi ét system ad gangen og
simulerer det med **flere forskellige motorer**, for at finde ud af, hvornår de er enige, og
hvornår den ene **lyver**. Det er den vigtigste ting, du kan lære om simulering.

Du skal **ikke skrive simuleringerne fra bunden**. ⭐ markerer ekstra udfordringer.

Første halvdel — differentialligninger, Monte Carlo og Brownske bevægelser — ligger i
`01_ligninger_og_tilfaeldighed.ipynb`.
"""


def byg_den(byg):
    byg("02_haendelser_og_komplekse_systemer.ipynb",
        "02 · Hændelser, gitre og komplekse systemer", INTRO, DELE, O)
