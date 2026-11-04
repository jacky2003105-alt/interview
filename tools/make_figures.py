#!/usr/bin/env python3
"""產生面試筆記用的示意圖（SVG），輸出到 shared/fig/。內容用 {{fig:名稱}} 插入，build 時內嵌。
需要 matplotlib、numpy、scipy。數字都是教學假設，和內文例子一致。"""
from pathlib import Path
import io, re
import numpy as np
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt
from scipy.stats import norm, t as tdist, binom

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'shared' / 'fig'
OUT.mkdir(parents=True, exist_ok=True)
INK, GREEN, GOLD, RED, GREY, BLUE = '#173b3b', '#4b8770', '#98652c', '#b5543c', '#8a9a96', '#3d6f96'
LIGHT_RED, LIGHT_GREEN, LIGHT_GOLD = '#f2d6cc', '#d6e9dc', '#f1e2c8'
plt.rcParams.update({
    'font.family': ['Noto Sans CJK TC', 'Noto Sans CJK JP', 'sans-serif'],
    'svg.fonttype': 'none', 'font.size': 11, 'axes.edgecolor': GREY, 'axes.labelcolor': INK,
    'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlecolor': INK, 'text.color': INK,
    'axes.unicode_minus': False,
})

def save(fig, name):
    buf = io.StringIO()
    fig.savefig(buf, format='svg', bbox_inches='tight', pad_inches=0.08, dpi=150)
    plt.close(fig)
    s = buf.getvalue()
    s = s[s.index('<svg'):]
    s = re.sub(r'<metadata>[\s\S]*?</metadata>', '', s)
    # 固定字型堆疊，讓 Mac、Windows、PDF 都能顯示中文
    s = re.sub(r'font-family:[^;"]*', "font-family:'Noto Sans CJK TC','PingFang TC','Microsoft JhengHei',sans-serif", s)
    s = re.sub(r'(<svg[^>]*?) width="[^"]*" height="[^"]*"', r'\1', s, count=1)
    s = s.replace('<svg ', '<svg role="img" preserveAspectRatio="xMidYMid meet" ', 1)
    (OUT / f'{name}.svg').write_text(s, encoding='utf-8')
    print('fig', name, len(s)//1024, 'KB')

def payoff_ax(ax, title):
    ax.axhline(0, color=GREY, lw=0.8); ax.set_title(title, loc='left')
    ax.set_xlabel('到期股價 $S_T$'); ax.set_yticks([]); ax.set_xticks([])

# 1. 損失分配上的 VaR 與 CTE
def tail_var_cte():
    x = np.linspace(-3.5, 4, 600); y = norm.pdf(x)
    v = norm.ppf(0.95); cte = norm.pdf(v) / 0.05
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ax.plot(x, y, color=INK, lw=1.8)
    ax.fill_between(x, y, where=x <= v, color=LIGHT_GREEN, alpha=.9)
    ax.fill_between(x, y, where=x >= v, color=LIGHT_RED)
    ax.axvline(v, color=RED, lw=1.6); ax.axvline(cte, color=GOLD, lw=1.6, ls='--')
    ax.annotate('95% VaR：門檻\n「有 95% 的日子損失不超過這裡」', (v, .30), (-3.4, .33), color=RED,
                arrowprops=dict(arrowstyle='->', color=RED))
    ax.annotate('95% CTE：最差 5% 那些日子\n損失的平均，一定比 VaR 大', (cte, .06), (2.3, .22), color=GOLD,
                arrowprops=dict(arrowstyle='->', color=GOLD))
    ax.text(-0.3, .12, '正常的 95%', ha='center', color=GREEN, fontsize=12)
    ax.text(v + .25, .012, '最差的 5%', color=RED, fontsize=10)
    ax.set_xticks([0, v]); ax.set_xticklabels(['平均損失', 'VaR'])
    ax.set_yticks([]); ax.set_xlabel('損失（往右越嚴重）'); ax.set_ylabel('機率')
    save(fig, 'tail_var_cte')

# 2. 報酬與損失：壞結果在哪一邊
def return_vs_loss():
    x = np.linspace(-3.5, 3.5, 500); y = norm.pdf(x); q = norm.ppf(.05)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 2.9))
    for ax, sign, title, lab in [(axs[0], 1, '用「報酬」畫：壞結果在左尾', '取 5% 分位數'),
                                 (axs[1], -1, '用「損失＝－報酬」畫：壞結果在右尾', '取 95% 分位數')]:
        ax.plot(x, y, color=INK, lw=1.6)
        tail = (x <= q) if sign == 1 else (x >= -q)
        ax.fill_between(x, y, where=tail, color=LIGHT_RED)
        cut = q if sign == 1 else -q
        ax.axvline(cut, color=RED, lw=1.4)
        ax.text(cut + (-.15 if sign == 1 else .15), .30, lab, color=RED, ha='right' if sign == 1 else 'left')
        ax.set_title(title, loc='left'); ax.set_yticks([]); ax.set_xticks([0]); ax.set_xticklabels(['0'])
        ax.set_xlabel('報酬（往右賺越多）' if sign == 1 else '損失（往右賠越多）')
    save(fig, 'return_vs_loss')

# 3. 常態與厚尾
def normal_vs_t():
    x = np.linspace(-6, 6, 800); s = np.sqrt(2)  # t(4) 變異數 2，標準化成 1
    yn, yt = norm.pdf(x), tdist.pdf(x * s, 4) * s
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0), gridspec_kw={'width_ratios': [1.25, 1]})
    ax = axs[0]
    ax.plot(x, yn, color=BLUE, lw=1.6, label='常態'); ax.plot(x, yt, color=RED, lw=1.6, label='厚尾 t(4)，同變異數')
    ax.set_title('整體看起來差不多', loc='left'); ax.legend(frameon=False, fontsize=9, loc='upper right'); ax.set_yticks([])
    ax.set_xlabel('損失（標準化）')
    ax = axs[1]; xx = np.linspace(2, 5.5, 300)
    ax.plot(xx, norm.pdf(xx), color=BLUE, lw=1.6); ax.plot(xx, tdist.pdf(xx * s, 4) * s, color=RED, lw=1.6)
    qn, qt = norm.ppf(.995), tdist.ppf(.995, 4) / s
    ax.axvline(qn, color=BLUE, ls='--', lw=1.2); ax.axvline(qt, color=RED, ls='--', lw=1.2)
    ax.text(qn - .08, .03, f'常態 99.5%\n分位 {qn:.2f}', color=BLUE, fontsize=9, ha='right')
    ax.text(qt + .08, .03, f't(4) 99.5%\n分位 {qt:.2f}', color=RED, fontsize=9)
    ax.set_title('放大右尾：極端值多很多', loc='left'); ax.set_yticks([]); ax.set_xlabel('2 個標準差以上')
    save(fig, 'normal_vs_t')

# 4. VaR 不獎勵分散
def var_subadd():
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 2.9), sharey=True)
    data = [('只有一筆放款', ['0', '100'], [96, 4]), ('兩筆獨立放款合起來', ['0', '100', '200'], [92.16, 7.68, .16])]
    for ax, (title, labs, ps) in zip(axs, data):
        cols = [GREEN] + [RED] * (len(ps) - 1)
        ax.bar(labs, ps, color=cols, width=.55)
        for i, p in enumerate(ps): ax.text(i, p + 1.5, f'{p:g}%', ha='center', fontsize=10)
        ax.set_title(title, loc='left'); ax.set_xlabel('損失金額')
    axs[0].set_ylabel('機率 (%)')
    axs[0].text(1, 45, '虧損機率 4% < 5%\n→ 95% VaR = 0', ha='center', color=INK, fontsize=10)
    axs[1].text(1.4, 45, '至少虧一筆 7.84% > 5%\n→ 95% VaR = 100', ha='center', color=RED, fontsize=10)
    save(fig, 'var_subadd')

# 5. CTE 相同、尾巴不同
def cte_same():
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 2.8), sharey=True)
    for ax, title, labs, ps, col in [(axs[0], '方案 A：最多賠 100', ['0', '100'], [95, 5], [GREEN, RED]),
                                     (axs[1], '方案 B：有 1% 會賠 300', ['0', '50', '300'], [95, 4, 1], [GREEN, GOLD, RED])]:
        ax.bar(labs, ps, color=col, width=.55)
        for i, p in enumerate(ps): ax.text(i, p + 1.5, f'{p}%', ha='center', fontsize=10)
        ax.set_title(title, loc='left'); ax.set_xlabel('損失')
    axs[0].set_ylabel('機率 (%)')
    axs[1].text(1.6, 45, '最差 5% 平均\n=(4×50+1×300)/5\n=100，和 A 一樣', ha='center', fontsize=9.5)
    save(fig, 'cte_same')

# 6. 四種基本選擇權部位
def payoff_basic():
    S = np.linspace(60, 140, 200); K = 100; c = 8; p = 7
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 5.2))
    items = [('買進買權：看漲，最多賠權利金', np.maximum(S - K, 0) - c, GREEN),
             ('買進賣權：看跌，像買保險', np.maximum(K - S, 0) - p, GREEN),
             ('賣出買權：收權利金，大漲時賠不完', c - np.maximum(S - K, 0), RED),
             ('賣出賣權：收權利金，大跌時要補', p - np.maximum(K - S, 0), RED)]
    for ax, (title, y, col) in zip(axs.flat, items):
        payoff_ax(ax, title); ax.plot(S, y, color=col, lw=2)
        ax.axvline(K, color=GREY, ls=':', lw=1); ax.text(K + 1.5, .9, '履約價 K', fontsize=9, color=GREY, transform=ax.get_xaxis_transform())
        ax.set_ylabel('到期損益')
    fig.tight_layout(); save(fig, 'payoff_basic')

# 7. 常見組合策略
def payoff_strategies():
    S = np.linspace(60, 140, 200); S0 = 100
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 5.4))
    stock = S - S0
    pp = stock + np.maximum(95 - S, 0) - 3
    cc = stock - np.maximum(S - 105, 0) + 3
    bs = np.maximum(S - 100, 0) - np.maximum(S - 110, 0) - 4
    st = np.maximum(S - 100, 0) + np.maximum(100 - S, 0) - 15
    items = [('保護性賣權＝持股＋買賣權', pp, '跌到 95 以下不再賠：最多賠 8'),
             ('備兌買權＝持股＋賣買權', cc, '漲過 105 不再多賺：最多賺 8'),
             ('多頭價差＝買 K100 買權＋賣 K110 買權', bs, '成本低，賺賠都有上限'),
             ('跨式＝同時買買權與賣權', st, '賭「會大動」，不管方向')]
    for ax, (title, y, note) in zip(axs.flat, items):
        payoff_ax(ax, title)
        if 'straddle' not in title and '持股' in title: ax.plot(S, stock, color=GREY, ls='--', lw=1.2, label='只持有股票')
        ax.plot(S, y, color=GREEN, lw=2.2, label='策略')
        ax.text(.03, .92, note, transform=ax.transAxes, fontsize=9, color=INK, va='top')
        ax.set_ylabel('到期損益')
        if '持股' in title: ax.legend(frameon=False, fontsize=8, loc='lower right')
    fig.tight_layout(); save(fig, 'payoff_strategies')

# 8. 二項樹複製：為什麼不用上漲機率
def binomial():
    fig, ax = plt.subplots(figsize=(7.6, 3.4)); ax.axis('off'); ax.set_ylim(-.2, 1)
    def box(x, y, txt, col):
        ax.text(x, y, txt, ha='center', va='center', fontsize=10.5, color=INK,
                bbox=dict(boxstyle='round,pad=.5', fc=col, ec=GREY))
    box(.13, .5, '今天\n股價 100\n買權 = ?', LIGHT_GOLD)
    box(.52, .82, '上漲\n股價 120\n買權付 20', LIGHT_GREEN)
    box(.52, .18, '下跌\n股價 80\n買權付 0', LIGHT_RED)
    for y in (.78, .22): ax.annotate('', (.42, y), (.22, .5), arrowprops=dict(arrowstyle='->', color=GREY))
    box(.86, .82, '0.5 股 = 60\n還錢 40\n剩 20 ✔', LIGHT_GREEN)
    box(.86, .18, '0.5 股 = 40\n還錢 40\n剩 0 ✔', LIGHT_RED)
    ax.text(.86, .5, '複製組合：\n買 0.5 股、借 40\n今天成本 50−40=10', ha='center', va='center', fontsize=10, color=GREEN, fontweight='bold')
    ax.text(.5, -.12, '上漲機率是 30% 還是 90%，兩個狀態的結果都一樣 → 買權今天就值 10', fontsize=10, color=RED, ha='center')
    save(fig, 'binomial')

# 9. FIA：保費怎麼分、利息怎麼算
def fia():
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.6), gridspec_kw={'width_ratios': [.8, 1.4]})
    ax = axs[0]
    parts = [(96.15, '買債券 96.15\n一年後長回 100\n＝保本', LIGHT_GREEN), (1.0, '', LIGHT_GOLD), (2.85, '', LIGHT_RED)]
    bottom = 0
    for v, lab, col in parts:
        ax.bar([0], [v], bottom=bottom, color=col, ec='white', width=.6)
        if lab: ax.text(0, 90.5, lab, ha='center', va='center', fontsize=9.5)
        bottom += v
    ax.annotate('公司費用 1', (0.3, 96.65), (0.55, 92), fontsize=9, color=GOLD, arrowprops=dict(arrowstyle='-', color=GOLD))
    ax.annotate('選擇權預算 2.85\n→ 買指數買權', (0.3, 98.6), (0.55, 100.5), fontsize=9, color=RED, arrowprops=dict(arrowstyle='-', color=RED))
    ax.set_ylim(85, 103); ax.set_xlim(-.5, 1.6); ax.set_xticks([]); ax.set_title('保費 100 怎麼分（利率 4%）', loc='left')
    ax.set_ylabel('金額（只畫 85 以上）')
    ax = axs[1]; R = np.linspace(-20, 25, 300)
    ax.plot(R, np.maximum(R, 0), color=GREY, ls=':', lw=1.2, label='直接持有指數（下跌也賠）')
    ax.plot(R, R, color=GREY, lw=.8, alpha=.5)
    ax.plot(R, np.maximum(0, .38 * R), color=GREEN, lw=2, label='參與率 38%：漲 10% 給 3.8%')
    ax.plot(R, np.clip(R, 0, 6.6), color=RED, lw=2, label='上限 cap 6.6%：漲 10% 只給 6.6%')
    ax.axhline(0, color=INK, lw=.8); ax.axvline(0, color=INK, lw=.8)
    ax.text(-19, 1.2, '指數跌也給 0%：本金不會少', fontsize=9.5, color=INK)
    ax.set_xlabel('指數一年漲跌（%）'); ax.set_ylabel('保戶拿到的利率（%）'); ax.set_ylim(-3, 15)
    ax.legend(frameon=False, fontsize=8.5, loc='upper center', bbox_to_anchor=(.45, -.2)); ax.set_title('保戶拿到的利率', loc='left')
    fig.tight_layout(); save(fig, 'fia')

# 10. GMxB：最低保證＝帳戶＋賣權
def gmxb():
    A = np.linspace(20, 180, 300); G = 100
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.plot(A, A, color=GREY, ls='--', lw=1.3, label='沒有保證：拿到帳戶價值 A')
    ax.plot(A, np.maximum(A, G), color=GREEN, lw=2.2, label='有保證：拿到 max(A, 100)')
    ax.fill_between(A, A, np.maximum(A, G), where=A < G, color=LIGHT_RED)
    ax.text(50, 80, '這塊由保險公司補\n＝(100−A)⁺\n＝公司賣出的賣權', color=RED, fontsize=10, ha='center')
    ax.axvline(G, color=GREY, ls=':', lw=1); ax.text(G + 2, 25, '保證金額 100', color=GREY, fontsize=9)
    ax.set_xlabel('期滿時帳戶價值 A'); ax.set_ylabel('保戶拿到的錢'); ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'gmxb')

# 11. Delta 與 Gamma：直線避險 vs 彎曲的價格
def delta_gamma():
    from math import log, sqrt, exp
    def call(S, K=100, T=.25, r=.02, s=.25):
        d1 = (np.log(S / K) + (r + s * s / 2) * T) / (s * np.sqrt(T)); d2 = d1 - s * np.sqrt(T)
        return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2), norm.cdf(d1)
    S = np.linspace(75, 125, 300); C, _ = call(S); c0, d0 = call(np.array([100.]))
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.plot(S, C, color=INK, lw=2, label='買權價值（彎曲）')
    ax.plot(S, c0 + d0 * (S - 100), color=GREEN, lw=1.6, ls='--', label=f'Delta 避險只抓到的直線（斜率 {d0[0]:.2f}）')
    ax.fill_between(S, c0 + d0 * (S - 100), C, color=LIGHT_GOLD)
    ax.scatter([100], c0, color=RED, zorder=5)
    ax.text(86, 9, '彎曲和直線的差距\n＝Gamma 造成的誤差\n股價動越大，差越多', fontsize=9.5, color=GOLD, ha='center')
    ax.set_xlabel('股價'); ax.set_ylabel('買權價值'); ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'delta_gamma')

# 12. 風險彙集：保單越多，每人要的附加越少——除非風險相關
def pooling():
    n = np.logspace(2, 6.5, 200); z = norm.ppf(.995); cv = np.sqrt(.01 * .99) / .01
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for rho, col, lab in [(0, GREEN, '保戶彼此獨立'), (.0005, RED, '相關係數 0.0005（共同災害）')]:
        ax.plot(n, 100 * z * cv * np.sqrt(rho + (1 - rho) / n), color=col, lw=2, label=lab)
    ax.set_xscale('log'); ax.set_ylim(0, 120)
    ax.set_xlabel('保單張數（對數刻度）'); ax.set_ylabel('每張需要的安全附加（%）')
    ax.axhline(100 * z * cv * np.sqrt(.0005), color=RED, ls=':', lw=1)
    ax.text(3e4, 66, '降不下去的地板：共同風險', color=RED, fontsize=9.5)
    ax.text(2e5, 10, '獨立時一路往下', color=GREEN, fontsize=9.5)
    ax.legend(frameon=False, fontsize=9); save(fig, 'pooling')

# 13. Duration 缺口
def duration_gap():
    dy = np.linspace(-1, 1, 50)
    A = -100 * 8 * dy / 100; L = -95 * 12 * dy / 100
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.plot(dy, A, color=BLUE, lw=2, label='資產變動（100 億 × duration 8）')
    ax.plot(dy, L, color=GOLD, lw=2, label='負債變動（95 億 × duration 12）')
    ax.plot(dy, A - L, color=RED, lw=2.4, label='淨值變動＝資產－負債')
    ax.axhline(0, color=GREY, lw=.8); ax.axvline(0, color=GREY, lw=.8)
    ax.text(-.95, -7.5, '降息時負債漲得比資產多\n→ 淨值減少', color=RED, fontsize=9.5)
    ax.set_xlabel('利率變動（百分點）'); ax.set_ylabel('價值變動（億元）'); ax.legend(frameon=False, fontsize=9, loc='upper right')
    save(fig, 'duration_gap')

# 14. 生存曲線與延壽年金
def survival():
    B, c = .000035, 1.095; t = np.arange(0, 46); age = 65 + t
    p = np.exp(-B * c ** 65 * (c ** t - 1) / np.log(c))
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.plot(age, p, color=INK, lw=2)
    ax.fill_between(age, p, where=age <= 85, color=LIGHT_GREEN, label='65–85 歲：立即年金才付')
    ax.fill_between(age, p, where=age >= 85, color=LIGHT_RED, label='85 歲以後：延壽年金只付這段')
    ax.text(88, .5, '這段人數少，\n所以延壽年金很便宜；\n但死亡率估錯時\n影響最大', fontsize=9.5, color=RED)
    ax.set_xlabel('年齡'); ax.set_ylabel('存活比例（從 65 歲起算）'); ax.legend(frameon=False, fontsize=9, loc='lower left')
    save(fig, 'survival')

# 15. 超額賠款再保的分層
def reins_layers():
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    losses = [100, 400, 900]
    own1 = [min(L, 200) for L in losses]; re = [min(max(L - 200, 0), 500) for L in losses]; own2 = [max(L - 700, 0) for L in losses]
    x = np.arange(3)
    ax.bar(x, own1, color=LIGHT_GOLD, ec=GOLD, label='原保險人自留（前 200）')
    ax.bar(x, re, bottom=own1, color=LIGHT_GREEN, ec=GREEN, label='再保人（200 以上的 500）')
    ax.bar(x, own2, bottom=np.add(own1, re), color=LIGHT_RED, ec=RED, label='超過上限，回到原保險人')
    for i, L in enumerate(losses): ax.text(i, L + 20, f'損失 {L}\n再保賠 {re[i]}', ha='center', fontsize=9.5)
    ax.set_xticks(x); ax.set_xticklabels(['小損失', '中損失', '巨災'])
    ax.set_ylabel('萬元'); ax.set_ylim(0, 1150); ax.legend(frameon=False, fontsize=9, loc='upper left', bbox_to_anchor=(.02, 1))
    save(fig, 'reins_layers')

# 16. Copula：同樣相關係數，尾部會不會一起崩
def copula():
    rng = np.random.default_rng(7); n = 2500; rho = .5
    L = np.linalg.cholesky([[1, rho], [rho, 1]])
    z = rng.standard_normal((n, 2)) @ L.T
    ug = norm.cdf(z)
    w = rng.chisquare(4, n) / 4; zt = z / np.sqrt(w)[:, None]; ut = tdist.cdf(zt, 4)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.4), sharey=True)
    for ax, u, title in [(axs[0], ug, '常態 copula：角落很空'), (axs[1], ut, 't copula：角落常一起出事')]:
        corner = (u[:, 0] > .95) & (u[:, 1] > .95)
        ax.scatter(u[~corner, 0], u[~corner, 1], s=3, color=GREY, alpha=.5, rasterized=True)
        ax.scatter(u[corner, 0], u[corner, 1], s=9, color=RED, rasterized=True)
        ax.add_patch(plt.Rectangle((.95, .95), .05, .05, fill=False, ec=RED, lw=1.3))
        ax.set_title(title, loc='left'); ax.set_xlabel('風險 1 的百分位'); ax.text(.03, .93, f'兩者都在最差 5%：{corner.sum()} 次', fontsize=9, color=RED)
        ax.spines['top'].set_visible(True); ax.spines['right'].set_visible(True)
    axs[0].set_ylabel('風險 2 的百分位')
    fig.tight_layout(); save(fig, 'copula')

# 17. VaR 回測：例外次數的二項分配與紅綠燈
def kupiec():
    k = np.arange(0, 14); p = binom.pmf(k, 250, .01) * 100
    cols = [GREEN if i <= 4 else (GOLD if i <= 9 else RED) for i in k]
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.bar(k, p, color=cols)
    ax.annotate('觀察到 8 次：模型正確時\n出現 8 次以上的機率約 0.4%', (8, binom.pmf(8, 250, .01) * 100), (8.6, 17),
                arrowprops=dict(arrowstyle='->', color=INK), fontsize=9.5)
    ax.text(1.5, 29, '綠燈 0–4', color=GREEN); ax.text(6.2, 8, '黃燈 5–9', color=GOLD); ax.text(10.6, 3, '紅燈 10+', color=RED)
    ax.set_xlabel('250 天內損失超過 99% VaR 的天數'); ax.set_ylabel('模型正確時的機率 (%)'); ax.set_xticks(k)
    save(fig, 'kupiec')

# 18. 凹效用：確定等值與風險貼水
def utility():
    w = np.linspace(60, 440, 300); u = np.sqrt(w)
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    ax.plot(w, u, color=INK, lw=2, label='效用 u(w)=√w（凹）')
    ax.plot([100, 400], [10, 20], color=GREY, ls='--', lw=1.2, label='賭局兩端的連線')
    ax.scatter([100, 400], [10, 20], color=INK, zorder=5)
    ax.scatter([250], [15], color=RED, zorder=5); ax.scatter([250], [np.sqrt(250)], color=GREEN, zorder=5)
    ax.scatter([225], [15], color=GOLD, zorder=5)
    ax.annotate('A 賭局的期望效用 = 15', (250, 15), (300, 13.2), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.annotate('B 確定拿 250 的效用 = 15.81（比 A 高）', (250, np.sqrt(250)), (110, 18.6), fontsize=9.5, color=GREEN, arrowprops=dict(arrowstyle='->', color=GREEN))
    ax.annotate('C 確定等值 225：確定拿 225\n和參加賭局一樣滿意', (225, 15), (95, 15.6), fontsize=9.5, color=GOLD, arrowprops=dict(arrowstyle='->', color=GOLD))
    ax.plot([225, 225], [8, 15], color=GOLD, ls=':', lw=1); ax.plot([250, 250], [8, 15], color=RED, ls=':', lw=1)
    ax.annotate('', (225, 9.0), (250, 9.0), arrowprops=dict(arrowstyle='<->', color=GOLD))
    ax.text(262, 8.8, '風險貼水＝250−225＝25', fontsize=9.5, color=GOLD)
    ax.set_xticks([100, 225, 250, 400]); ax.set_xticklabels(['100', '225', '250', '400'])
    ax.set_ylim(8, 21); ax.set_xlabel('財富（賭局：各一半機率拿到 100 或 400，平均 250）'); ax.set_ylabel('效用（滿意度）')
    ax.set_title('效用 u(w)=√w：凹函數，越往右越平', loc='left'); save(fig, 'utility')

# 19. 中央極限定理：平均數的分配越來越窄
def clt():
    rng = np.random.default_rng(3)
    fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.7), sharey=False)
    for ax, n, title in [(axs[0], 1, '一張保單的理賠：極度右偏'), (axs[1], 30, '30 張平均'), (axs[2], 1000, '1,000 張平均：接近常態')]:
        x = rng.exponential(1, (20000, n)).mean(1) if n > 1 else rng.exponential(1, 20000)
        ax.hist(x, bins=40, color=LIGHT_GREEN, ec=GREEN, lw=.3, density=True)
        ax.set_title(title, loc='left', fontsize=10); ax.set_yticks([]); ax.set_xlabel('平均理賠')
        if n == 1000: ax.set_xlim(.85, 1.15)
    fig.tight_layout(); save(fig, 'clt')

# 20. 波動微笑
def smile():
    K = np.linspace(70, 130, 100); iv = 20 + 0.004 * (K - 100) ** 2 - 0.12 * (K - 100)
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ax.plot(K, iv, color=RED, lw=2, label='市場價格反推的 IV')
    ax.axhline(20, color=GREY, ls='--', lw=1.2, label='B–S 假設：每個履約價都一樣')
    ax.text(98, 24.5, '低履約價（價外賣權）特別貴：\n市場怕崩盤', fontsize=9.5, color=RED)
    ax.set_xlabel('履約價'); ax.set_ylabel('隱含波動率（%）'); ax.legend(frameon=False, fontsize=9, loc='upper right')
    save(fig, 'smile')

# 21. 利率交換：收固定、付浮動
def swap():
    fig, ax = plt.subplots(figsize=(7.6, 3.3)); ax.axis('off'); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    def box(x, y, txt, col):
        ax.text(x, y, txt, ha='center', va='center', fontsize=11, color=INK, bbox=dict(boxstyle='round,pad=.6', fc=col, ec=GREY))
    box(.16, .55, '壽險公司\n（收固定、付浮動）', LIGHT_GREEN); box(.84, .55, '銀行\n（付固定、收浮動）', LIGHT_GOLD)
    ax.annotate('', (.30, .70), (.70, .70), arrowprops=dict(arrowstyle='->', color=GREEN, lw=2))
    ax.text(.5, .78, '銀行每年付給公司：固定 3% × 名目本金（不管市場利率怎麼變）', ha='center', fontsize=10, color=GREEN)
    ax.annotate('', (.70, .40), (.30, .40), arrowprops=dict(arrowstyle='->', color=GOLD, lw=2))
    ax.text(.5, .30, '公司每年付給銀行：當時的市場利率 × 名目本金（今年 2%，明年可能 4%）', ha='center', fontsize=10, color=GOLD)
    ax.text(.5, .08, '本金不交換，只交換利息差額。對公司來說：收固定＝像持有一張固定利率長債；付浮動＝像借一筆短期浮動債，價值幾乎不受利率影響。\n合起來＝多了一張長債的利率敏感度 → 資產 duration 變長；降息時這個交換會賺錢，剛好補負債上漲。',
            ha='center', fontsize=9.3, color=INK, wrap=True)
    save(fig, 'swap')

# 22. 債券價格與殖利率：duration 與 DV01
def price_yield():
    y = np.linspace(.005, .07, 200); c = .03; T = 10
    P = lambda yy: sum(c * 100 / (1 + yy) ** t for t in range(1, T + 1)) + 100 / (1 + yy) ** T
    pr = np.array([P(v) for v in y]); y0 = .03; p0 = P(y0); h = 1e-4
    dP = (P(y0 + h) - P(y0 - h)) / (2 * h); dmod = -dP / p0
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.plot(y * 100, pr, color=INK, lw=2, label='十年期、票面 3% 債券的價格')
    ax.plot(y * 100, p0 + dP * (y - y0), color=GREEN, ls='--', lw=1.4, label=f'切線：斜率就是 duration（約 {dmod:.1f}）')
    ax.scatter([3], [p0], color=RED, zorder=5)
    ax.annotate(f'利率從 3.00% 升到 3.01%（＋1 個基點）\n價格約跌 {p0 * dmod * 1e-4:.3f} 元／每 100 元\n→ 1 億元部位約跌 {1e8 * dmod * 1e-4 / 1e4:.1f} 萬元，這就是 DV01',
                (3, p0), (3.6, 112), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.set_xlabel('殖利率（%）'); ax.set_ylabel('價格（面額 100）'); ax.legend(frameon=False, fontsize=9, loc='lower left')
    save(fig, 'price_yield')

# 23. N(d2) 與 N(d1)：履約機率 vs. 履約時拿到的股票占多少價值
def bs_nd():
    S0, K, T, r, sig = 100, 100, 1, .05, .2
    m = np.log(S0) + (r - sig ** 2 / 2) * T; sd = sig * np.sqrt(T)
    x = np.linspace(40, 220, 600)
    f = np.exp(-(np.log(x) - m) ** 2 / (2 * sd ** 2)) / (x * sd * np.sqrt(2 * np.pi))
    g = x * f; g = g / np.trapezoid(g, x)
    d1 = (np.log(S0 / K) + (r + sig ** 2 / 2) * T) / sd; d2 = d1 - sd
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.3), sharey=False)
    for ax, y, title, lab, col in [(axs[0], f, '到期股價的分配（風險中立）', f'N(d2) ≈ {norm.cdf(d2):.0%}\n＝到期股價 > K、\n會履約的機率', BLUE),
                                   (axs[1], g, '把每個股價「乘上股價」再看', f'N(d1) ≈ {norm.cdf(d1):.0%}\n＝股票的價值中，\n落在履約狀態的比例', GREEN)]:
        ax.plot(x, y, color=INK, lw=1.6)
        ax.fill_between(x, y, where=x >= K, color=LIGHT_GREEN if col == GREEN else '#d5e3ef')
        ax.axvline(K, color=RED, lw=1.4); ax.text(K + 2, y.max() * .95, '履約價 K=100', color=RED, fontsize=9)
        ax.text(150, y.max() * .45, lab, color=col, fontsize=10)
        ax.set_title(title, loc='left'); ax.set_yticks([]); ax.set_xlabel('一年後股價')
    save(fig, 'bs_nd')

# 24. 隱含波動率：從價格反推波動率
def iv_solve():
    from math import log, exp
    def c(s):
        d1 = (np.log(1) + (0.05 + s * s / 2)) / s; d2 = d1 - s
        return 100 * norm.cdf(d1) - 100 * np.exp(-.05) * norm.cdf(d2)
    sg = np.linspace(.05, .45, 200); pr = c(sg)
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.plot(sg * 100, pr, color=INK, lw=2, label='B–S 價格：放入不同波動率會得到不同價格')
    ax.axhline(12, color=RED, ls='--', lw=1.3, label='市場上看到的價格 12')
    iv = .2411
    ax.scatter([iv * 100], [12], color=RED, zorder=5)
    ax.annotate('交點：波動率要放 24.1%\n公式才會算出 12\n→ 隱含波動率 IV = 24.1%', (iv * 100, 12), (28, 6.5), fontsize=9.5, color=RED,
                arrowprops=dict(arrowstyle='->', color=RED))
    ax.set_xlabel('放進公式的波動率（%）'); ax.set_ylabel('算出來的買權價格'); ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'iv_solve')

if __name__ == '__main__':
    for f in [tail_var_cte, return_vs_loss, normal_vs_t, var_subadd, cte_same, payoff_basic, payoff_strategies, binomial,
              fia, gmxb, delta_gamma, pooling, duration_gap, survival, reins_layers, copula, kupiec, utility, clt, smile, swap, price_yield, bs_nd, iv_solve]:
        f()
