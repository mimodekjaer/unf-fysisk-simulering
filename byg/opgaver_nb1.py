"""Indholdet til notebook 1 — "Ligninger og tilfældighed"."""

from byg_notebooks import Opgave

O = []


def _(nr, titel, fag, diagram, alt, system, metode, koder, dintur):
    O.append(Opgave(nr, titel, fag, diagram, alt, system, metode, koder, dintur))


# ======================================================================
# DEL A — Differentialligninger
# ======================================================================
_(1, "Tidsskridtet og Eulers metode", "metode",
  "euler_trappe", "Eulers metode tegnet som en trappe af tangenter under den sande kurve",
  """
Rigtig mange ting i naturen beskrives ved, hvor **hurtigt** de ændrer sig. En
**differentialligning** siger netop dét: $\\dfrac{dx}{dt} = f(t,x)$.

Vi tester metoden på noget, vi kender facit til: $\\dfrac{dx}{dt}=x$ med $x(0)=1$. Det
betyder "$x$ vokser lige så hurtigt, som $x$ selv er stor", og den sande løsning er
$x(t)=e^{t}$.

Eulers metode i ord: *ny værdi = gammel værdi + (ændring pr. sekund) · (antal sekunder)*.
Vi bruger hældningen i **starten** af skridtet og lader den gælde hele skridtet igennem.
""",
  "`simuler_differential(f, start, t_slut, dt, metode=\"euler\")`",
  ["""
# ===== Værdier du kan ændre =====
start  = 1.0     # startværdi x(0)
t_slut = 3.0     # hvor længe vi simulerer
dt     = 0.5     # tidsskridt
# ================================

def f(t, x):
    return x          # dx/dt = x

t, x = simuler_differential(f, start, t_slut, dt, metode="euler")

ax = plot_baner(t, x, labels=["Euler"], titel=f"dx/dt = x med dt = {dt}",
                xlabel="t", ylabel="x")
ax.plot(t, np.exp(t), "k--", label="sand løsning $e^t$")
ax.legend();
""", """
# ===== Værdier du kan ændre =====
start       = 1.0               # startværdi x(0)
t_slut      = 3.0               # hvor længe vi simulerer
dt_vaerdier = [0.5, 0.2, 0.05]  # de tidsskridt, vi sammenligner
# ================================

def f(t, x):
    return x

for dt in dt_vaerdier:
    t, x = simuler_differential(f, start, t_slut, dt, metode="euler")
    plt.plot(t, x, label=f"Euler, dt={dt}")

plt.plot(t, np.exp(t), "k--", label="sand $e^t$")
plt.xlabel("t"); plt.ylabel("x"); plt.title("Mindre dt → mindre fejl")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. **Gæt først (uden at køre):** Euler bruger hældningen i *starten* af hvert skridt.
   Ender resultatet **over** eller **under** den sande kurve $e^t$?
2. Kør den første celle. Havde du ret?
3. Kør den anden celle med tre forskellige $\\Delta t$. **Skriv ned:** hvad sker der med
   afstanden til den sorte kurve, når $\\Delta t$ bliver mindre?
4. ⭐ Cirka hvor mange gange mindre bliver fejlen, hver gang du **halverer** $\\Delta t$?

**Det vigtige at tage med:** Et mindre tidsskridt giver et mere præcist svar — men koster
flere beregninger. En god $\\Delta t$ er én, hvor svaret **ikke ændrer sig nævneværdigt**,
når du gør $\\Delta t$ endnu mindre.
""")

_(2, "Samme system, tre metoder", "metode",
  "tre_motorer", "Euler bruger én hældning, RK4 kombinerer fire, RK45 vælger selv skridtet",
  """
Det er den **samme** differentialligning som i Opgave 1 — men vi kan vælge forskellige
*motorer* til at simulere den. Det er kernen i hele emnet.

| Metode | Idé | Pris pr. skridt |
|---|---|---|
| `"euler"` | brug hældningen i starten af skridtet | 1 udregning |
| `"rk4"` | kombinér fire hjælpepunkter (start, midte, slut) | 4 udregninger |
| `"rk45"` | som RK4, men **vælger selv** tidsskridtet ud fra fejlen | 6 udregninger |
""",
  "`simuler_differential(..., metode=\"euler\" / \"rk4\" / \"rk45\")` — samme $\\Delta t$ til begge.",
  ["""
# ===== Værdier du kan ændre =====
start  = 1.0     # startværdi x(0)
t_slut = 3.0     # hvor længe vi simulerer
dt     = 0.5     # samme tidsskridt til begge metoder
# ================================

def f(t, x):
    return x          # præcis samme system som i Opgave 1

t, x_euler = simuler_differential(f, start, t_slut, dt, metode="euler")
t, x_rk4   = simuler_differential(f, start, t_slut, dt, metode="rk4")

plt.plot(t, x_euler, "o-", label="Euler")
plt.plot(t, x_rk4,   "s-", label="RK4")
plt.plot(t, np.exp(t), "k--", label="sand $e^t$")
plt.xlabel("t"); plt.ylabel("x"); plt.title(f"Samme system, to metoder (dt = {dt})")
plt.legend(); plt.grid(alpha=0.3)

sandt = np.exp(t_slut)
print(f"Fejl ved t={t_slut:.0f}:   Euler =", round(abs(x_euler[-1]-sandt), 3),
      "    RK4 =", round(abs(x_rk4[-1]-sandt), 4))
"""],
  """
1. Hvor stor er fejlen ved $t=3$ for Euler og for RK4? (Cellen printer den.)
2. RK4 laver **fire** funktionsudregninger pr. tidsskridt mod Eulers **ene**. Diskutér:
   hvornår kan det alligevel bedst betale sig at bruge RK4?
3. `rk45` vælger **selv** sit tidsskridt ud fra en fejltolerance. Forklar med egne ord,
   hvorfor det er smart, når systemet nogle gange ændrer sig hurtigt og nogle gange
   langsomt. (Tænk på planetbanen i Opgave 7.)
""")

_(3, "✏️ Fyld selv formlen ud: logistisk vækst", "biologi",
  "logistisk_kasse", "Logistisk vækst: vækst ind, trængsel ud, og en S-kurve mod bæreevnen K",
  """
En bakteriekultur i en petriskål. I starten er der masser af plads og mad, så den vokser
hurtigt. Men efterhånden bliver der trængsel, og væksten bremser, indtil skålen er "fuld"
ved en **bæreevne** $K$:

$$\\frac{dx}{dt} = r\\,x\\left(1 - \\frac{x}{K}\\right)$$

Når $x$ er lille, er $(1-x/K)\\approx 1$, og den vokser næsten som i Opgave 1. Når $x$
nærmer sig $K$, går $(1-x/K)\\to 0$, og væksten standser.
""",
  "`simuler_differential` — men **du** skriver systemet.",
  ["""
# ===== Værdier du kan ændre =====
r      = 0.8     # væksthastighed
K      = 1000    # bæreevne
start  = 10.0    # antal bakterier ved start
t_slut = 25.0    # hvor længe vi simulerer
dt     = 0.05    # tidsskridt
# ================================

def vaekst(t, x):
    # DIN OPGAVE: skriv den logistiske vækst  dx/dt = r*x*(1 - x/K)
    return 0.0          # <-- erstat 0.0 med den rigtige formel

t, x = simuler_differential(vaekst, start, t_slut, dt)
ax = plot_baner(t, x, titel="Logistisk vækst (fyld formlen ud!)",
                xlabel="tid", ylabel="antal bakterier")
ax.axhline(K, color="k", linestyle=":", label="bæreevne K"); ax.legend();
"""],
  """
1. **Skriv selv formlen ind**, så du får en S-formet kurve. (Med `0.0` sker der
   ingenting — så ved du, at du mangler at fylde den ud!)
2. **Tjek din forståelse:** Hvad sker der med leddet $(1-x/K)$, når $x$ er meget lille?
   Og når $x$ nærmer sig $K$? Brug det til at forklare kurvens form.
3. Sæt $r$ op (fx `r = 2.0`). Når kurven sit loft hurtigere eller langsommere?
4. Hvad sker der, hvis startværdien er **større** end $K$ (fx `start=1500`)? Gæt først,
   simulér så.
""")

_(4, "Radioaktivt henfald", "fysik",
  "henfald_kerner", "Halveringstid: for hver periode henfalder halvdelen af kernerne",
  """
Et stykke radioaktivt materiale med $N$ kerner. Hver kerne kan henfalde, og jo flere
kerner der er, jo flere henfald sker der pr. sekund:

$$\\frac{dN}{dt} = -\\lambda N$$

Minustegnet betyder, at antallet *falder*. Den sande løsning er den berømte
eksponentielle aftagen, $N(t)=N_0 e^{-\\lambda t}$.

I **notebook 2, Opgave 1** ser vi præcis det samme henfald — men som enkelte, tilfældige
hændelser i stedet for en glat kurve.
""",
  "`simuler_differential` (RK4).",
  ["""
# ===== Værdier du kan ændre =====
lam    = 0.3       # henfaldsrate (lambda)
start  = 1000.0    # antal kerner ved start (N0)
t_slut = 20.0      # hvor længe vi simulerer
dt     = 0.1       # tidsskridt
# ================================

def henfald(t, N):
    return -lam * N

t, N = simuler_differential(henfald, start, t_slut, dt)
ax = plot_baner(t, N, labels=["simuleret"], titel="Radioaktivt henfald",
                xlabel="tid", ylabel="antal kerner N")
ax.plot(t, start*np.exp(-lam*t), "k--", label="sand $N_0 e^{-\\\\lambda t}$")
ax.legend();
"""],
  """
1. Aflæs **halveringstiden**: hvornår er der 500 kerner tilbage? Sammenlign med
   $T_{1/2} = \\ln 2/\\lambda$.
2. Fordobl $\\lambda$. Bliver halveringstiden halveret? Gæt først.
3. ⭐ Sæt `start=10` i stedet for 1000. Kurven ser stadig glat ud — men er det
   realistisk med kun 10 kerner? (Det tager vi fat på i notebook 2.)
""")

_(5, "Hvordan en epidemi spreder sig (SIR)", "biologi",
  "sir_kasser", "SIR-modellen: S går til I med raten beta S I / N, og I går til R med raten gamma I",
  """
En smitsom sygdom rammer en by. Hvor mange når at blive syge, hvornår topper det, og dør
den ud af sig selv? Den klassiske **SIR-model** svarer på det ved at dele befolkningen i
tre grupper:

* **S** (*susceptible*): raske, der kan blive smittet.
* **I** (*infected*): syge, der smitter andre.
* **R** (*recovered*): immune, der hverken smitter eller smittes.

$$\\frac{dS}{dt}=-\\beta\\frac{SI}{N},\\quad
\\frac{dI}{dt}=\\beta\\frac{SI}{N}-\\gamma I,\\quad
\\frac{dR}{dt}=\\gamma I$$

Det vigtige tal er **smittetallet** $R_0 = \\beta/\\gamma$: hvor mange én syg i gennemsnit
når at smitte. Er $R_0>1$, vokser epidemien; er $R_0<1$, dør den ud.

Her er `start` en **liste** `[S, I, R]`, og `f` returnerer et array med de tre afledte.
""",
  "`simuler_differential` med et system af tre ligninger.",
  ["""
# ===== Værdier du kan ændre =====
beta   = 0.4            # smitterate
gamma  = 0.1            # helbredelsesrate
start  = [990, 10, 0]   # start: [S raske, I syge, R immune]
t_slut = 160            # hvor længe vi simulerer (dage)
dt     = 0.1            # tidsskridt
# ================================

def sir(t, y):
    S, I, R = y
    N = S + I + R
    dS = -beta * S * I / N
    dI =  beta * S * I / N - gamma * I
    dR =  gamma * I
    return np.array([dS, dI, dR])

t, y = simuler_differential(sir, start, t_slut, dt)
plot_baner(t, y, labels=["S (raske)", "I (syge)", "R (immune)"],
           titel=f"SIR-epidemi  (R0 = β/γ = {beta/gamma:.1f})",
           xlabel="dage", ylabel="antal personer");
"""],
  """
1. Kør modellen og beskriv kurven for de syge: hvornår topper epidemien, og hvor mange
   bliver **aldrig** smittet?
2. **Overslag:** Hvis hver syg i gennemsnit smitter $R_0 = 4$ andre, virker det så
   plausibelt, at en stor del af befolkningen rammes? Sæt derefter $\\beta$ ned
   (fx `beta = 0.2`, så `beta = 0.15`). Hvad sker der med toppen?
3. ⭐ Find ved at prøve dig frem den værdi af $\\beta$, hvor epidemien lige akkurat ikke
   længere giver en stor bølge. Hvilket $R_0$ svarer det til?

**Den samme model dukker op igen tre gange:** som tilfældige hændelser (notebook 2,
Opgave 6), på et gitter (notebook 2, Opgave 17) og blandt folk, der bevæger sig
(notebook 2, Opgave 18). De giver **ikke** det samme svar.
""")

_(6, "Rovdyr og bytte (Lotka-Volterra)", "økologi",
  "lotka_ring", "Harer og ræve i en evig cyklus, og faseplanets lukkede sløjfe",
  """
Harer ($H$) og ræve ($R$) i en skov:

* Harer formerer sig: leddet $+aH$.
* Ræve spiser harer: harerne falder ($-bHR$), rævene vokser ($+c\\,bHR$).
* Ræve dør, hvis der ikke er mad nok: leddet $-dR$.

$$\\frac{dH}{dt}= aH - bHR, \\qquad \\frac{dR}{dt}= c\\,bHR - dR$$

Antallet svinger i en evig cyklus: mange harer → flere ræve → færre harer → færre ræve →
flere harer … Tegner man ræve **mod** harer, bliver det en **lukket sløjfe**.
""",
  "`simuler_differential` + `plot_faseplan`.",
  ["""
# ===== Værdier du kan ændre =====
a      = 1.0       # harernes fødselsrate
b      = 0.02      # hvor tit et møde ræv-hare ender med en spist hare
c      = 0.5       # hvor mange nye ræve pr. spist hare
d      = 0.5       # rævenes dødsrate
start  = [40, 9]   # start: [antal harer, antal ræve]
t_slut = 40        # hvor længe vi simulerer
dt     = 0.01      # tidsskridt
# ================================

def lotka(t, z):
    H, R = z
    dH = a*H - b*H*R
    dR = c*b*H*R - d*R
    return np.array([dH, dR])

t, z = simuler_differential(lotka, start, t_slut, dt)
plot_baner(t, z, labels=["harer", "ræve"], titel="Rovdyr og bytte",
           xlabel="tid", ylabel="antal dyr")

plot_faseplan(z, titel="Faseplan: et lukket kredsløb",
              xlabel="harer", ylabel="ræve");
"""],
  """
1. Aflæs på kurven: kommer toppen af **ræve** før eller efter toppen af **harer**?
   Forklar hvorfor.
2. Kig på faseplanet. Hvad betyder det, at banen er en **lukket** sløjfe?
3. Skru på `d` (rævenes dødsrate). Hvad sker der med sløjfens størrelse?
4. ⭐ I virkeligheden uddør bestande nogle gange. Det kan denne model aldrig vise. Hvorfor
   ikke? (Se notebook 2, Opgave 22.)
""")

_(7, "Planetens bane — når metoden afgør alt", "astronomi",
  "planet_spiral", "Euler spiraler udad og tilfører energi; RK4 holder banen",
  """
En planet, der løber om en stjerne. Tilstanden er fire tal: position $(x,y)$ og fart
$(v_x,v_y)$. Tyngdekraften trækker altid ind mod centrum, og vi giver planeten en
startfart, så den *burde* løbe i en pæn cirkel.

Det her er det bedste eksempel på, hvorfor **metoden** betyder noget.
""",
  "`simuler_differential` med fire koblede ligninger — kørt med **samme** $\\Delta t$ for begge metoder.",
  ["""
# ===== Værdier du kan ændre =====
start  = [1.0, 0.0, 0.0, 1.0]  # [x, y, vx, vy]: til højre, fart opad → burde give en cirkel
t_slut = 40                    # hvor længe vi simulerer
dt     = 0.05                  # tidsskridt (SAMME for begge metoder)
# ================================

def kredsloeb(t, z):
    x, y, vx, vy = z
    r = np.sqrt(x*x + y*y)
    return np.array([vx, vy, -x/r**3, -y/r**3])

t, ze = simuler_differential(kredsloeb, start, t_slut, dt, metode="euler")
t, zr = simuler_differential(kredsloeb, start, t_slut, dt, metode="rk4")

plt.plot(ze[:,0], ze[:,1], label="Euler")
plt.plot(zr[:,0], zr[:,1], label="RK4")
plt.plot(0, 0, "y*", markersize=18, label="stjerne")
plt.gca().set_aspect("equal"); plt.legend()
plt.title(f"Samme dt = {dt} — Euler mister energi og spiraler ud");
"""],
  """
1. Beskriv, hvad der sker med Eulers bane. Hvad fortæller det om, at Euler ikke bevarer
   energien?
2. Gør Eulers $\\Delta t$ **ti gange mindre** (`dt=0.005`). Bliver banen perfekt — eller
   stadig en smule spiral? Hvad siger det om, at "bare et mindre tidsskridt" ikke altid
   er nok?
3. ⭐ Prøv `metode="rk45"`, som selv vælger tidsskridtet. Hvorfor er det smart til en
   bane, hvor planeten nogle gange bevæger sig hurtigt og nogle gange langsomt?
""")

_(8, "Kanonkuglen (bonus)", "fysik",
  "kanonkugle", "Kastebane med og uden luftmodstand",
  """
En kanonkugle affyres med farten $v_0$ og vinklen $\\theta$. Uden luftmodstand kender du
det skrå kast fra fysiktimerne. Men luften bremser — og bremsen vokser med **farten i
anden**, så det kan man ikke regne i hånden. Det kan man til gengæld simulere.
""",
  "`simuler_differential` med `[x, y, vx, vy]`.",
  ["""
# ===== Værdier du kan ændre =====
g             = 9.82   # tyngdeacceleration
k             = 0.0    # luftmodstand: sæt k > 0, fx k = 0.02
v0            = 40.0   # affyringsfart (m/s)
vinkel_grader = 45     # affyringsvinkel (grader)
t_slut        = 6      # hvor længe vi simulerer
dt            = 0.01   # tidsskridt
# ================================

def kanon(t, z):
    x, y, vx, vy = z
    fart = np.sqrt(vx*vx + vy*vy)
    return np.array([vx, vy, -k*vx*fart, -g - k*vy*fart])

vinkel = np.deg2rad(vinkel_grader)
start = [0, 0, v0*np.cos(vinkel), v0*np.sin(vinkel)]
t, z = simuler_differential(kanon, start, t_slut, dt)
naede_jorden = z[:,1] >= 0
plt.plot(z[naede_jorden,0], z[naede_jorden,1])
plt.xlabel("x [m]"); plt.ylabel("højde [m]"); plt.title("Kanonkuglens bane")
plt.grid(alpha=0.3);
"""],
  """
1. Simulér uden luftmodstand ($k=0$). Passer rækkevidden med, hvad du ved om det skrå kast?
2. Sæt luftmodstanden til ($k = 0.02$). Hvor meget kortere flyver kuglen?
3. ⭐ Eksperimentér med affyringsvinklen. Er $45^\\circ$ stadig den bedste vinkel **med**
   luftmodstand? Prøv fx $35^\\circ$, $40^\\circ$, $45^\\circ$.
""")

_(9, "Enzymer: hvorfor kan en reaktion ikke gå hurtigere?", "biokemi",
  "enzym_maetning", "Enzym plus substrat danner et kompleks, som omdannes til produkt — og reaktionen mætter",
  """
Næsten alle reaktioner i din krop går alt for langsomt af sig selv. Derfor har cellen
**enzymer**: proteiner, der griber fat i et molekyle (*substratet* $S$), laver det om til
et *produkt* $P$, og slipper det igen. Undervejs danner de et **kompleks** $C$:

$$E + S \\;\\xrightarrow{\\;k_1\\;}\\; C \\qquad
C \\;\\xrightarrow{\\;k_{-1}\\;}\\; E + S \\qquad
C \\;\\xrightarrow{\\;k_2\\;}\\; E + P$$

Pointen: **der er kun et begrænset antal enzymer.** Er der masser af substrat, er alle
enzymer optaget hele tiden, og reaktionen kan ikke gå hurtigere — uanset hvor meget mere
substrat du hælder i. Reaktionen **mætter**.
""",
  "`simuler_differential` (RK4) med fire koblede ligninger.",
  ["""
# ===== Værdier du kan ændre =====
k1     = 0.1     # hvor hurtigt enzym + substrat binder sig      (1/(µM·s))
k_af   = 0.5     # hvor hurtigt komplekset slipper igen          (1/s)
k2     = 0.3     # hvor hurtigt komplekset omdanner til produkt  (1/s)
E0     = 0.1     # hvor meget enzym cellen har   (µM)  -- kun lidt!
S0     = 10.0    # hvor meget substrat vi starter med (µM)
t_slut = 600.0   # hvor længe vi simulerer (s)
dt     = 0.05    # tidsskridt
# ================================

def enzym(t, x):
    E, S, C, P = x                # frit enzym, substrat, kompleks, produkt
    binder  = k1 * E * S          # E + S -> C
    slipper = k_af * C            # C -> E + S
    omdan   = k2 * C              # C -> E + P
    return np.array([-binder + slipper + omdan,    # dE/dt
                     -binder + slipper,            # dS/dt
                      binder - slipper - omdan,    # dC/dt
                      omdan])                      # dP/dt

t, x = simuler_differential(enzym, start=[E0, S0, 0.0, 0.0], t_slut=t_slut, dt=dt)

plot_baner(t, x, labels=["E (frit enzym)", "S (substrat)", "C (kompleks)", "P (produkt)"],
           titel="Enzymet omdanner substrat til produkt",
           xlabel="tid (s)", ylabel="koncentration (µM)");
""",
   ("""Nu måler vi reaktionens **starthastighed** — hvor mange µM produkt der dannes pr.
sekund lige i begyndelsen, hvor der stadig er masser af substrat tilbage. Og vi gør det
for flere forskellige mængder substrat.""", """
# ===== Værdier du kan ændre =====
# (E0, k1, k_af, k2 kommer fra cellen ovenfor)
substrat_maengder = np.array([1., 2., 4., 6., 8., 12., 16., 24., 32., 48., 64.])  # substrat vi tester
t_slut   = 10.0   # hvor længe hver kørsel varer (s)
dt       = 0.02   # tidsskridt
vent_til = 3.0    # vent til komplekset er i gang, før vi måler starthastigheden
# ================================

starthastigheder = []

for S_start in substrat_maengder:
    t, x = simuler_differential(enzym, start=[E0, S_start, 0.0, 0.0], t_slut=t_slut, dt=dt)
    P = x[:, 3]
    i = np.searchsorted(t, vent_til)                  # vent til komplekset er i gang
    starthastigheder.append((P[-1] - P[i]) / (t[-1] - t[i]))

starthastigheder = np.array(starthastigheder)

# Teorien (Michaelis-Menten) siger, at kurven har præcis denne form:
Vmax = k2 * E0                 # maksimal hastighed: ALLE enzymer er optaget
Km   = (k_af + k2) / k1        # den substratmængde, hvor man når HALVDELEN af Vmax

plt.plot(substrat_maengder, starthastigheder, "o", ms=7, label="simulering")
S_glat = np.linspace(0, 70, 200)
plt.plot(S_glat, Vmax * S_glat / (Km + S_glat), "k--",
         label="Michaelis-Menten: $v = V_{max}\\\\,S/(K_m+S)$")
plt.axhline(Vmax, color="gray", ls=":", label="$V_{max} = k_2 E_0$")
plt.xlabel("substrat S (µM)"); plt.ylabel("starthastighed (µM/s)")
plt.title("Reaktionen mætter: mere substrat hjælper til sidst ikke")
plt.legend(); plt.grid(alpha=0.3);
""")],
  """
1. **Gæt først:** Du fordobler mængden af substrat. Bliver reaktionen dobbelt så hurtig?
   Kig så på grafen — hvornår passer det, og hvornår passer det slet ikke?
2. Aflæs $V_{max}$ og $K_m$ på grafen. Tjek med formlerne $V_{max} = k_2 E_0$ og
   $K_m = (k_{-1}+k_2)/k_1$.
3. **Fordobl mængden af enzym** (`E0 = 0.2`) og kør begge celler igen. Hvad sker der med
   $V_{max}$? Og med $K_m$? Forklar forskellen.
4. ⭐ Mange giftstoffer virker ved at optage enzymerne, så der er færre *frie* tilbage.
   Prøv `E0 = 0.02`. Hvor meget langsommere bliver kroppens reaktion?
""")

_(10, "Fra gen til protein", "molekylærbiologi",
  "centrale_dogme", "DNA kopieres til mRNA, ribosomer laver protein, og begge nedbrydes igen",
  """
Et gen er en opskrift skrevet i DNA. For at bruge den gør cellen to ting:

1. **Transskription:** DNA'et kopieres til et **mRNA** — en midlertidig arbejdskopi.
2. **Translation:** ribosomer læser mRNA'et og bygger **proteinet**.

Begge dele bliver også nedbrudt igen hele tiden — cellen rydder op:

$$\\frac{dm}{dt} = k_m - d_m\\, m \\qquad\\qquad
\\frac{dp}{dt} = k_p\\, m - d_p\\, p$$

Til sidst går det i **ligevægt**, hvor der laves lige så meget, som der nedbrydes:
$m^* = k_m/d_m$ og $p^* = k_p m^*/d_p$.
""",
  "`simuler_differential` med to koblede ligninger.",
  ["""
# ===== Værdier du kan ændre =====
k_m    = 2.0         # der laves 2 mRNA pr. minut
d_m    = 0.5         # et mRNA lever ca. 1/0.5 = 2 minutter
k_p    = 5.0         # hvert mRNA giver 5 proteiner pr. minut
d_p    = 0.2         # et protein lever ca. 1/0.2 = 5 minutter
start  = [0.0, 0.0]  # start: [antal mRNA, antal proteiner]
t_slut = 60.0        # hvor længe vi simulerer (min)
dt     = 0.01        # tidsskridt
# ================================

def genudtryk(t, x):
    m, p = x
    return np.array([k_m - d_m * m,        # dm/dt
                     k_p * m - d_p * p])   # dp/dt

t, x = simuler_differential(genudtryk, start, t_slut, dt)

m_stjerne = k_m / d_m
p_stjerne = k_p * m_stjerne / d_p
print("Ligevægt: %.0f mRNA og %.0f proteiner" % (m_stjerne, p_stjerne))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(t, x[:, 0]); ax1.axhline(m_stjerne, color="k", ls="--", label="ligevægt $m^*$")
ax1.set_xlabel("tid (min)"); ax1.set_ylabel("antal mRNA"); ax1.set_title("mRNA")
ax1.legend(); ax1.grid(alpha=0.3)
ax2.plot(t, x[:, 1], color="#C44E52"); ax2.axhline(p_stjerne, color="k", ls="--", label="ligevægt $p^*$")
ax2.set_xlabel("tid (min)"); ax2.set_ylabel("antal proteiner"); ax2.set_title("Protein")
ax2.legend(); ax2.grid(alpha=0.3);
"""],
  """
1. mRNA'et rammer sin ligevægt meget hurtigere end proteinet. **Hvorfor?** (Kig på
   levetiderne: 2 minutter mod 5 minutter.)
2. Cellen vil have dobbelt så meget protein. Den kan enten skrue op for `k_m` (lave flere
   mRNA) eller for `k_p` (læse hvert mRNA oftere). **Gæt først:** giver de to ting det
   samme resultat? Prøv derefter begge dele.
3. Et stof gør, at proteinet nedbrydes dobbelt så hurtigt (`d_p = 0.4`). Hvor meget
   protein er der så i ligevægt? Passer det med formlen?
4. ⭐ Sæt `k_m = 0` (genet slukkes) og start i ligevægten. Hvor lang tid går der, før
   proteinet er halveret?

**Denne model siger, at der er præcis 4,0 mRNA i cellen.** Men der er ikke 4,0 mRNA — der
er 4, eller 3, eller 0. Det tager vi fat på i **notebook 2, Opgave 8**.
""")

_(11, "Et ur bygget af gener (repressilatoren)", "syntetisk biologi",
  "repressilator_ring", "Tre gener i en ring, hvor hver slukker for den næste",
  """
I 2000 gjorde to forskere, Elowitz og Leibler, noget vildt: de **byggede et ur inde i en
bakterie**. Ikke med tandhjul — med tre gener i en ring:

* protein 1 **slukker** for gen 2
* protein 2 **slukker** for gen 3
* protein 3 **slukker** for gen 1

Tænk over det: er der meget af protein 1, bliver gen 2 slukket, så protein 2 forsvinder.
Men protein 2 var det, der slukkede for gen 3 — så nu tænder gen 3. Og protein 3 slukker
for gen 1 … som var det, vi startede med. Systemet kan aldrig falde til ro. **Det svinger.**

At et protein "slukker" for et gen beskrives med en Hill-funktion:

$$\\frac{dp_1}{dt} = \\frac{\\alpha}{1 + p_3^{\\,n}} - p_1$$

Tallet $n$ siger, hvor **skarpt** der slukkes. Er $n$ stor, går genet nærmest fra tændt
til slukket som en kontakt.
""",
  "`simuler_differential` (RK4) + `plot_faseplan`.",
  ["""
# ===== Værdier du kan ændre =====
alpha  = 20.0             # hvor kraftigt et gen kører, når det IKKE er slukket
n      = 3                # hvor SKARPT genet slukkes (Hill-tallet)
start  = [1.0, 1.2, 0.8]  # start: [protein 1, protein 2, protein 3]
t_slut = 100.0            # hvor længe vi simulerer
dt     = 0.01             # tidsskridt
# ================================

def repressilator(t, p):
    p1, p2, p3 = p
    return np.array([alpha / (1 + p3**n) - p1,     # protein 3 slukker for gen 1
                     alpha / (1 + p1**n) - p2,     # protein 1 slukker for gen 2
                     alpha / (1 + p2**n) - p3])    # protein 2 slukker for gen 3

t, p = simuler_differential(repressilator, start, t_slut, dt, metode="rk4")

plot_baner(t, p, labels=["protein 1", "protein 2", "protein 3"],
           titel="Repressilatoren: et ur lavet af tre gener",
           xlabel="tid", ylabel="antal proteiner")

plot_faseplan(p[:, 0], p[:, 1], titel="Faseplan: uret kører i ring",
              xlabel="protein 1", ylabel="protein 2");
"""],
  """
1. Aflæs urets **periode**: hvor lang tid går der mellem to toppe for protein 1?
2. **Gæt først, og prøv så:** Sæt `n = 1` (genet slukkes blødt og gradvist i stedet for
   skarpt). Bliver uret hurtigere, langsommere — eller **stopper det helt?**
3. Prøv `n = 2`. Og `n = 4`. Ved hvilket `n` begynder uret at køre? **Skriv den biologiske
   pointe ned:** et gen skal kunne slukkes som en **kontakt**, ikke som en lysdæmper, for
   at uret virker.
4. Skru på `alpha` (fx 5 og 100) med `n = 3`. Hvad sker der med urets højde og periode?
5. ⭐ Din egen døgnrytme styres af et lignende gen-ur. Hvad ville der ske, hvis proteinerne
   blev nedbrudt dobbelt så hurtigt? (Prøv `- 2*p1` osv.)
""")

_(12, "Neuronen: alt eller intet", "neurovidenskab",
  "alt_eller_intet", "Et lille puf dør ud; over tærsklen kommer et fuldt spike af samme størrelse",
  """
En nervecelle har en **spænding** hen over sin membran. Andre neuroner sender strøm ind i
den. Sker der ikke nok, sker der ingenting. Men når strømmen kommer over en **tærskel**,
skyder spændingen op, laver et kort **spike**, og falder tilbage igen.

Det vigtige: et spike er **alt eller intet**. Et lille puf giver ikke et lille spike — det
giver *slet ingenting*. Og et kæmpe puf giver ikke et kæmpe spike — det giver et helt
almindeligt spike. Hjernen sender ikke sine beskeder med *størrelsen* af spikes, men med
**hvor mange** der kommer.

**FitzHugh-Nagumo-modellen** fanger det med to variable:

$$\\frac{dv}{dt} = v - \\frac{v^3}{3} - w + I \\qquad
\\frac{dw}{dt} = 0{,}08\\,(v + 0{,}7 - 0{,}8\\,w)$$

$v$ er spændingen, og $w$ er en langsom **bremse**, der trækker $v$ ned igen bagefter.
""",
  "`simuler_differential` (RK4) + `plot_faseplan`.",
  ["""
# ===== Værdier du kan ændre =====
phi          = 0.08               # hvor LANGSOM bremsen w er (prøv 0.02 i din tur)
I            = 0.0                # konstant strøm ind i neuronen
puf_vaerdier = [-1.0, -0.7, -0.5] # startspændinger vi giver neuronen
t_slut       = 100.0             # hvor længe vi simulerer
dt           = 0.02              # tidsskridt
# ================================

hvile_v, hvile_w = -1.1994, -0.6243     # der ligger neuronen og hviler, når I = 0

def lav_neuron(I):
    def f(t, y):
        v, w = y
        return np.array([v - v**3/3 - w + I,
                         phi * (v + 0.7 - 0.8*w)])
    return f

farver = ["#4C72B0", "#8172B2", "#C44E52"]
for puf, farve in zip(puf_vaerdier, farver):
    t, y = simuler_differential(lav_neuron(I), start=[puf, hvile_w],
                                t_slut=t_slut, dt=dt, metode="rk4")
    plt.plot(t, y[:, 0], color=farve, label="puf til v = %.1f" % puf)

plt.axhline(hvile_v, color="gray", ls=":", label="hvile")
plt.xlabel("tid"); plt.ylabel("spænding v")
plt.title("Alt eller intet: to puf dør ud, ét bliver til et fuldt spike")
plt.legend(); plt.grid(alpha=0.3);
""",
   ("""Puffet til $v=-0{,}7$ gør *næsten* ingenting. Puffet til $v=-0{,}5$ — kun en lille
smule større — giver et **fuldt spike**. Der er ikke noget midt imellem.

Hvad nu, hvis vi holder en konstant strøm på?""", """
# ===== Værdier du kan ændre =====
phi    = 0.08    # hvor langsom bremsen w er
I      = 0.5     # konstant strøm ind i neuronen
t_slut = 300.0   # hvor længe vi simulerer
dt     = 0.02    # tidsskridt
# ================================

hvile_v, hvile_w = -1.1994, -0.6243

def lav_neuron(I):
    def f(t, y):
        v, w = y
        return np.array([v - v**3/3 - w + I,
                         phi * (v + 0.7 - 0.8*w)])
    return f

t, y = simuler_differential(lav_neuron(I), start=[hvile_v, hvile_w],
                            t_slut=t_slut, dt=dt, metode="rk4")

plot_baner(t, y[:, 0], titel="Med konstant strøm fyrer neuronen igen og igen (I = %.2f)" % I,
           xlabel="tid", ylabel="spænding v")
plot_faseplan(y[:, 0], y[:, 1],
              titel="Faseplan: en lukket sløjfe = neuronen fyrer i takt",
              xlabel="spænding v", ylabel="bremse w");
"""),
   ("""Hvor mange spikes pr. tid får vi ved forskellige strømme? Det kaldes en **f-I-kurve**.""",
    """
# ===== Værdier du kan ændre =====
phi      = 0.08                       # hvor langsom bremsen w er
stroemme = np.linspace(0.0, 2.0, 21)  # de strømme I, vi tester
t_slut   = 400.0                      # hvor længe hver kørsel varer
dt       = 0.05                       # tidsskridt
opstart  = 100                        # spring de første tidsenheder over (indsvingning)
# ================================

hvile_v, hvile_w = -1.1994, -0.6243

def lav_neuron(I):
    def f(t, y):
        v, w = y
        return np.array([v - v**3/3 - w + I,
                         phi * (v + 0.7 - 0.8*w)])
    return f

rater = []
for I in stroemme:
    t, y = simuler_differential(lav_neuron(I), start=[hvile_v, hvile_w],
                                t_slut=t_slut, dt=dt, metode="rk4")
    v = y[:, 0]
    efter = t > opstart                          # spring opstarten over
    over = v[efter] > 1.0
    antal_spikes = int(np.sum(over[1:] & ~over[:-1]))
    rater.append(antal_spikes / (t[-1] - opstart))

plt.plot(stroemme, rater, "o-")
plt.xlabel("strøm ind i neuronen, I"); plt.ylabel("spikes pr. tidsenhed")
plt.title("f-I-kurven: hvor meget strøm skal der til, før neuronen fyrer?")
plt.grid(alpha=0.3);
""")],
  """
1. Aflæs på f-I-kurven, ved hvilken strøm neuronen **begynder** at fyre.
2. **En overraskelse:** kig på højre side af f-I-kurven. Hvad sker der, når strømmen bliver
   *rigtig* stor? Prøv `I = 2.0`. Det hedder **depolariserings-blok** — får en neuron for
   meget strøm, går den helt i stå. (Det er en del af forklaringen på, hvordan bedøvelse
   virker.)
3. Find så præcist du kan den værdi af puffet, hvor neuronen lige akkurat går fra
   "ingenting" til "fuldt spike". Prøv fx `-0.65`, `-0.60`, `-0.55`.
4. **Skriv ned:** Hvis alle spikes er lige store, hvordan kan hjernen så kende forskel på
   et svagt og et kraftigt signal?
5. ⭐ Gør bremsen langsommere: byt `0.08` ud med `0.02`. Hvad sker der med, hvor tit
   neuronen kan fyre?
""")

# ======================================================================
# DEL B — Monte Carlo og den tilfældige gang
# ======================================================================
_(13, "Beregn π ved at kaste prikker", "metode",
  "mc_pi", "Prikker kastet i et kvadrat med en indskrevet kvartcirkel",
  """
Kast tilfældige prikker i et kvadrat med side 1. En kvartcirkel med radius 1 fylder
$\\pi/4$ af kvadratet. Så **andelen** af prikker, der lander inden for cirklen, er ca.
$\\pi/4$.

Det er hele **Monte Carlo**-idéen: lav ét tilfældigt forsøg, gentag det mange tusinde
gange, og tag gennemsnittet.

**Vigtigt:** at køre den samme stokastiske simulering to gange giver næsten aldrig det
samme. Det er ikke en fejl — det er hele pointen.
""",
  "`simuler_monte_carlo(forsoeg, antal)` — du skriver bare ét forsøg.",
  ["""
# ===== Værdier du kan ændre =====
antal_kast = [10, 100, 1000, 100000]   # hvor mange prikker vi kaster i hver test
# ================================

def kast_prik():
    x, y = np.random.random(), np.random.random()
    return 4.0 if x*x + y*y < 1.0 else 0.0

for antal in antal_kast:
    estimat = simuler_monte_carlo(kast_prik, antal).mean()
    print(f"{antal:>7} kast  →  π ≈ {estimat:.4f}")
print("              sand   π =", round(np.pi, 4))
""", """
# ===== Værdier du kan ændre =====
antal = 5000    # antal kast i denne kørsel
# ================================

def kast_prik():
    x, y = np.random.random(), np.random.random()
    return 4.0 if x*x + y*y < 1.0 else 0.0

resultater = simuler_monte_carlo(kast_prik, antal)
loebende = np.cumsum(resultater) / np.arange(1, antal+1)

plt.plot(loebende, label="løbende estimat")
plt.axhline(np.pi, color="k", linestyle="--", label="sand π")
plt.xlabel("antal kast"); plt.ylabel("estimat af π")
plt.title("Estimatet falder til ro, når vi kaster mange prikker")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Kør den første celle et par gange. Svaret **ændrer sig** for de små antal — men ikke
   for de store. Hvorfor?
2. Hvor mange kast skal der til, før du får **to korrekte decimaler** af π?
3. Den typiske fejl falder som $1/\\sqrt{N}$. **Overslag:** hvis du vil have ti gange mere
   præcision, cirka hvor mange gange flere kast kræver det så?
""")

_(14, "Den tilfældige gang", "metode",
  "gang_1d", "Plat eller krone: +1 eller -1 for hvert skridt",
  """
En person starter i punkt 0 og slår plat eller krone for hvert skridt: krone → ét skridt
frem ($+1$), plat → ét skridt tilbage ($-1$). Hvor ender man typisk?

* Gennemsnittet over mange ture er **0** (lige sandsynligt frem og tilbage).
* Men den *typiske afstand* fra start vokser — bare ikke lineært. Den vokser som
  $\\sqrt{N}$, hvor $N$ er antallet af skridt.

Vi simulerer 1000 personer på én gang.
""",
  "`simuler_tilfaeldig_gang(antal_skridt, antal_baner, dim)`",
  ["""
# ===== Værdier du kan ændre =====
antal_skridt = 100    # hvor mange skridt hver gang tager
antal_baner  = 1000   # hvor mange personer/gange vi simulerer
antal_vist   = 15     # hvor mange af dem vi tegner
seed         = 1      # skift tal (eller None) for en ny tilfældig kørsel
# ================================

baner = simuler_tilfaeldig_gang(antal_skridt, antal_baner, seed=seed)
print("form (antal_baner, antal_skridt+1):", baner.shape)

skridt = np.arange(baner.shape[1])
for b in baner[:antal_vist]:
    plt.plot(skridt, b, alpha=0.5)
plt.xlabel("skridt"); plt.ylabel("position x"); plt.title(f"{antal_vist} tilfældige gange")
plt.grid(alpha=0.3);
""", """
# ===== Værdier du kan ændre =====
antal_skridt = 100    # hvor mange skridt hver gang tager
antal_baner  = 1000   # hvor mange gange vi simulerer
seed         = 1      # skift tal (eller None) for en ny tilfældig kørsel
# ================================

baner = simuler_tilfaeldig_gang(antal_skridt, antal_baner, seed=seed)
skridt = np.arange(baner.shape[1])

slut = baner[:, -1]
plot_histogram(slut, titel=f"Slutposition efter {antal_skridt} skridt",
               xlabel="position", ylabel="antal baner")
print("gennemsnit ≈", round(slut.mean(), 2),
      "   <x²> ≈", round((slut**2).mean(), 1), f" (forventet ≈ antal skridt = {antal_skridt})")

plt.figure()
msd = np.mean(baner**2, axis=0)     # gennemsnit over alle baner, for hvert skridt
plt.plot(skridt, msd, label="simuleret $\\\\langle x^2\\\\rangle$")
plt.plot(skridt, skridt, "k--", label="linjen y = antal skridt")
plt.xlabel("antal skridt"); plt.ylabel("$\\\\langle x^2 \\\\rangle$")
plt.title("Middel-kvadrat-afstanden vokser lineært med antal skridt")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Tegn fordelingen af slutpositioner. Hvad er gennemsnittet cirka, og hvorfor?
2. $\\langle x^2\\rangle$ vokser **lineært** med antal skridt. Forklar, hvorfor den
   *typiske afstand* fra start så vokser som $\\sqrt{N}$ og ikke som $N$.
3. ⭐ En partikel tager 10000 skridt på 1 nm hver. Hvor langt er den typisk fra start
   bagefter? Brug $\\sqrt{N}$-reglen — og tjek med en simulering.

Vi møder præcis samme lov igen i Opgave 19, hvor $\\langle x^2\\rangle = 2Dt$.
""")

_(15, "Find hjem fra byen — 2D mod 3D", "metode",
  "gang_2d3d", "En tilfældig gang i planen vender altid hjem; i rummet kun 34 procent af gangene",
  """
I 2D går man for hvert skridt i en tilfældig retning. En berømt sætning (Pólyas sætning)
siger, at man i 2D **altid** vender tilbage til start på et tidspunkt — men i 3D kun med
ca. $34\\,\\%$ sandsynlighed.

I rummet er der simpelthen for mange steder at fare vild.
""",
  "`simuler_tilfaeldig_gang(..., dim=2)` og `dim=3`.",
  ["""
# ===== Værdier du kan ændre =====
antal_skridt = 3000   # hvor mange skridt gåturen tager
seed         = 3      # skift tal (eller None) for en ny tilfældig kørsel
# ================================

gang = simuler_tilfaeldig_gang(antal_skridt, antal_baner=1, dim=2, seed=seed)
sti = gang[0]      # form (antal_skridt+1, 2)
plt.plot(sti[:,0], sti[:,1], lw=0.7)
plt.plot(0, 0, "go", label="start")
plt.plot(sti[-1,0], sti[-1,1], "ro", label="slut")
plt.gca().set_aspect("equal"); plt.legend()
plt.title("2D tilfældig gang (den fulde mands gåtur)"); plt.grid(alpha=0.3);
""", """
# ===== Værdier du kan ændre =====
antal_skridt = 400    # skridt pr. gåtur (jo flere, jo tættere på det sande svar)
antal_baner  = 400    # hvor mange gåture vi tester
seed         = 7      # skift tal (eller None) for en ny tilfældig kørsel
# ================================

def andel_der_vender_hjem(dim):
    baner = simuler_tilfaeldig_gang(antal_skridt, antal_baner, dim=dim, seed=seed)
    hjemme = 0
    for b in baner:
        ramte = np.all(b[1:] == 0, axis=1)   # rammer (0,...,0) efter start?
        if ramte.any():
            hjemme += 1
    return hjemme / antal_baner

print("2D: andel der vender hjem ≈", andel_der_vender_hjem(2))
print("3D: andel der vender hjem ≈", andel_der_vender_hjem(3))
print("(med uendeligt mange skridt: 2D = 100 %, 3D ≈ 34 %)")
"""],
  """
1. Kør koden. Passer tendensen — vender 2D hjem oftere end 3D?
2. **Tænk:** Hvorfor kan vi ikke bevise de præcise $34\\,\\%$ med en simulering? (Tip: hvor
   mange skridt skulle gangen tage?)
""")

_(16, "Casinoet vinder altid (gambler's ruin)", "samfund",
  "ruin_stige", "En tilfældig gang mellem to absorberende vægge: ruin ved 0 og mål ved 20",
  """
En spiller starter med 10 kr og satser 1 kr ad gangen i et fair spil (50/50). Hun stopper,
når hun enten er på 0 kr (**ruin**) eller har nået 20 kr (**mål**).

Spillerens formue er faktisk en **tilfældig gang med to vægge**. Teorien siger, at chancen
for at nå målet er $10/20 = 50\\,\\%$.

Læg mærke til strukturen — den dukker op igen i **Opgave 18** om genetisk drift. Det er
nøjagtig den samme matematik, bare med gener i stedet for kroner.
""",
  "`simuler_monte_carlo(forsoeg, antal)` — hvert forsøg er ét helt spil.",
  ["""
# ===== Værdier du kan ændre =====
startpenge = 10     # hvad spilleren starter med
maal       = 20     # spilleren stopper, når hun rammer dette (eller 0)
p_vind     = 0.5    # chance for at vinde 1 kr i hvert spil (prøv 0.49)
antal_spil = 5000   # hvor mange hele spil vi simulerer
seed       = 0      # skift tal (eller None) for en ny tilfældig kørsel
# ================================

def spil():
    penge = startpenge
    while 0 < penge < maal:
        penge += 1 if np.random.random() < p_vind else -1
    return 1.0 if penge == maal else 0.0

resultater = simuler_monte_carlo(spil, antal_spil, seed=seed)
print(f"Andel der nåede {maal} kr ≈", resultater.mean(),
      f" (teori: {startpenge/maal:.2f})")
"""],
  """
1. Kør et fair spil ($p=0{,}5$). Passer chancen for at nå 20 kr med teorien $10/20$?
2. Gør spillet en lille smule **uretfærdigt**: skift `0.5` til `0.49` i `spil()`. Hvor
   meget falder vinderchancen? Det er hele casinoets forretning.
3. **Tænk:** En skævhed på kun 1 % giver et stort fald i vinderchancen. Hvorfor?
4. ⭐ (regn) Den gennemsnitlige fejl i et Monte-Carlo-estimat med $N$ kørsler er omtrent
   $1/\\sqrt{N}$. Hvor mange kørsler skal du bruge for at kunne skelne $49\\,\\%$ fra
   $50\\,\\%$ med sikkerhed?
""")

_(17, "DNA som en tilfældig gang (bonus)", "biofysik",
  "polymer_gang", "Et polymer-molekyle tegnet som en tilfældig gang med en ende-til-ende-afstand",
  """
Et langt molekyle (fx DNA) kan ses som en **tilfældig gang i 3D**: hvert led peger i en
tilfældig retning i forhold til det forrige.

Derfor vokser afstanden fra den ene ende til den anden som $\\sqrt{N}$, hvor $N$ er antal
led — og **ikke** som $N$. Det er grunden til, at DNA'et i en celle fylder langt mindre,
end dets udstrakte længde skulle antyde.
""",
  "`simuler_tilfaeldig_gang(..., dim=3)`",
  ["""
# ===== Værdier du kan ændre =====
laengder    = [50, 100, 200, 400, 800]   # polymerlængder (antal led N) vi tester
antal_baner = 300                        # hvor mange molekyler vi midler over
# ================================

ende_til_ende = []
for N in laengder:
    polymer_baner = simuler_tilfaeldig_gang(N, antal_baner, dim=3, seed=N)
    afstande = np.sqrt(np.sum(polymer_baner[:, -1, :]**2, axis=1))
    ende_til_ende.append(afstande.mean())

plt.plot(laengder, ende_til_ende, "o-", label="simuleret")
plt.plot(laengder, np.sqrt(laengder), "k--", label="$\\\\sqrt{N}$")
plt.xlabel("antal led N"); plt.ylabel("ende-til-ende afstand")
plt.title("Polymerens størrelse vokser som √N"); plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Passer kurven med $\\sqrt{N}$?
2. **Overslag:** Et menneskeligt kromosom har ca. 100 millioner basepar. Hvis det var en
   ren tilfældig gang, hvor mange gange mindre ville det så fylde end sin udstrakte længde?
3. ⭐ I virkeligheden kan molekylet ikke skære gennem sig selv. Ville det gøre polymeren
   større eller mindre end $\\sqrt{N}$? Gæt — og forklar.
""")

_(18, "Genetisk drift: evolution uden at nogen er bedst", "populationsgenetik",
  "drift_urne", "Wright-Fisher: hver generation trækkes tilfældigt, og en variant fikseres til sidst",
  """
Alle tror, at evolution handler om, at den bedste vinder. Men en kæmpe del af evolutionen
er **ren tilfældighed**.

En population har $N$ kopier af et gen. En andel $p$ af dem er variant **A**, resten
variant **B**. De to er *lige gode* — ingen har nogen fordel overhovedet.

Hver generation dannes ved at trække $N$ forældre **tilfældigt** fra den gamle. Bare på
grund af held får A måske 52 pladser i stedet for 50. **Frekvensen vandrer tilfældigt** —
præcis som den tilfældige gang fra Opgave 14.

Og der er to steder, vandringen kan ende: ved $p = 0$ (varianten er **tabt for altid**) og
ved $p = 1$ (varianten er **fikseret**). Der er ingen vej tilbage.

Genkender du det? Det er **gambler's ruin** fra Opgave 16 — nøjagtig samme matematik.
""",
  "`simuler_wright_fisher(antal_individer, start_frekvens, generationer, antal_populationer, s)`",
  ["""
# ===== Værdier du kan ændre =====
antal_individer    = 100   # N: hvor mange genkopier i hver population
start_frekvens     = 0.5   # hvor stor en del der starter som variant A
generationer       = 200   # hvor mange generationer vi følger
antal_populationer = 30    # hvor mange parallelle populationer
seed               = 1     # skift tal (eller None) for en ny tilfældig kørsel
# ================================

res = simuler_wright_fisher(antal_individer, start_frekvens,
                            generationer, antal_populationer, seed=seed)

ax = plot_baner(res.tid, res.frekvenser,
                titel=f"{antal_populationer} populationer, der starter helt ens (N = {antal_individer})",
                xlabel="generation", ylabel="hvor stor en del har variant A")
ax.axhline(1.0, color="k", ls="--", lw=1)
ax.axhline(0.0, color="k", ls="--", lw=1)
ax.set_ylim(-0.05, 1.05)

print(f"Efter {generationer} generationer:")
print("  %.0f %% af populationerne har MISTET variant A helt" % (100*res.andel_tabt))
print("  %.0f %% har den i ALLE individer (fikseret)" % (100*res.andel_fikseret))
""",
   ("""De 30 populationer startede **fuldstændig ens**. Ingen havde en fordel. Alligevel
endte de vidt forskellige steder. Betyder populationens **størrelse** noget?""", """
# ===== Værdier du kan ændre =====
N_vaerdier         = [20, 100, 1000]  # populationsstørrelser vi sammenligner
start_frekvens     = 0.5              # hvor stor en del der starter som variant A
generationer       = 200             # hvor mange generationer vi følger
antal_populationer = 25              # parallelle populationer pr. størrelse
seed               = 2               # skift tal (eller None) for en ny kørsel
# ================================

fig, akser = plt.subplots(1, 3, figsize=(14, 4), sharey=True)

for ax, N in zip(akser, N_vaerdier):
    r = simuler_wright_fisher(N, start_frekvens, generationer, antal_populationer, seed=seed)
    for bane in r.frekvenser:
        ax.plot(r.tid, bane, lw=0.9, alpha=0.7)
    ax.set_title("N = %d" % N)
    ax.set_xlabel("generation"); ax.grid(alpha=0.3); ax.set_ylim(-0.05, 1.05)
akser[0].set_ylabel("hvor stor en del har variant A")
plt.suptitle("Små populationer mister genetisk variation LYNHURTIGT");
"""),
   ("""Er chancen for fiksering virkelig lig med startfrekvensen?""", """
# ===== Værdier du kan ændre =====
startfrekvenser    = [0.1, 0.3, 0.5, 0.8]  # startfrekvenser vi tester
antal_individer    = 50    # N
generationer       = 600   # nok til at (næsten) alle er endt i 0 eller 1
antal_populationer = 800   # mange, så andelen bliver præcis
seed               = 3     # skift tal (eller None) for en ny kørsel
# ================================

for p0 in startfrekvenser:
    r = simuler_wright_fisher(antal_individer, p0, generationer, antal_populationer, seed=seed)
    print("startfrekvens %.1f  ->  %.3f af populationerne endte med fiksering"
          % (p0, r.andel_fikseret))
"""),
   ("""Nu med **selektion**: varianten er 5 % bedre. Er det nok?""", """
# ===== Værdier du kan ændre =====
N_vaerdier         = [20, 1000]  # lille mod stor population
s                  = 0.05        # selektions-fordel for den gode variant (5 %)
start_frekvens     = 0.5         # hvor stor en del der starter som den gode variant
generationer       = 300         # hvor mange generationer vi følger
antal_populationer = 25          # parallelle populationer pr. størrelse
seed               = 4           # skift tal (eller None) for en ny kørsel
# ================================

fig, akser = plt.subplots(1, 2, figsize=(11, 4), sharey=True)

for ax, N in zip(akser, N_vaerdier):
    r = simuler_wright_fisher(N, start_frekvens, generationer, antal_populationer, s=s, seed=seed)
    for bane in r.frekvenser:
        ax.plot(r.tid, bane, lw=0.9, alpha=0.7)
    ax.set_title("N = %d   (fikseret i %.0f %% af populationerne)" % (N, 100*r.andel_fikseret))
    ax.set_xlabel("generation"); ax.grid(alpha=0.3); ax.set_ylim(-0.05, 1.05)
akser[0].set_ylabel("hvor stor en del har den GODE variant")
plt.suptitle(f"Samme fordel (s = {s}) — men kun den store population udnytter den");
""")],
  """
1. **Chancen for at en variant vinder er lig med, hvor almindelig den var i forvejen.**
   Sammenlign med gambler's ruin i Opgave 16: spilleren med 10 kr ud af 20 kr vandt 10/20
   af gangene. Er det den samme regel? Forklar hvorfor.
2. Den gode variant har 5 % fordel i **begge** populationer — alligevel går det helt
   anderledes. **Forklar med dine egne ord**, hvorfor selektion "virker" i store
   populationer, men drukner i tilfældighed i små.
3. **Gæt først:** Hvor stor skal fordelen `s` være, før selv en lille population
   (`N = 20`) pålideligt fikserer den gode variant? Prøv `s = 0.2`, `0.5`, `1.0`.
4. ⭐ Mange truede dyrearter er nede på ganske få hundrede individer. Brug det, du har set,
   til at forklare, hvorfor små bestande "mister genetisk variation" — og hvorfor det er
   farligt, selv hvis der er mad nok.
""")

# ======================================================================
# DEL C — Brownske bevægelser
# ======================================================================
_(19, "Diffusionsloven ⟨x²⟩ = 2Dt", "biofysik",
  "brownsk_spark", "En stor partikel bombarderet af vandmolekyler, som giver et tilfældigt netto-spark",
  """
I 1827 så botanikeren Robert Brown, at små pollenkorn i vand dansede tilfældigt rundt.
Forklaringen (Einstein, 1905): vandmolekylerne har varme-energi og støder hele tiden ind i
partiklen fra alle sider.

Det er i familie med den tilfældige gang fra Opgave 14 — men nu i **kontinuert tid**. Vi
simulerer den med **Euler-Maruyama**-metoden.

`D` er **diffusionskonstanten** — den måler, hvor kraftigt partiklen sparkes rundt.
Hvor langt når den typisk? Det kan vi ikke sige for én partikel. Men **gennemsnittet** af
$x^2$ over mange partikler vokser pænt lineært med tiden, med hældningen $2D$:

$$\\langle x^2 \\rangle = 2Dt$$

Bemærk: den typiske afstand $\\sqrt{\\langle x^2\\rangle}$ vokser som $\\sqrt{t}$ — ikke
lineært. Partiklen modarbejder ofte sig selv.
""",
  "`simuler_brownsk(D, start, t_slut, dt, antal_baner)`",
  ["""
# ===== Værdier du kan ændre =====
D           = 1.0    # diffusionskonstant (hvor kraftigt partiklen sparkes)
start       = 0.0    # startposition
t_slut      = 1.0    # hvor længe vi simulerer
dt          = 0.001  # tidsskridt
antal_baner = 200    # hvor mange partikler
seed        = 1      # skift tal (eller None) for en ny kørsel
# ================================

t, X = simuler_brownsk(D, start, t_slut, dt, antal_baner=antal_baner, seed=seed)
plot_baner(t, X, titel=f"{antal_baner} Brownske partikler starter i 0",
           xlabel="tid", ylabel="position");
""", """
# ===== Værdier du kan ændre =====
D           = 1.0    # diffusionskonstant
start       = 0.0    # startposition
t_slut      = 1.0    # hvor længe vi simulerer
dt          = 0.001  # tidsskridt
antal_baner = 200    # hvor mange partikler
seed        = 1      # skift tal (eller None) for en ny kørsel
# ================================

t, X = simuler_brownsk(D, start, t_slut, dt, antal_baner=antal_baner, seed=seed)

msd = np.mean(X**2, axis=0)
plt.plot(t, msd, label="simuleret $\\\\langle x^2 \\\\rangle$")
plt.plot(t, 2*D*t, "k--", label="$2Dt$")
plt.xlabel("tid"); plt.ylabel("$\\\\langle x^2 \\\\rangle$")
plt.title("Diffusion: middel-kvadrat-afstand vokser som 2Dt")
plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Simulér mange partikler og plot $\\langle x^2\\rangle$ mod tiden. **Aflæs
   diffusionskonstanten $D$ fra hældningen** og sammenlign med den, du gav ind.
2. Fordobl `D`. Bliver partiklerne dobbelt så langt væk efter 1 sekund? Gæt først —
   husk kvadratroden.
3. ⭐ Kør med `antal_baner=20` i stedet for 200. Bliver $\\langle x^2\\rangle$-kurven mere
   eller mindre pæn? Hvorfor?
""")

_(20, "Hvorfor √Δt og ikke Δt?", "metode",
  "sqrt_dt", "Uanset hvor fint tidsskridtet vælges, bliver den samlede spredning den samme",
  """
I Euler-Maruyama lægger vi for hvert skridt et tilfældigt ryk til, og det skaleres med
$\\sqrt{2D\\,\\Delta t}$ — altså **kvadratroden** af tidsskridtet, ikke $\\Delta t$ selv.

Pointen er, at det fysiske resultat ($\\langle x^2\\rangle = 2Dt$) skal være det **samme**,
uanset hvor fint vi vælger $\\Delta t$. Fysikken må ikke afhænge af, hvor omhyggeligt vi
gider regne.
""",
  "`simuler_brownsk` med tre forskellige $\\Delta t$.",
  ["""
# ===== Værdier du kan ændre =====
D           = 1.0                 # diffusionskonstant
dt_vaerdier = [0.1, 0.01, 0.001]  # de tidsskridt, vi sammenligner
start       = 0.0                 # startposition
t_slut      = 1.0                 # hvor længe vi simulerer
antal_baner = 3000                # hvor mange partikler
seed        = 2                   # skift tal (eller None) for en ny kørsel
# ================================

for dt in dt_vaerdier:
    t, X = simuler_brownsk(D, start, t_slut, dt, antal_baner=antal_baner, seed=seed)
    print(f"dt = {dt:<6} →  <x²> ved t={t_slut:.0f}  ≈ {np.mean(X[:,-1]**2):.3f}   (mål: {2*D*t_slut:.1f})")
"""],
  """
1. Kør cellen. Alle tre $\\Delta t$ lander på $2D\\cdot 1 = 2$. Forklar, hvorfor det er
   pointen med $\\sqrt{\\Delta t}$-skaleringen.
2. **Tænk:** Hvis man i stedet bare lagde $\\pm 1$ sammen (som i en almindelig tilfældig
   gang), ville $\\langle x^2\\rangle$ blive lig antal skridt $= t/\\Delta t$ — altså
   **afhænge** af $\\Delta t$. Hvorfor er det et problem for en fysisk simulering?
""")

_(21, "Diffusion som en sky, der breder sig", "biofysik",
  "diffusion_sky", "Partikelskyen breder sig som en klokkekurve, der bliver bredere med tiden",
  """
En dråbe blæk falder i et glas vand og breder sig langsomt ud. I stedet for at følge én
partikel ad gangen slipper vi nu **mange tusinde** på én gang og ser på hele skyen.

Slipper vi mange partikler i 0 og kigger på **fordelingen** til forskellige tidspunkter,
breder den sig som en klokkekurve, der bliver bredere med tiden.

Det er præcis sådan, en dråbe blæk spreder sig i vand.
""",
  "`simuler_brownsk` med mange baner + histogrammer til flere tidspunkter.",
  ["""
# ===== Værdier du kan ændre =====
D           = 1.0                   # diffusionskonstant
start       = 0.0                   # startposition
t_slut      = 2.0                   # hvor længe vi simulerer
dt          = 0.002                 # tidsskridt
antal_baner = 5000                  # hvor mange partikler
tidspunkter = [0.1, 0.5, 1.0, 2.0]  # de tidspunkter, vi tegner et snapshot af skyen
seed        = 4                     # skift tal (eller None) for en ny kørsel
# ================================

t, X = simuler_brownsk(D, start, t_slut, dt, antal_baner=antal_baner, seed=seed)
for tid in tidspunkter:
    i = np.argmin(np.abs(t - tid))
    plt.hist(X[:, i], bins=60, alpha=0.5, label=f"t = {tid}")
plt.xlabel("position"); plt.ylabel("antal partikler")
plt.title("Partikel-skyen breder sig med tiden"); plt.legend(); plt.grid(alpha=0.3);
"""],
  """
1. Beskriv, hvordan "skyen" breder sig. Bliver den dobbelt så bred på dobbelt så lang tid?
2. **En enkelt partikel opfører sig fuldstændig tilfældigt. Men 5000 af dem tilsammen
   følger en helt glat, forudsigelig klokkekurve.** Skriv med dine egne ord, hvordan det
   kan lade sig gøre.
3. ⭐ Bredden vokser som $\\sqrt{2Dt}$. Tjek det: er skyen ved $t=2$ cirka $\\sqrt{2}$ gange
   bredere end ved $t=1$?
""")

_(22, "Aktiekurser og volatilitet", "finans",
  "aktie_drift_stoej", "En aktiekurs som en drift plus en støj, der begge vokser med prisen",
  """
En aktiekurs bevæger sig som en Brownsk partikel: den driver langsomt opad i gennemsnit,
men rykker tilfældigt op og ned hele tiden. Ingen kan forudsige det næste ryk — men vi kan
simulere **mange mulige fremtider** og se på fordelingen.

`simuler_maruyama` er den generelle version: du giver en **drift** (den jævne tendens) og
en **støj** (hvor meget tilfældighed).

En aktiekurs modelleres ofte som en *geometrisk Brownsk bevægelse*, hvor både drift og støj
vokser med prisen:

$$dS = \\mu\\, S\\, dt + \\sigma\\, S\\, dW$$

* $\\mu$ er det forventede afkast (kursen vokser i gennemsnit).
* $\\sigma$ er **volatiliteten** — hvor meget den svinger, altså risikoen.
""",
  "`simuler_maruyama(drift, stoej, start, t_slut, dt, antal_baner)`",
  ["""
# ===== Værdier du kan ændre =====
mu          = 0.10   # forventet afkast pr. år (driften)
sigma       = 0.30   # volatilitet — hvor meget kursen svinger (risikoen)
start       = 100.0  # startpris (kr)
t_slut      = 5.0    # hvor mange år vi simulerer
dt          = 0.01   # tidsskridt
antal_baner = 40     # hvor mange mulige kursforløb
seed        = 5      # skift tal (eller None) for en ny kørsel
# ================================

aktie_drift = lambda t, S: mu * S
aktie_stoej = lambda t, S: sigma * S

t, S = simuler_maruyama(aktie_drift, aktie_stoej, start, t_slut, dt,
                        antal_baner=antal_baner, seed=seed)
plot_baner(t, S, titel=f"{antal_baner} mulige aktiekurser (start = {start:.0f} kr)",
           xlabel="år", ylabel="pris [kr]");
""", """
# ===== Værdier du kan ændre =====
mu          = 0.10   # forventet afkast pr. år
sigma       = 0.30   # volatilitet (risikoen)
start       = 100.0  # startpris (kr)
t_slut      = 5.0    # hvor mange år vi simulerer
dt          = 0.01   # tidsskridt
antal_baner = 4000   # mange forløb, så fordelingen bliver glat
seed        = 6      # skift tal (eller None) for en ny kørsel
# ================================

aktie_drift = lambda t, S: mu * S
aktie_stoej = lambda t, S: sigma * S

t, S = simuler_maruyama(aktie_drift, aktie_stoej, start, t_slut, dt,
                        antal_baner=antal_baner, seed=seed)
plot_histogram(S[:, -1], bins=60, titel=f"Fordeling af aktiens pris efter {t_slut:.0f} år",
               xlabel="pris [kr]", ylabel="antal udfald")
print("median-pris ≈", round(np.median(S[:,-1]), 1), "kr")
"""],
  """
1. Simulér 40 mulige kurser. Hvad betyder volatiliteten $\\sigma$ for, hvor vildt kurserne
   svinger? Sæt `sigma = 0.6` — det er præcis det, man mener med en "risikabel" aktie.
2. Tegn fordelingen af prisen efter 5 år. Hvorfor er den **skæv** (en lang hale mod høje
   priser)?
3. ⭐ Diskutér: Hvis ingen kan forudsige den næste bevægelse, hvordan kan banker så
   overhovedet bruge modellen til noget?
""")

_(23, "Ornstein-Uhlenbeck (bonus)", "metode",
  "ou_fjeder", "Driften trækker altid tilbage mod en middelværdi m",
  """
Tænk på temperaturen i et rum med en termostat: den svinger op og ned, men bliver hele
tiden trukket tilbage mod en fast værdi. Rigtig mange støjende systemer opfører sig sådan.

Temperatur, renter og mange biologiske størrelser "vakler" omkring en **ligevægt**. De
løber ikke bare væk som en almindelig Brownsk bevægelse.

Driften $-\\theta(X-m)$ peger **altid** tilbage mod $m$: er $X$ over $m$, trækker den
nedad, og er $X$ under, trækker den opad. Det er som en fjeder med støj på.
""",
  "`simuler_maruyama` med en drift, der afhænger af, hvor man er.",
  ["""
# ===== Værdier du kan ændre =====
theta       = 1.5    # hvor HÅRDT der trækkes tilbage mod ligevægten
m           = 20.0   # ligevægten (middelværdien X trækkes mod)
sigma_ou    = 2.0    # hvor meget det vakler (støjen)
start       = 30.0   # startværdi
t_slut      = 10.0   # hvor længe vi simulerer
dt          = 0.01   # tidsskridt
antal_baner = 5      # hvor mange forløb vi tegner
seed        = 8      # skift tal (eller None) for en ny kørsel
# ================================

ou_drift = lambda t, X: -theta * (X - m)
ou_stoej = lambda t, X: sigma_ou

t, X = simuler_maruyama(ou_drift, ou_stoej, start, t_slut, dt,
                        antal_baner=antal_baner, seed=seed)
plot_baner(t, X, titel=f"Ornstein-Uhlenbeck: trækkes mod m = {m:.0f}",
           xlabel="tid", ylabel="X")
plt.axhline(m, color="k", linestyle="--");
"""],
  """
1. Ændr $\\theta$ (hvor hårdt der trækkes). Hvad sker der, når $\\theta$ er stor? Og når den
   er tæt på 0?
2. Ændr $\\sigma$ (hvor meget det vakler). Hvad afgør, hvor **bredt** X svinger omkring $m$?
3. ⭐ Start i `start=20.0` (altså i ligevægten). Bliver X liggende — eller vakler den
   stadig? Hvorfor?
""")

_(24, "Hvorfor er celler små?", "biofysik",
  "celler_smaa", "Diffusionstiden vokser med kvadratet på afstanden: en bakterie tager 0,05 s, en nervetråd 1600 år",
  """
Et protein inde i en celle har hverken GPS eller motor. Det bliver konstant sparket rundt
af vandmolekyler og **diffunderer** — en tilfældig gang, præcis som i Opgave 19.

Og her kommer det afgørende: en tilfældig gang kommer **ikke** dobbelt så langt på dobbelt
så lang tid. Vend $\\langle x^2\\rangle = 2Dt$ om, og du får den **tid**, det tager at nå
afstanden $L$:

$$t \\approx \\frac{L^2}{2D}$$

Bemærk $L^2$. Bliver cellen 10 gange større, tager det **100 gange** så lang tid at komme
igennem den. Det er en brutal straf — og den har formet alt levende.

For et protein i cellevæske er $D \\approx 10\\ \\mu\\text{m}^2/\\text{s}$.
""",
  "`simuler_brownsk` + en regnestykke-tabel.",
  ["""
# ===== Værdier du kan ændre =====
D           = 10.0   # diffusionskonstant for et protein i cellevæske (µm²/s)
start       = 0.0    # startposition
t_slut      = 1.0    # hvor længe vi simulerer (s)
dt          = 0.001  # tidsskridt
antal_baner = 400    # hvor mange proteiner
seed        = 1      # skift tal (eller None) for en ny kørsel
# ================================

t, X = simuler_brownsk(D, start, t_slut, dt, antal_baner=antal_baner, seed=seed)
msd = (X**2).mean(axis=0)          # <x²> midlet over alle proteiner

plt.plot(t, msd, label="simulering")
plt.plot(t, 2*D*t, "k--", label="teorien $\\\\langle x^2\\\\rangle = 2Dt$")
plt.xlabel("tid (s)"); plt.ylabel("$\\\\langle x^2 \\\\rangle$  (µm²)")
plt.title(f"{antal_baner} proteiner, der diffunderer i cellevæske")
plt.legend(); plt.grid(alpha=0.3)

print("Efter %.0f sekund er et protein typisk %.1f µm fra sit udgangspunkt."
      % (t_slut, np.sqrt(msd[-1])))
""",
   ("""Hvor lang tid tager det at komme **tværs over**, alt efter hvor stort det er?""", """
# ===== Værdier du kan ændre =====
D           = 10.0   # diffusionskonstant (µm²/s)
navne       = ["bakterie", "gærcelle", "stor dyrecelle", "æg (frø)", "nervetråd (1 m!)"]
stoerrelser = np.array([1.0,  5.0,  20.0,  1000.0,  1_000_000.0])   # µm
# ================================

tider = stoerrelser**2 / (2*D)      # sekunder

for navn, L, tid in zip(navne, stoerrelser, tider):
    if tid < 60:            enhed = "%.2f sekunder" % tid
    elif tid < 3600:        enhed = "%.1f minutter" % (tid/60)
    elif tid < 86400*365:   enhed = "%.1f dage" % (tid/86400)
    else:                   enhed = "%.0f ÅR" % (tid/(86400*365.25))
    print("%-18s  %10.0f µm  ->  %s" % (navn, L, enhed))

plt.loglog(stoerrelser, tider, "o-")
plt.xlabel("afstand der skal krydses (µm)"); plt.ylabel("tid ved diffusion (s)")
plt.title("Dobbelt så stor = FIRE gange så lang tid")
plt.grid(alpha=0.3, which="both");
""")],
  """
1. En bakterie klarer sig fint med diffusion alene. **En nervetråd gør ikke.** Hvor mange
   år ville det tage et protein at diffundere fra din rygmarv ned til din storetå?
2. Derfor har nerveceller **motorproteiner**, der aktivt slæber last langs nervetråden med
   ca. 1 µm/s. Regn ud: hvor lang tid tager 1 meter så? (Tip:
   $10^6\\ \\mu\\text{m} \\div 1\\ \\mu\\text{m/s}$ — omregn til dage.)
3. **Skriv ned:** Brug $t = L^2/2D$ til at forklare, hvorfor der er en øvre grænse for, hvor
   stor en celle kan være — og hvorfor store organismer i stedet er lavet af *mange små*
   celler frem for få store.
4. ⭐ **Gæt først:** Du fordobler $D$ ved at varme cellen op. Bliver krydsningstiden
   halveret? Tjek med formlen.
""")

_(25, "Neuronen med støj", "neurovidenskab",
  "neuron_stoej", "Under tærsklen er neuronen tavs — men med støj fyrer den alligevel nu og da",
  """
En rigtig neuron i din hjerne sidder ikke i fred og ro. Den bliver konstant bombarderet af
tusindvis af andre neuroner, og ionkanaler åbner og lukker tilfældigt — der er **støj**
hele tiden.

Vi bruger nu den simpleste neuron-model, der findes, **integrate-and-fire**: spændingen
lækker langsomt tilbage mod hvile, strømmen skubber den op, og når den rammer tærsklen,
fyrer neuronen og nulstilles:

$$\\frac{dV}{dt} = \\frac{-(V - V_{hvile}) + R\\,I}{\\tau} \\;+\\; \\text{støj}$$

Støjen lægges til med **Euler-Maruyama** — altså skaleret med $\\sqrt{\\Delta t}$, præcis som
i Opgave 20.

Det spændende: en neuron, der får **for lidt strøm til at fyre**, er helt tavs. Men giv
den støj — og pludselig fyrer den alligevel.
""",
  "`simuler_neuron(stroem, stoej, t_slut, ...)`",
  ["""
# ===== Værdier du kan ændre =====
stroem_lav   = 0.8     # strøm under tærsklen (de to øverste neuroner)
stroem_hoej  = 1.5     # rigelig strøm (den nederste)
stoej_niveau = 0.6     # støjen på den midterste neuron
t_slut       = 600.0   # hvor længe hver neuron simuleres (ms)
seed         = 1       # skift tal (eller None) for en ny kørsel
# ================================

tavs   = simuler_neuron(stroem=stroem_lav,  stoej=0.0,          t_slut=t_slut, seed=seed)
stoej_ = simuler_neuron(stroem=stroem_lav,  stoej=stoej_niveau, t_slut=t_slut, seed=seed)
staerk = simuler_neuron(stroem=stroem_hoej, stoej=0.0,          t_slut=t_slut, seed=seed)

fig, akser = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
for ax, res, navn in zip(akser, [tavs, stoej_, staerk],
                         [f"strøm {stroem_lav}, INGEN støj — helt tavs",
                          f"strøm {stroem_lav}, MED støj — den fyrer!",
                          f"strøm {stroem_hoej}, ingen støj — regelmæssig"]):
    ax.plot(res.t, res.V, lw=0.9)
    ax.axhline(1.0, color="k", ls="--", lw=1)          # tærsklen
    for s in res.spike_tider:
        ax.plot([s, s], [1.0, 1.6], color="#C44E52", lw=1.2)
    ax.set_ylabel("spænding V")
    ax.set_title("%s   (%d spikes = %.0f Hz)" % (navn, len(res.spike_tider), res.fyringsrate))
    ax.grid(alpha=0.3)
akser[-1].set_xlabel("tid (ms)")
plt.tight_layout();
""",
   ("""Den midterste neuron får **præcis lige så lidt strøm** som den øverste. Men støjen
skubber den nu og da over tærsklen.

Lad os se på **ventetiderne** mellem spikes. Hvis fyringen er drevet af rent held, burde de
ligne ventetiderne i en Poisson-proces (notebook 2, Opgave 2).""", """
# ===== Værdier du kan ændre =====
stroem = 0.9        # strøm ind i neuronen (under tærsklen)
stoej  = 0.7        # støjniveau
t_slut = 200000.0   # LANG simulering, så vi får mange spikes at måle på (ms)
seed   = 2          # skift tal (eller None) for en ny kørsel
# ================================

lang = simuler_neuron(stroem=stroem, stoej=stoej, t_slut=t_slut, seed=seed)
ventetider = np.diff(lang.spike_tider)

plot_histogram(ventetider, bins=40,
               titel="Ventetider mellem spikes (%d spikes, %.1f Hz)"
                     % (len(lang.spike_tider), lang.fyringsrate),
               xlabel="tid mellem to spikes (ms)", ylabel="antal")
print("Gennemsnitlig ventetid: %.1f ms" % ventetider.mean())
print("Spredning:              %.1f ms" % ventetider.std())
"""),
   ("""Og nu **f-I-kurven** — med og uden støj.""", """
# ===== Værdier du kan ændre =====
stroemme     = np.linspace(0.4, 2.0, 17)  # de strømme I, vi tester
stoej_niveau = 0.5     # støjen på den "med støj"-kurve
t_slut       = 3000.0  # hvor længe hver kørsel varer (ms)
seed         = 3       # skift tal (eller None) for en ny kørsel
# ================================

uden, med = [], []
for I in stroemme:
    uden.append(simuler_neuron(stroem=I, stoej=0.0,          t_slut=t_slut, seed=seed).fyringsrate)
    med.append(simuler_neuron(stroem=I, stoej=stoej_niveau, t_slut=t_slut, seed=seed).fyringsrate)

plt.plot(stroemme, uden, "o-", label="uden støj")
plt.plot(stroemme, med, "s-", label="med støj")
plt.axvline(1.0, color="k", ls="--", label="tærsklen")
plt.xlabel("strøm I"); plt.ylabel("fyringsrate (Hz)")
plt.title("Støj gør neuronens tærskel blød i stedet for skarp")
plt.legend(); plt.grid(alpha=0.3);
""")],
  """
1. Kig på den sidste graf. **Uden** støj springer neuronen fra 0 Hz til fuld fyring ved en
   skarp tærskel. **Med** støj bliver overgangen blød. Hvilken af de to er bedst til at
   fortælle hjernen, *hvor stærk* strømmen er, når den ligger lige omkring tærsklen?
2. Hvilken form har ventetids-fordelingen? Sammenlign med Poisson-processen (notebook 2,
   Opgave 2). Prøv `stoej=1.5` — bliver den mere eller mindre "Poisson-agtig"?
3. **Gæt først:** Du skruer støjen helt op (`stoej=2.0`) med `stroem=0.9`. Fyrer neuronen
   oftere, sjældnere, eller mere uregelmæssigt? Prøv.
4. ⭐ `simuler_neuron` kan også tage en **funktion** som strøm. Prøv en, der svinger:
   ```python
   res = simuler_neuron(stroem=lambda t: 1.0 + 0.6*np.sin(2*np.pi*t/200),
                        stoej=0.3, t_slut=2000.0, seed=4)
   plot_baner(res.t, res.V, titel="Neuronen følger et svingende signal",
              xlabel="tid (ms)", ylabel="V")
   ```
   Fyrer neuronen i takt med signalet?
""")


DELE = [
    ("A. Differentialligninger — Euler, RK4 og RK45", list(range(1, 13))),
    ("B. Monte Carlo og den tilfældige gang", list(range(13, 19))),
    ("C. Brownske bevægelser — Euler-Maruyama", list(range(19, 26))),
]

INTRO = """
Det her er den **første halvdel** af værktøjskassen: alt det, der handler om at følge en
ligning skridt for skridt — og alt det, der handler om tilfældighed.

Du skal **ikke skrive simuleringerne fra bunden**. Du kalder færdige `simuler_*`-funktioner
og beskriver kun selve *systemet* som en lille funktion. Så er der masser af tid til det,
der faktisk betyder noget: at **lege med tallene** og se, hvad der sker.

Der er med vilje flere opgaver, end du kan nå. Vælg det, der fascinerer dig mest.
⭐ markerer ekstra udfordringer.

Anden halvdel — hændelser, gitre og komplekse systemer — ligger i
`02_haendelser_og_komplekse_systemer.ipynb`.
"""


def byg_den(byg):
    byg("01_ligninger_og_tilfaeldighed.ipynb",
        "01 · Ligninger og tilfældighed", INTRO, DELE, O)
