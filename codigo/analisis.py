# -*- coding: utf-8 -*-
"""
Replicación: Argentina frente a Australia, Canadá y Perú (EE.UU. como parámetro).
Contabilidad del desarrollo de Jones (2016) y Solow aumentado de Mankiw, Romer y Weil (1992).
Datos: Penn World Table 11.0 (Feenstra, Inklaar y Timmer, 2015), https://www.ggdc.net/pwt
Uso:   python codigo/analisis.py        (desde la carpeta raíz del repositorio)
Salida: resultados/figuras/*.png|pdf, resultados/tablas/*.tex y *.csv, resultados/numeros.json
"""
import json, os, numpy as np, pandas as pd, numpy.linalg as la
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(RAIZ, 'datos', 'pwt110.xlsx')
OUT = os.path.join(RAIZ, 'resultados'); FIG = os.path.join(OUT, 'figuras'); TAB = os.path.join(OUT, 'tablas')
os.makedirs(FIG, exist_ok=True); os.makedirs(TAB, exist_ok=True)

CS = ['ARG', 'AUS', 'CAN', 'PER', 'USA']
NOM = {'ARG': 'Argentina', 'AUS': 'Australia', 'CAN': 'Canadá', 'PER': 'Perú', 'USA': 'EE.UU.'}
COL = {'ARG': '#C8451C', 'AUS': '#7B3FA0', 'CAN': '#2B6C8F', 'PER': '#9A7B0A', 'USA': '#555555'}
G_DELTA = 0.05          # g + delta, como en Mankiw, Romer y Weil (1992)
ALFA = 1/3              # base, como en Jones (2016)
ALFAS = [0.25, 1/3, 0.40]
Y0, Y1 = 1960, 2019     # ventana de la regresión

d = pd.read_excel(XLSX, sheet_name='Data')
# extracto con las variables usadas (datos de replicación livianos)
VARS = ['countrycode', 'country', 'year', 'rgdpna', 'pop', 'emp', 'rnna', 'hc', 'csh_i', 'labsh']
d[VARS].to_csv(os.path.join(RAIZ, 'datos', 'pwt11_variables_usadas.csv'), index=False)

def S(c, v): return d[d.countrycode == c].set_index('year')[v]
def fmt(x, dp=2, signo=False):
    s = f'{x:+.{dp}f}' if signo else f'{x:.{dp}f}'
    return s.replace('-', '$-$').replace('.', ',')
num = {}

# ---------------- Contabilidad de Jones ----------------
y = {c: S(c, 'rgdpna') / S(c, 'emp') for c in CS}            # producto por trabajador
pc = {c: S(c, 'rgdpna') / S(c, 'pop') for c in CS}           # producto per cápita
ky = {c: S(c, 'rnna') / S(c, 'rgdpna') for c in CS}          # capital / producto
h = {c: S(c, 'hc') for c in CS}                               # capital humano por trabajador
def ptf(a, c): return y[c] / (ky[c] ** (a/(1-a)) * h[c])     # A = (Y/L) / ((K/Y)^(a/(1-a)) * H/L)
rel_pc = {c: 100 * pc[c] / pc['USA'] for c in CS}

# Figura 1 y 2
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
def fig_lineas(serie, ylab, nombre, ylim, nota, leg='upper center'):
    fig, ax = plt.subplots(figsize=(6.4, 3.9), dpi=200)
    for c in CS:
        if c != 'USA': ax.plot(serie[c].index, serie[c], color=COL[c], lw=2.4 if c in ('ARG', 'PER') else 1.8, label=NOM[c])
    ax.axhline(100, color=COL['USA'], ls='--', lw=1.2, label='EE.UU. = 100')
    ax.set_ylim(*ylim); ax.set_ylabel(ylab); ax.legend(frameon=False, ncol=3, fontsize=9, loc=leg)
    fig.text(.01, .01, nota, fontsize=7.5, color='#555'); fig.tight_layout(rect=(0, .03, 1, 1))
    fig.savefig(os.path.join(FIG, nombre + '.png')); fig.savefig(os.path.join(FIG, nombre + '.pdf')); plt.close()
fig_lineas(rel_pc, 'PBI per cápita (EE.UU. = 100)', 'fig1_pbi_relativo', (0, 132), 'Fuente: elaboración propia con PWT 11.0 (rgdpna / pop).')
ptf_rel = {c: 100 * ptf(ALFA, c) / ptf(ALFA, 'USA') for c in CS}
fig_lineas(ptf_rel, 'PTF (EE.UU. = 100)', 'fig2_ptf_relativa', (0, 185), 'Fuente: elaboración propia con PWT 11.0, α = 1/3. El nivel de 1950 de Argentina es poco creíble; importa la trayectoria.')

num['pbi_rel'] = {c: {int(t): float(rel_pc[c][t]) for t in (1950, 1960, 1980, 1990, 2001, 2002, 2019, 2023)} for c in CS}
num['min_rel'] = {c: [int(rel_pc[c].idxmin()), float(rel_pc[c].min())] for c in CS}
num['ptf_rel'] = {c: {int(t): float(ptf_rel[c][t]) for t in (1950, 1980, 2000, 2019)} for c in CS}

# Tabla 1: brecha de nivel 2019 (alfa = 1/3)
def brecha(c1, c2, a=ALFA, t=2019):
    m = a/(1-a); tot = np.log(y[c1][t]/y[c2][t]); k = m*np.log(ky[c1][t]/ky[c2][t]); hh = np.log(h[c1][t]/h[c2][t])
    A = np.log(ptf(a, c1)[t]/ptf(a, c2)[t]); return tot, k, hh, A
pares = [('ARG', 'USA'), ('ARG', 'AUS'), ('ARG', 'CAN'), ('PER', 'USA'), ('ARG', 'PER')]
filas = []
for c1, c2 in pares:
    tot, k, hh, A = brecha(c1, c2); filas.append((c1, c2, tot, k, hh, A, A/tot))
    num[f'brecha_{c1}_{c2}'] = dict(total=tot, capital=k, hc=hh, ptf=A, parte_ptf=A/tot)
with open(os.path.join(TAB, 'tab1_brecha_nivel.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrrr}\\toprule\n& Total & Capital/producto & Capital humano & PTF & Parte de la PTF \\\\\\midrule\n')
    for c1, c2, tot, k, hh, A, sh in filas:
        f.write(f'{NOM[c1]} contra {NOM[c2]} & {fmt(tot,2,True)} & {fmt(k,2,True)} & {fmt(hh,2,True)} & {fmt(A,2,True)} & {fmt(100*sh,0)}\\% \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')

# Sensibilidad a alfa (tabla A2)
sens = []
for a in ALFAS:
    fila = dict(alfa=a, mult=a/(1-a), ptf_arg_2019=100*ptf(a, 'ARG')[2019]/ptf(a, 'USA')[2019],
                parte=brecha('ARG', 'USA', a)[3]/brecha('ARG', 'USA', a)[0])
    for c in ['ARG', 'PER', 'AUS', 'CAN', 'USA']:
        fila['g_' + c] = 100*np.log(ptf(a, c)[2019]/ptf(a, c)[1950])/69
    sens.append(fila)
# alfa por país: 1 - promedio de la participación del trabajo (labsh) 1950-2019
alfa_pais = {c: 1 - S(c, 'labsh').loc[1950:2019].mean() for c in CS}
gpa = {}
for c in CS:
    a = alfa_pais[c]; A = y[c]/(ky[c]**(a/(1-a))*h[c]); gpa[c] = 100*np.log(A[2019]/A[1950])/69
num['alfa_pais'] = alfa_pais; num['g_ptf_alfa_pais'] = gpa; num['sens'] = sens
with open(os.path.join(TAB, 'tabA2_sensibilidad_alfa.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrrrrr}\\toprule\n$\\alpha$ & $\\frac{\\alpha}{1-\\alpha}$ & PTF ARG 2019 & Parte PTF & ARG & PER & AUS & CAN \\\\\\midrule\n')
    for s_ in sens:
        f.write(f"{fmt(s_['alfa'],2)} & {fmt(s_['mult'],2)} & {fmt(s_['ptf_arg_2019'],0)} & {fmt(100*s_['parte'],0)}\\% & {fmt(s_['g_ARG'],2,True)} & {fmt(s_['g_PER'],2,True)} & {fmt(s_['g_AUS'],2,True)} & {fmt(s_['g_CAN'],2,True)} \\\\\n")
    f.write(f"$\\alpha = 1-\\text{{labsh}}$ por país & -- & -- & -- & {fmt(gpa['ARG'],2,True)} & {fmt(gpa['PER'],2,True)} & {fmt(gpa['AUS'],2,True)} & {fmt(gpa['CAN'],2,True)} \\\\\n")
    f.write('\\bottomrule\\end{tabular}\n')

# Contabilidad del crecimiento por período (tabla A3), alfa = 1/3
m = ALFA/(1-ALFA); filas = []
for (p0, p1) in [(1950, 1980), (1980, 2000), (2000, 2019)]:
    for c in CS:
        n = p1-p0; A = ptf(ALFA, c)
        filas.append((p0, p1, c, 100*np.log(y[c][p1]/y[c][p0])/n, 100*m*np.log(ky[c][p1]/ky[c][p0])/n,
                      100*np.log(h[c][p1]/h[c][p0])/n, 100*np.log(A[p1]/A[p0])/n))
pd.DataFrame(filas, columns=['desde', 'hasta', 'pais', 'g_y', 'capital', 'educacion', 'PTF']).round(3).to_csv(os.path.join(TAB, 'contabilidad_crecimiento.csv'), index=False)
num['ga'] = [dict(desde=a, hasta=b, pais=c, g_y=g, capital=k, educacion=e, ptf=p) for a, b, c, g, k, e, p in filas]
with open(os.path.join(TAB, 'tabA3_contabilidad_crecimiento.tex'), 'w') as f:
    f.write('\\begin{tabular}{llrrrr}\\toprule\nPeríodo & País & $g_{Y/L}$ & Capital/producto & Capital humano & PTF \\\\\\midrule\n')
    ult = None
    for a, b, c, g, k, e, p in filas:
        if ult is not None and ult != (a, b): f.write('\\midrule\n')
        ult = (a, b)
        f.write(f'{a}--{b} & {NOM[c]} & {fmt(g,2,True)} & {fmt(k,2,True)} & {fmt(e,2,True)} & {fmt(p,2,True)} \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')

# ---------------- Regresión de Solow aumentado ----------------
def construir(y0, y1, usar_hc=True):
    filas = []
    for c, g in d.groupby('countrycode'):
        g = g.set_index('year'); p = g.loc[y0:y1]
        need = ['rgdpna', 'emp', 'pop', 'csh_i'] + (['hc'] if usar_hc else [])
        if len(p) < y1-y0+1 or p[need].isna().any().any(): continue
        yy = p.rgdpna/p.emp
        filas.append(dict(cc=c, pais=g.country.iloc[0], l0=np.log(yy.iloc[0]), g=(np.log(yy.iloc[-1])-np.log(yy.iloc[0]))/(y1-y0),
                          s=p.csh_i.mean(), n=np.log(p['pop'].iloc[-1]/p['pop'].iloc[0])/(y1-y0), hc=p.hc.mean() if usar_hc else np.nan))
    return pd.DataFrame(filas)
def mco(r, usar_hc=True):
    cols = [np.ones(len(r)), r.l0, np.log(r.s), np.log(r.n+G_DELTA)] + ([np.log(r.hc)] if usar_hc else [])
    X = np.column_stack(cols); yv = r.g.values; XtXi = la.inv(X.T@X); b = XtXi@X.T@yv; e = yv-X@b; k = X.shape[1]
    s2 = e@e/(len(yv)-k); se = np.sqrt(np.diag(s2*XtXi))
    meat = (X*e[:, None]).T@(X*e[:, None]); V = XtXi@meat@XtXi*len(yv)/(len(yv)-k); se_r = np.sqrt(np.diag(V))
    r2 = 1-e@e/((yv-yv.mean())**2).sum(); r = r.copy(); r['pred'] = X@b; r['res'] = e; r['X'] = list(X)
    return dict(b=b, se=se, se_r=se_r, r2=r2, sd=np.sqrt(s2), n=len(yv), datos=r)
R = {'A': mco(construir(1960, 2019)), 'B': mco(construir(1960, 2019, False), False), 'C': mco(construir(1985, 2019))}
RA = R['A']; r = RA['datos']; b = RA['b']
num['reg'] = dict(N=RA['n'], R2=RA['r2'], sd=RA['sd'], coef=list(b), t=list(b/RA['se']), t_robusto=list(b/RA['se_r']))
r[['cc', 'pais', 'g', 'l0', 's', 'n', 'hc', 'pred', 'res']].to_csv(os.path.join(TAB, 'regresion_90_paises.csv'), index=False)

# Tabla 2: coeficientes
nombres = ['Constante', '$\\ln y_{i,0}$ (ingreso inicial, 1960)', '$\\ln s_i$ (inversión)', '$\\ln(n_i+g+\\delta)$ (población)', '$\\ln hc_i$ (capital humano)']
with open(os.path.join(TAB, 'tab2_regresion.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrr}\\toprule\nVariable & Coeficiente & $t$ & $t$ robusto \\\\\\midrule\n')
    for i, nm in enumerate(nombres):
        f.write(f"{nm} & {fmt(b[i],4,True)} & {fmt(b[i]/RA['se'][i],1)} & {fmt(b[i]/RA['se_r'][i],1)} \\\\\n")
    f.write(f"\\midrule\n$N$ & \\multicolumn{{3}}{{r}}{{{RA['n']}}} \\\\\n$R^2$ & \\multicolumn{{3}}{{r}}{{{fmt(RA['r2'],2)}}} \\\\\nDesvío del residuo (pp por año) & \\multicolumn{{3}}{{r}}{{{fmt(100*RA['sd'],2)}}} \\\\\n\\bottomrule\\end{{tabular}}\n")
# Tabla 3: observado, predicho, brecha
with open(os.path.join(TAB, 'tab3_observado_predicho.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrrr}\\toprule\nPaís & Observado & Predicho & Brecha & $z$ & Percentil \\\\\\midrule\n')
    for c in ['ARG', 'PER', 'AUS', 'CAN', 'USA']:
        q = r[r.cc == c].iloc[0]; z = q.res/RA['sd']; pct = 100*(r.res < q.res).mean()
        num.setdefault('obs_pred', {})[c] = dict(obs=100*q.g, pred=100*q.pred, res=100*q.res, z=z, pct=pct)
        f.write(f'{NOM[c]} & {fmt(100*q.g,2)} & {fmt(100*q.pred,2)} & {fmt(100*q.res,2,True)} & {fmt(z,2)} & {fmt(pct,0)} \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')
# Figura 3
fig, ax = plt.subplots(figsize=(5.6, 4.2), dpi=200)
ax.scatter(100*r.pred, 100*r.g, s=16, color='#bbbbbb'); ax.plot([-.5, 5], [-.5, 5], color='k', ls=':', lw=1)
off = {'ARG': (-30, -14), 'AUS': (-48, 10), 'CAN': (10, -14), 'PER': (10, -3), 'USA': (10, 8)}
for c in CS:
    q = r[r.cc == c].iloc[0]; ax.scatter(100*q.pred, 100*q.g, s=75, color=COL[c], zorder=3, edgecolor='white')
    ax.annotate(NOM[c], (100*q.pred, 100*q.g), xytext=off[c], textcoords='offset points', fontsize=9, color=COL[c])
ax.set_xlabel('Crecimiento predicho (% anual por trabajador)'); ax.set_ylabel('Crecimiento observado (%)'); ax.set_xlim(-.2, 5)
fig.text(.01, .01, '1960–2019, 90 países. Fuente: elaboración propia con PWT 11.0. Línea punteada: observado = predicho.', fontsize=7.5, color='#555')
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(FIG, 'fig3_observado_vs_predicho.png')); fig.savefig(os.path.join(FIG, 'fig3_observado_vs_predicho.pdf')); plt.close()

# Contribuciones a la brecha de crecimiento (tabla A5)
def contrib(c1, c2):
    x1 = r[r.cc == c1].X.iloc[0]; x2 = r[r.cc == c2].X.iloc[0]; dd = (x1-x2)*b
    return dict(conv=100*dd[1], ahorro=100*dd[2], pob=100*dd[3], hc=100*dd[4], pred=100*dd[1:].sum(),
                obs=100*(r[r.cc == c1].g.iloc[0]-r[r.cc == c2].g.iloc[0]))
with open(os.path.join(TAB, 'tabA5_contribuciones.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrr}\\toprule\nArgentina menos: & EE.UU. & Australia & Canadá & Perú \\\\\\midrule\n')
    K = {j: contrib('ARG', j) for j in ['USA', 'AUS', 'CAN', 'PER']}; num['contrib'] = K
    for etq, k in [('Convergencia (ingreso inicial)', 'conv'), ('Ahorro', 'ahorro'), ('Población', 'pob'), ('Capital humano', 'hc'), ('Total predicho', 'pred'), ('Total observado', 'obs')]:
        if k == 'pred': f.write('\\midrule\n')
        f.write(etq + ' & ' + ' & '.join(fmt(K[j][k], 2, True) for j in ['USA', 'AUS', 'CAN', 'PER']) + ' \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')
# Datos de las variables explicativas (tabla A4)
with open(os.path.join(TAB, 'tabA4_variables_cinco.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrr}\\toprule\nPaís & $\\ln y_{1960}$ & Inversión $s$ (\\%) & Crec. población $n$ (\\%) & $hc$ medio \\\\\\midrule\n')
    for c in ['ARG', 'PER', 'AUS', 'CAN', 'USA']:
        q = r[r.cc == c].iloc[0]; f.write(f'{NOM[c]} & {fmt(q.l0,2)} & {fmt(100*q.s,1)} & {fmt(100*q.n,2)} & {fmt(q.hc,2)} \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')
# Especificaciones alternativas (tabla A6)
with open(os.path.join(TAB, 'tabA6_especificaciones.tex'), 'w') as f:
    f.write('\\begin{tabular}{lrrrr}\\toprule\n & (A) Base & (B) Sin $hc$ & (C) 1985--2019 \\\\\\midrule\n')
    etq = ['Constante', '$\\ln y_{i,0}$', '$\\ln s_i$', '$\\ln(n_i+g+\\delta)$', '$\\ln hc_i$']
    cols = {'A': [0, 1, 2, 3, 4], 'B': [0, 1, 2, 3, None], 'C': [0, 1, 2, 3, 4]}
    for i, e in enumerate(etq):
        celdas = []
        for k in 'ABC':
            j = cols[k][i]
            celdas.append('--' if j is None else f"{fmt(R[k]['b'][j],4,True)} ({fmt(R[k]['b'][j]/R[k]['se'][j],1)})")
        f.write(e + ' & ' + ' & '.join(celdas) + ' \\\\\n')
    f.write('\\midrule\n$N$ & ' + ' & '.join(str(R[k]['n']) for k in 'ABC') + ' \\\\\n')
    f.write('$R^2$ & ' + ' & '.join(fmt(R[k]['r2'], 2) for k in 'ABC') + ' \\\\\n')
    for c in ['ARG', 'PER']:
        f.write(f'Residuo {NOM[c]} (pp) [$z$] & ' + ' & '.join(
            f"{fmt(100*R[k]['datos'][R[k]['datos'].cc==c].res.iloc[0],2,True)} [{fmt(R[k]['datos'][R[k]['datos'].cc==c].res.iloc[0]/R[k]['sd'],2)}]" for k in 'ABC') + ' \\\\\n')
    f.write('\\bottomrule\\end{tabular}\n')
num['spec'] = {k: dict(N=R[k]['n'], R2=R[k]['r2'], b=list(R[k]['b']), t=list(R[k]['b']/R[k]['se'])) for k in 'ABC'}
# Lista de países de la muestra
pd.DataFrame({'codigo': r.cc, 'pais': r.pais}).to_csv(os.path.join(TAB, 'muestra_90_paises.csv'), index=False)
json.dump(num, open(os.path.join(OUT, 'numeros.json'), 'w'), ensure_ascii=False, indent=1, default=float)
print('ok', RA['n'], round(RA['r2'], 3), list(np.round(b, 4)), list(np.round(b/RA['se'], 1)), list(np.round(b/RA['se_r'], 1)))
print('alfa pais', {c: round(v, 2) for c, v in alfa_pais.items()}, {c: round(v, 2) for c, v in gpa.items()})

# Cambio de la posición relativa 1950-2019 (Argentina y Perú contra EE.UU.), alfa = 1/3
cam = {}
for c in ['ARG', 'PER']:
    t0, t1 = 1950, 2019; mm = ALFA/(1-ALFA)
    tot = np.log(y[c][t1]/y['USA'][t1]) - np.log(y[c][t0]/y['USA'][t0])
    k = mm*(np.log(ky[c][t1]/ky['USA'][t1]) - np.log(ky[c][t0]/ky['USA'][t0]))
    hh = np.log(h[c][t1]/h['USA'][t1]) - np.log(h[c][t0]/h['USA'][t0])
    A = np.log(ptf(ALFA, c)[t1]/ptf(ALFA, 'USA')[t1]) - np.log(ptf(ALFA, c)[t0]/ptf(ALFA, 'USA')[t0])
    cam[c] = dict(total=tot, capital=k, hc=hh, ptf=A)
num['cambio_1950_2019'] = cam
json.dump(num, open(os.path.join(OUT, 'numeros.json'), 'w'), ensure_ascii=False, indent=1, default=float)
print({c: {k: round(v, 2) for k, v in x.items()} for c, x in cam.items()})
# PBI per cápita relativo: valores para el texto
print({c: [round(rel_pc[c][t]) for t in (1950, 1990, 2002, 2023)] for c in CS})
print({c: (int(rel_pc[c].idxmin()), round(rel_pc[c].min())) for c in CS})
