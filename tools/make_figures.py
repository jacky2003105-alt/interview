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
    'axes.unicode_minus': False, 'svg.hashsalt': 'interview-figures',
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

# 25. 平穩 vs 隨機漫步（同一組衝擊）
def ts_stationary():
    r = np.random.default_rng(3); e = r.normal(size=200)
    ar = np.zeros(200); rw = np.zeros(200)
    for t in range(1, 200):
        ar[t] = .6 * ar[t - 1] + e[t]; rw[t] = rw[t - 1] + e[t]
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1), sharey=True)
    axs[0].plot(ar, color=GREEN, lw=1.2); axs[0].axhline(0, color=INK, lw=1, ls='--')
    axs[0].set_title('平穩：今天＝0.6×昨天＋新衝擊', loc='left')
    axs[0].text(5, 11, '偏離後總會被拉回平均（虛線）\n例：每月理賠率和正常水準的差距', fontsize=9.5, color=GREEN)
    axs[1].plot(rw, color=RED, lw=1.2); axs[1].axhline(0, color=INK, lw=1, ls='--')
    axs[1].set_title('隨機漫步：今天＝昨天＋新衝擊', loc='left')
    axs[1].text(5, 11, '沒有平均可以回去，走到哪算哪\n例：股價、利率水準', fontsize=9.5, color=RED)
    for ax in axs: ax.set_xlabel('時間（期）'); ax.set_ylim(-14, 15)
    save(fig, 'ts_stationary')

# 26. 一次衝擊會留多久
def shock_decay():
    h = np.arange(0, 16)
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    for phi, col, lab in [(.5, GREEN, '每期保留 50%：3 期後只剩 1/8'), (.9, GOLD, '每期保留 90%：10 期後還剩 35%'), (1, RED, '每期保留 100%（單根）：永遠不消失')]:
        ax.plot(h, phi ** h, marker='o', ms=3.5, color=col, lw=1.6, label=lab)
    ax.set_xlabel('衝擊發生後經過幾期'); ax.set_ylabel('衝擊還剩多少'); ax.set_ylim(0, 1.12)
    ax.legend(frameon=False, fontsize=9.5, loc='center right')
    save(fig, 'shock_decay')

# 27. 虛假回歸
def spurious():
    r = np.random.default_rng(10)
    a = np.cumsum(r.normal(size=120)); b = np.cumsum(r.normal(size=120))
    R2 = np.corrcoef(a, b)[0, 1] ** 2; d2 = np.corrcoef(np.diff(a), np.diff(b))[0, 1] ** 2
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1))
    axs[0].plot(a, color=BLUE, lw=1.4, label='數列甲（亂走）'); axs[0].plot(b, color=GOLD, lw=1.4, label='數列乙（另外亂走）')
    axs[0].set_title('兩條各自產生、毫無關係的隨機漫步', loc='left'); axs[0].legend(frameon=False, fontsize=9); axs[0].set_xlabel('時間')
    axs[1].scatter(a, b, s=8, color=INK, alpha=.6)
    k, c = np.polyfit(a, b, 1); xx = np.linspace(a.min(), a.max(), 10); axs[1].plot(xx, k * xx + c, color=RED, lw=1.6)
    axs[1].set_title('直接回歸：看起來關係很強', loc='left'); axs[1].set_xlabel('甲'); axs[1].set_ylabel('乙', rotation=0, labelpad=10)
    axs[1].text(.04, .80, f'R² ≈ {R2:.2f}（假的）\n改用每期變動量回歸：R² ≈ {d2:.2f}', transform=axs[1].transAxes, fontsize=9.5, color=RED)
    save(fig, 'spurious')

# 28. ACF / PACF 判斷表
def acf_pacf():
    L = np.arange(1, 9); phi, th = .7, .6
    ar_acf = phi ** L; ar_pacf = np.r_[phi, np.zeros(7)]
    ma_acf = np.r_[th / (1 + th ** 2), np.zeros(7)]
    ma_pacf = np.array([-(-th) ** k * (1 - th ** 2) / (1 - th ** (2 * (k + 1))) for k in L])
    fig, axs = plt.subplots(2, 2, figsize=(7.8, 4.6), sharey=True)
    data = [(ar_acf, 'AR(1) 的 ACF：慢慢變小', GREEN), (ar_pacf, 'AR(1) 的 PACF：第 1 期後歸零', GREEN),
            (ma_acf, 'MA(1) 的 ACF：第 1 期後歸零', BLUE), (ma_pacf, 'MA(1) 的 PACF：慢慢變小', BLUE)]
    for ax, (y, t, c) in zip(axs.flat, data):
        ax.bar(L, y, color=c, width=.5); ax.axhline(0, color=GREY, lw=.8); ax.set_title(t, loc='left', fontsize=10.5)
        ax.set_xticks(L); ax.set_ylim(-.35, .8)
    axs[1, 0].set_xlabel('和幾期前比（落後期）'); axs[1, 1].set_xlabel('和幾期前比（落後期）')
    axs[0, 0].set_ylabel('相關係數'); axs[1, 0].set_ylabel('相關係數')
    fig.tight_layout()
    save(fig, 'acf_pacf')

# 29. 帶趨勢的隨機漫步：預測區間越來越寬（死亡率指數）
def rw_drift_fan():
    r = np.random.default_rng(7); n = 40
    k = np.cumsum(-1.5 + 1.2 * r.normal(size=n)) + 20
    h = np.arange(1, 31); mean = k[-1] - 1.5 * h; sd = 1.2 * np.sqrt(h)
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    x0 = np.arange(n); ax.plot(x0, k, color=INK, lw=1.6, label='過去 40 年的死亡率指數')
    xf = n - 1 + h
    ax.fill_between(xf, mean - 1.96 * sd, mean + 1.96 * sd, color=LIGHT_GOLD, label='95% 預測區間')
    ax.plot(xf, mean, color=GOLD, lw=1.6, ls='--', label='預測：每年平均下降 1.5')
    ax.annotate('越遠越寬：25 年後的\n不確定是 1 年後的 5 倍', (n - 1 + 25, mean[24] - 1.96 * sd[24]), (12, -105), fontsize=9.5, color=GOLD,
                arrowprops=dict(arrowstyle='->', color=GOLD))
    ax.set_xlabel('年'); ax.set_ylabel('死亡率指數 k（越低越長壽）'); ax.legend(frameon=False, fontsize=9, loc='upper right')
    save(fig, 'rw_drift_fan')

# 30. 共整合：現貨與期貨
def coint():
    r = np.random.default_rng(5); n = 200
    spot = 100 + np.cumsum(r.normal(size=n)); gap = np.zeros(n)
    for t in range(1, n): gap[t] = .7 * gap[t - 1] + .8 * r.normal()
    fut = spot + 1 + gap
    fig, axs = plt.subplots(2, 1, figsize=(7.4, 4.2), sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1]))
    axs[0].plot(spot, color=BLUE, lw=1.3, label='現貨（亂走）'); axs[0].plot(fut, color=GOLD, lw=1.3, label='期貨（也亂走）')
    axs[0].set_title('各自都是隨機漫步，但兩條線綁在一起', loc='left'); axs[0].legend(frameon=False, fontsize=9)
    axs[1].plot(fut - spot, color=GREEN, lw=1.2); axs[1].axhline(1, color=INK, ls='--', lw=1)
    axs[1].set_title('兩者的差距（價差）是平穩的：偏離後會被套利拉回', loc='left', fontsize=10.5); axs[1].set_xlabel('時間')
    fig.tight_layout()
    save(fig, 'coint')

# 31. 波動群聚與 GARCH
def garch_cluster():
    r = np.random.default_rng(11); n = 750; w, a, b = .05, .1, .85
    h = np.ones(n); e = np.zeros(n)
    for t in range(1, n):
        h[t] = w + a * e[t - 1] ** 2 + b * h[t - 1]; e[t] = np.sqrt(h[t]) * r.normal()
    fig, ax = plt.subplots(figsize=(7.8, 3.2))
    ax.plot(e, color=GREY, lw=.7, label='每日報酬（%，模擬）')
    ax.plot(2 * np.sqrt(h), color=RED, lw=1.3, label='GARCH 預測的 ±2 倍波動')
    ax.plot(-2 * np.sqrt(h), color=RED, lw=1.3)
    ax.set_xlabel('交易日'); ax.set_ylabel('報酬（%）'); ax.legend(frameon=False, fontsize=9, loc='lower left', ncol=2)
    i = int(np.argmax(h)); j = int(np.argmin(h[100:]) + 100)
    ax.annotate('大波動之後常接大波動\n紅線跟著變寬', (i, 2 * np.sqrt(h[i])), (i - 330 if i > 400 else i + 60, 2 * np.sqrt(h[i]) + .5), fontsize=9.5, color=RED,
                arrowprops=dict(arrowstyle='->', color=RED))
    ax.set_ylim(-3.4 * np.sqrt(h.max()), 3.4 * np.sqrt(h.max()))
    save(fig, 'garch_cluster')

# 32. 往前走的驗證（walk-forward）
def walk_forward():
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    yrs = list(range(2016, 2026))
    for row, last in enumerate([2019, 2020, 2021, 2022]):
        y = 3 - row
        for yr in yrs:
            if yr <= last: c = LIGHT_GREEN
            elif yr == last + 1: c = GOLD
            else: c = '#eeeeee'
            ax.add_patch(plt.Rectangle((yr - 2016, y), .92, .7, color=c))
        ax.text(-0.2, y + .35, f'第 {row + 1} 輪', ha='right', va='center', fontsize=9.5)
    y = -1.2
    rr = np.random.default_rng(2); test = set(rr.choice(10, 3, replace=False))
    for i in range(10):
        ax.add_patch(plt.Rectangle((i, y), .92, .7, color=RED if i in test else LIGHT_GREEN))
    ax.text(-0.2, y + .35, '錯誤做法', ha='right', va='center', fontsize=9.5, color=RED)
    ax.text(10.1, y + .35, '隨機抽測試年：\n用未來預測過去', va='center', fontsize=9, color=RED)
    ax.text(10.1, 2.4, '綠：訓練\n金：預測這一年\n灰：還沒發生', va='center', fontsize=9)
    ax.set_xlim(-1.6, 12.6); ax.set_ylim(-1.5, 4)
    ax.set_xticks([i + .46 for i in range(10)]); ax.set_xticklabels([str(y)[2:] for y in yrs]); ax.set_xlabel('年（20xx）')
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    save(fig, 'walk_forward')

# 33. Logistic 的 S 形
def logit():
    x = np.linspace(-2, 6, 300); p = 1 / (1 + np.exp(-(-3 + .8 * x)))
    lin = .047 + .055 * x
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.plot(x, p * 100, color=GREEN, lw=2, label='Logistic：機率永遠在 0%～100%')
    ax.plot(x, lin * 100, color=RED, lw=1.4, ls='--', label='一般直線回歸：可能低於 0%')
    for g in [0, 1, 3]:
        pv = 1 / (1 + np.exp(-(-3 + .8 * g))); ax.scatter([g], [pv * 100], color=GREEN, zorder=5)
        ax.text(g + .1, pv * 100 - 7, f'{pv:.0%}', color=GREEN, fontsize=9.5)
    ax.axhline(0, color=GREY, lw=.8); ax.axhline(100, color=GREY, lw=.8, ls=':')
    ax.set_xlabel('市場利率比保單利率高幾個百分點'); ax.set_ylabel('解約機率（%）'); ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'logit')

# 34. 殖利率曲線的三種動法
def yield_pca():
    m = np.array([1, 2, 3, 5, 7, 10, 15, 20, 30]); base = 1.5 + 1.6 * (1 - np.exp(-m / 6))
    shapes = [('第一主成分：水準\n整條一起上下移', np.full_like(m, .5, dtype=float)),
              ('第二主成分：斜率\n短端、長端反向動', -.35 + .7 * (m - 1) / 29),
              ('第三主成分：曲度\n中間和兩端反向動', .45 * np.exp(-((np.log(m) - np.log(5)) ** 2) / .5) - .2)]
    fig, axs = plt.subplots(2, 3, figsize=(8.2, 4.6), sharey='row', gridspec_kw=dict(height_ratios=[1.5, 1]))
    for k, (t, d) in enumerate(shapes):
        ax = axs[0, k]
        ax.plot(m, base, color=GREY, lw=1.5, label='原本')
        ax.plot(m, base + d, color=BLUE, lw=1.8, label='變動後')
        ax.set_title(t, loc='left', fontsize=10); ax.set_xticks([1, 10, 20, 30])
        b = axs[1, k]; b.bar(range(len(m)), d, color=[GREEN if v >= 0 else RED for v in d], width=.6); b.axhline(0, color=GREY, lw=.8)
        b.set_xticks(range(len(m))); b.set_xticklabels([str(v) for v in m], fontsize=8); b.set_xlabel('期限（年）')
    axs[0, 0].set_ylabel('殖利率（%）'); axs[1, 0].set_ylabel('各期限變多少')
    axs[0, 0].legend(frameon=False, fontsize=8.5, loc='lower right')
    fig.tight_layout()
    save(fig, 'yield_pca')

# 35. 異質變異與自我相關
def hetero_auto():
    r = np.random.default_rng(4)
    x = r.uniform(10, 200, 220); y = .6 * x + r.normal(size=220) * (.18 * x)
    e = np.zeros(60)
    for t in range(1, 60): e[t] = .8 * e[t - 1] + r.normal()
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1))
    axs[0].scatter(x, y, s=7, color=INK, alpha=.55); axs[0].plot([10, 200], [6, 120], color=RED, lw=1.5)
    axs[0].set_title('異質變異：保額越高，理賠差距越大', loc='left', fontsize=10.5)
    axs[0].set_xlabel('保額（萬）'); axs[0].set_ylabel('理賠（萬）')
    axs[0].text(15, 150, '散開成喇叭形', color=RED, fontsize=9.5)
    c = [GREEN if v >= 0 else RED for v in e]
    axs[1].bar(range(60), e, color=c, width=.8); axs[1].axhline(0, color=GREY, lw=.8)
    axs[1].set_title('自我相關：誤差一段正、一段負', loc='left', fontsize=10.5); axs[1].set_xlabel('時間（月）'); axs[1].set_ylabel('殘差')
    save(fig, 'hetero_auto')

# 36. OLS：殘差與極端值
def ols_fit():
    age = np.array([25, 30, 34, 38, 42, 47, 51, 55, 60, 64]); cl = np.array([1.2, 1.5, 1.4, 2.0, 2.1, 2.6, 2.4, 3.1, 3.3, 3.6])
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    k, c = np.polyfit(age, cl, 1); xx = np.array([22, 67])
    ax = axs[0]; ax.scatter(age, cl, color=INK, zorder=3)
    for a, y in zip(age, cl): ax.plot([a, a], [y, k * a + c], color=RED, lw=1)
    ax.plot(xx, k * xx + c, color=GREEN, lw=2)
    ax.set_title('OLS：讓紅色線段的平方加總最小', loc='left', fontsize=10.5); ax.set_xlabel('保戶年齡'); ax.set_ylabel('年理賠（萬）')
    cl2 = cl.copy(); cl2[1] = 9.0; k2, c2 = np.polyfit(age, cl2, 1)
    ax = axs[1]; ax.scatter(age, cl2, color=INK, zorder=3); ax.scatter([age[1]], [cl2[1]], color=RED, s=60, zorder=4)
    ax.plot(xx, k * xx + c, color=GREEN, lw=1.5, ls='--', label='原本的線')
    ax.plot(xx, k2 * xx + c2, color=RED, lw=2, label='多一筆大額理賠後')
    ax.annotate('一位 30 歲保戶\n理賠 9 萬', (age[1], cl2[1]), (40, 8), fontsize=9.5, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.set_title('一筆極端值就能把線拉歪', loc='left', fontsize=10.5); ax.set_xlabel('保戶年齡'); ax.legend(frameon=False, fontsize=9, loc='center right')
    save(fig, 'ols_fit')

# 37. p 值是什麼
def pvalue():
    x = np.linspace(-4, 4, 500); y = norm.pdf(x); t0 = 2.1
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    ax.plot(x, y, color=INK, lw=1.8)
    ax.fill_between(x, y, where=x >= t0, color=LIGHT_RED); ax.fill_between(x, y, where=x <= -t0, color=LIGHT_RED)
    ax.axvline(t0, color=RED, lw=1.4)
    ax.annotate(f'你算出的 t 值 = {t0}', (t0, .25), (2.3, .3), color=RED, fontsize=9.5, arrowprops=dict(arrowstyle='->', color=RED))
    ax.text(2.6, .06, f'兩邊紅色面積合計\n≈ {2 * (1 - norm.cdf(t0)):.1%}＝p 值', color=RED, fontsize=9.5)
    ax.text(-3.9, .33, '假設「其實沒有效果」時，\nt 值會落在哪裡的分配', fontsize=9.5)
    ax.set_yticks([]); ax.set_xlabel('t 值')
    save(fig, 'pvalue')

# 38. 工具變數的因果圖
def iv_dag():
    fig, ax = plt.subplots(figsize=(7.4, 2.8)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 4)
    box = dict(boxstyle='round,pad=.5', fc='#ffffff', ec=INK, lw=1.3)
    ax.text(1, 1.2, '工具 Z\n（離家距離）', ha='center', va='center', bbox=box, fontsize=10)
    ax.text(5, 1.2, '解釋變數 X\n（教育年數）', ha='center', va='center', bbox=box, fontsize=10)
    ax.text(9, 1.2, '結果 Y\n（薪水）', ha='center', va='center', bbox=dict(boxstyle='round,pad=.5', fc='#ffffff', ec=INK, lw=1.3), fontsize=10)
    ax.text(7, 3.4, '看不到的 U（能力）', ha='center', va='center', bbox=dict(boxstyle='round,pad=.5', fc=LIGHT_RED, ec=RED, lw=1.3), fontsize=10, color=RED)
    kw = dict(arrowstyle='-|>', color=INK, lw=1.6, mutation_scale=14)
    ax.annotate('', (3.7, 1.2), (2.3, 1.2), arrowprops=kw); ax.annotate('', (7.9, 1.2), (6.3, 1.2), arrowprops=kw)
    kr = dict(arrowstyle='-|>', color=RED, lw=1.4, mutation_scale=14, ls='--')
    ax.annotate('', (5.3, 1.75), (6.6, 3.0), arrowprops=kr); ax.annotate('', (8.7, 1.75), (7.4, 3.0), arrowprops=kr)
    ax.text(3, 1.5, '① 帶得動 X', ha='center', fontsize=9, color=GREEN)
    ax.text(5, 0.2, '② Z 只透過 X 影響 Y，和 U 無關', ha='center', fontsize=9, color=GREEN)
    ax.text(5.5, 2.6, 'U 同時影響 X 和 Y：\n直接回歸會混在一起', fontsize=9, color=RED, ha='right')
    save(fig, 'iv_dag')

# 39. Chow 檢定
def chow():
    r = np.random.default_rng(8)
    x1 = np.linspace(0, 1, 40); y1 = .5 + .4 * x1 + r.normal(scale=.12, size=40)
    x2 = np.linspace(1, 2, 40); y2 = -.3 + 1.2 * x2 + r.normal(scale=.12, size=40)
    X = np.r_[x1, x2]; Y = np.r_[y1, y2]
    fig, ax = plt.subplots(figsize=(7.4, 3.1))
    ax.scatter(x1, y1, s=10, color=BLUE, label='2022 年以前'); ax.scatter(x2, y2, s=10, color=GOLD, label='2022 年以後')
    k, c = np.polyfit(X, Y, 1); ax.plot([0, 2], [c, 2 * k + c], color=GREY, lw=1.6, ls='--', label='受限：兩段共用一條線')
    for xs, ys, col in [(x1, y1, BLUE), (x2, y2, GOLD)]:
        kk, cc = np.polyfit(xs, ys, 1); ax.plot([xs[0], xs[-1]], [kk * xs[0] + cc, kk * xs[-1] + cc], color=col, lw=2)
    ax.axvline(1, color=RED, lw=1, ls=':'); ax.text(1.02, .35, '事先指定的斷點', color=RED, fontsize=9)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel('時間'); ax.set_ylabel('被解釋變數 Y')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'chow')

# 40. 南山人壽 IFRS 17 轉換：淨值怎麼變（依報導數字推算）
def nanshan_bridge():
    steps = [('轉換前淨值', 3571, 'base'), ('高利率舊保單\n負債改按現時利率', -691, 'd'), ('金融資產\n重新指定', 54, 'd'),
             ('轉換後\n帳面淨值', 2934, 'base'), ('加回稅後 CSM\n（3,748×80%）', 2998, 'd'), ('調整後淨值', 5932, 'base')]
    fig, ax = plt.subplots(figsize=(8, 3.4)); run = 0
    for i, (lab, v, kind) in enumerate(steps):
        if kind == 'base':
            ax.bar(i, v, color=INK if i < 5 else GREEN, width=.6); run = v; ax.text(i, v + 80, f'{v:,}', ha='center', fontsize=10)
        else:
            lo = run if v > 0 else run + v
            ax.bar(i, abs(v), bottom=lo, color=GREEN if v > 0 else RED, width=.6)
            ax.text(i, run + max(v, 0) + 80, f'{v:+,}', ha='center', fontsize=10, color=GREEN if v > 0 else RED); run += v
    ax.set_xticks(range(len(steps))); ax.set_xticklabels([s_[0] for s_ in steps], fontsize=9)
    ax.set_ylabel('億元'); ax.set_ylim(0, 6700)
    ax.set_title('南山人壽 2026 年接軌 IFRS 17：帳面淨值變少，但加回未來利潤後變多', loc='left', fontsize=10.5)
    save(fig, 'nanshan_bridge')

# 41. 合併與資本適足率（示意）
def merger_capital():
    labs = ['甲公司\n（體質好）', '乙公司\n（高利率舊保單多）', '直接相加', '合併後\n風險分散', '再增資 200']
    cap = [300, 770, 1070, 1070, 1270]; req = [200, 1000, 1200, 1080, 1080]
    ratio = [c / r for c, r in zip(cap, req)]
    fig, ax = plt.subplots(figsize=(7.8, 3.2))
    cols = [GREEN if r >= 1 else RED for r in ratio]
    ax.bar(range(5), [r * 100 for r in ratio], color=cols, width=.55)
    for i, r in enumerate(ratio): ax.text(i, r * 100 + 3, f'{r:.0%}', ha='center', fontsize=10)
    ax.axhline(100, color=INK, ls='--', lw=1); ax.text(-.45, 103, '門檻 100%', fontsize=9, ha='left')
    ax.set_xticks(range(5)); ax.set_xticklabels(labs, fontsize=9); ax.set_ylabel('資本適足率（%）'); ax.set_ylim(0, 170)
    ax.set_title('示意：弱的併入強的，再加上分散與增資，比率才回到門檻以上', loc='left', fontsize=10.5)
    save(fig, 'merger_capital')

# 42. 防疫保單 vs 車體險
def covid_vs_auto():
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.3))
    q = np.linspace(0, 0.05, 200); ax = axs[0]
    ax.plot(q * 100, q * 100000, color=RED, lw=2, label='每張預期理賠＝出險率×10 萬')
    ax.axhline(500, color=GREEN, lw=1.6, ls='--', label='每張保費 500 元')
    ax.scatter([0.5], [500], color=INK, zorder=5)
    ax.annotate('出險率 0.5% 就打平\n（還沒算費用）', (0.5, 500), (2.2, 900), fontsize=9.5, arrowprops=dict(arrowstyle='->', color=INK))
    ax.set_xlabel('出險率（%）'); ax.set_ylabel('元'); ax.set_title('保費 500 元、隔離賠 10 萬', loc='left', fontsize=10.5)
    ax.legend(frameon=False, fontsize=8.5, loc='upper left')
    m = np.arange(24); r = np.random.default_rng(6)
    car = 100 + r.normal(scale=6, size=24)
    cov = np.r_[np.full(15, 2.0), [20, 180, 420, 600, 520, 380, 260, 160, 90]]
    ax = axs[1]; ax.plot(m, car, color=BLUE, lw=1.8, label='車體險：每月理賠相對穩定')
    ax.plot(m, cov, color=RED, lw=1.8, label='防疫保單：平常幾乎不賠，\n疫情爆發時同時暴增')
    ax.set_xticks([0, 12, 23]); ax.set_xticklabels(['2021/1', '2022/1', '2022/12'])
    ax.set_yticks([]); ax.set_ylabel('每月理賠（示意）'); ax.set_title('理賠隨時間的樣子（示意）', loc='left', fontsize=10.5)
    ax.legend(frameon=False, fontsize=8.5, loc='upper left')
    save(fig, 'covid_vs_auto')

# 43. AC 債券匯差攤銷與四桶金
def fx_buckets():
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(width_ratios=[1.1, 1]))
    ax = axs[0]; yrs = np.arange(1, 11)
    ax.bar(yrs - .2, np.r_[30, np.zeros(9)], width=.4, color=GOLD, label='舊做法：今年一次認列 30 億')
    ax.bar(yrs + .2, np.full(10, 3), width=.4, color=GREEN, label='新制：分剩餘 10 年，每年約 3 億')
    ax.set_xticks(yrs); ax.set_xlabel('第幾年'); ax.set_ylabel('認列的匯兌利益（億）')
    ax.set_title('同一筆匯差，認列的時間不同（示意）', loc='left', fontsize=10.5); ax.legend(frameon=False, fontsize=8.5)
    ax = axs[1]
    parts = [('P 波動準備金', 6006, BLUE), ('Q 固定準備金', 208, '#7fa6c6'), ('X 外匯風險固定準備', 2897, GREEN), ('Y 外匯風險強化準備', 0, LIGHT_GREEN)]
    b = 0
    for lab, v, c in parts:
        ax.bar(0, v, bottom=b, color=c, width=.5)
        if v > 0: ax.text(.3, b + v / 2, f'{lab}：{v:,} 億', va='center', fontsize=9)
        b += v
    ax.text(.3, 9500, 'Y 外匯風險強化準備：0（新制剛開始）', fontsize=9, color=GREEN)
    ax.text(.3, 10300, f'合計 {b:,} 億，約可承受台幣升值 10.6%', fontsize=9.5)
    ax.text(-.42, 3000, '負債項下', rotation=90, va='center', ha='center', fontsize=9); ax.text(-.42, 7650, '權益項下', rotation=90, va='center', ha='center', fontsize=9)
    ax.set_xlim(-.55, 1.9); ax.set_ylim(0, 11000); ax.set_xticks([]); ax.set_ylabel('億元')
    ax.set_title('壽險業四桶金（2026 年 3 月底）', loc='left', fontsize=10.5)
    save(fig, 'fx_buckets')

# 44. 買賣權平價：兩個便當盒
def parity():
    S = np.linspace(40, 160, 300); K = 100
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1), sharey=True)
    ax = axs[0]
    ax.plot(S, np.maximum(S - K, 0), color=GOLD, lw=1.3, ls='--', label='買權')
    ax.plot(S, np.full_like(S, K), color=GREY, lw=1.3, ls=':', label='存款（到期 100）')
    ax.plot(S, np.maximum(S, K), color=GREEN, lw=2.4, label='合計')
    ax.set_title('盒 A：買權＋存款', loc='left', fontsize=10.5)
    ax = axs[1]
    ax.plot(S, np.maximum(K - S, 0), color=RED, lw=1.3, ls='--', label='賣權')
    ax.plot(S, S, color=BLUE, lw=1.3, ls=':', label='股票')
    ax.plot(S, np.maximum(S, K), color=GREEN, lw=2.4, label='合計')
    ax.set_title('盒 B：賣權＋股票', loc='left', fontsize=10.5)
    for ax in axs:
        ax.set_xlabel('到期股價'); ax.legend(frameon=False, fontsize=8.5, loc='upper left'); ax.set_ylim(0, 170)
    axs[0].set_ylabel('到期拿到的錢')
    save(fig, 'parity')

# 45. 兩資產的效率前緣
def frontier():
    m1, m2, s1, s2 = .06, .10, .20, .30; w = np.linspace(0, 1, 200)
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    for rho, col in [(1, GREY), (.5, GOLD), (0, BLUE), (-1, GREEN)]:
        sp = np.sqrt(w**2 * s1**2 + (1 - w)**2 * s2**2 + 2 * w * (1 - w) * rho * s1 * s2)
        mp = w * m1 + (1 - w) * m2
        ax.plot(sp * 100, mp * 100, color=col, lw=1.8, label=f'相關係數 {rho:g}')
    ax.scatter([20, 30], [6, 10], color=INK, zorder=5)
    ax.text(20.6, 5.8, '甲：波動 20%、報酬 6%', fontsize=9); ax.text(26, 10.25, '乙：波動 30%、報酬 10%', fontsize=9)
    ax.set_xlabel('組合波動（%）'); ax.set_ylabel('組合預期報酬（%）'); ax.set_xlim(-1, 33)
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'frontier')

# 46. 大數法則：樣本平均越來越穩
def lln_running():
    r = np.random.default_rng(12); n = np.arange(1, 10001)
    fig, ax = plt.subplots(figsize=(7.6, 3.2))
    for k, col in zip(range(3), [BLUE, GOLD, GREEN]):
        x = r.random(10000) < .5; idx = np.unique(np.geomspace(1, 10000, 400).astype(int)) - 1
        ax.plot(n[idx], (np.cumsum(x) / n * 100)[idx], color=col, lw=1.1)
    nb = np.geomspace(1, 10000, 200); band = 1.96 * .5 / np.sqrt(nb) * 100
    ax.fill_between(nb, 50 - band, 50 + band, color=LIGHT_GREEN, alpha=.6, label='95% 範圍：越來越窄')
    ax.axhline(50, color=INK, lw=1, ls='--')
    ax.set_xscale('log'); ax.set_ylim(20, 80); ax.set_xlabel('丟了幾次（對數刻度）'); ax.set_ylabel('正面比例（%）')
    ax.text(12, 74, '丟 10 次：比例可能在 20%～80%', fontsize=9.5); ax.text(1500, 58, '丟 1 萬次：幾乎都在 49%～51%', fontsize=9.5)
    ax.legend(frameon=False, fontsize=9, loc='lower right')
    save(fig, 'lln_running')

# 47. Risk pool：每人分攤成本的分配
def pool_dist():
    from scipy.stats import binom as B
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 2.9))
    for ax, n, t in zip(axs, [1, 100, 10000], ['一個人自己承擔', '100 人一起分攤', '1 萬人一起分攤']):
        k = np.arange(0, max(4, int(n * .01 * 3) + 5)); pmf = B.pmf(k, n, .01); cost = k * 100 / n
        m = pmf > 1e-4
        ax.bar(cost[m], pmf[m] * 100, width=(cost[1] - cost[0]) * .8 if n > 1 else 8, color=GREEN if n > 1 else RED)
        ax.set_title(t, loc='left', fontsize=10.5); ax.set_xlabel('每人要付的錢（萬）')
        ax.axvline(1, color=INK, ls='--', lw=1)
    axs[0].set_ylabel('機率（%）'); axs[0].set_xticks([0, 100]); axs[0].text(5, 80, '99%：0\n1%：100 萬', fontsize=9)
    axs[1].set_xlim(-.3, 5); axs[2].set_xlim(.5, 1.5)
    axs[1].text(1.8, 25, '大多落在\n0～3 萬', fontsize=9); axs[2].text(1.17, 3.0, '幾乎都在\n1 萬附近', fontsize=9)
    fig.tight_layout()
    save(fig, 'pool_dist')

# 48. 統計 × 風險管理流程
def stats_rm():
    fig, ax = plt.subplots(figsize=(8.2, 3.3)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 4)
    steps = [('辨識', '哪裡會出事？', '探索分析、分群\n異常偵測'), ('衡量', '會損失多少？', '分配、MLE、GLM\nVaR／CTE、EVT\n相關、copula'),
             ('處理', '怎麼定價、避險、\n準備資本？', '信賴度、貝氏\n蒙地卡羅模擬'), ('監控', '模型還準嗎？', '回測、假設檢定\n樣本外驗證\nA/E 經驗分析')]
    for i, (a, b, c) in enumerate(steps):
        x = .3 + i * 2.45
        ax.add_patch(plt.Rectangle((x, 2.2), 2.1, 1.5, fc=LIGHT_GREEN, ec=GREEN, lw=1.2))
        ax.text(x + 1.05, 3.35, a, ha='center', fontsize=12, weight='bold'); ax.text(x + 1.05, 2.65, b, ha='center', va='center', fontsize=9)
        ax.add_patch(plt.Rectangle((x, .2), 2.1, 1.7, fc='#ffffff', ec=BLUE, lw=1.2))
        ax.text(x + 1.05, 1.05, c, ha='center', va='center', fontsize=9, color=BLUE)
        if i < 3: ax.annotate('', (x + 2.4, 2.95), (x + 2.1, 2.95), arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.3))
    ax.text(.3, 1.98, '統計工具', fontsize=9, color=BLUE)
    save(fig, 'stats_rm')

# 49. 2026 年 10～11 月市場震盪的傳導鏈
def crash_chain():
    fig, ax = plt.subplots(figsize=(8.4, 4.0)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
    def box(x, y, t, fc='#ffffff', ec=INK, w=1.9, h=.75):
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=ec, lw=1.1)); ax.text(x, y, t, ha='center', va='center', fontsize=8.8)
    def arr(a, b):
        ax.annotate('', b, a, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.1, mutation_scale=11))
    box(1.1, 4.3, '中東戰事\n油價一度 >110 美元', LIGHT_RED, RED)
    box(3.5, 4.3, '通膨升溫\nFed 9 月升息', LIGHT_RED, RED)
    box(6.0, 4.3, '美債殖利率上升\n10 年期一度 5.36%', LIGHT_RED, RED)
    box(8.6, 4.3, '債券跌價\n9 月壽險獲利月減 79%', LIGHT_GOLD, GOLD, w=2.2)
    box(1.1, 2.6, 'AI 資本支出疑慮\nIntel 財報、借錢成本', LIGHT_RED, RED)
    box(3.5, 2.6, 'AI 股拋售\n費半單日 −7.2%', LIGHT_RED, RED)
    box(6.0, 2.6, '外資賣台股\n5 天逾 5,100 億', LIGHT_RED, RED)
    box(8.6, 2.6, '股匯雙殺\n台幣逼近 33', LIGHT_GOLD, GOLD, w=2.2)
    box(3.5, .9, '期中選舉\n民主黨拿下兩院', '#d5e3ef', BLUE)
    box(6.4, .9, '油價、殖利率、美元回落\n但資料中心監管疑慮', '#d5e3ef', BLUE, w=2.6)
    for a, b in [((2.05, 4.3), (2.55, 4.3)), ((4.45, 4.3), (5.05, 4.3)), ((6.95, 4.3), (7.5, 4.3)),
                 ((2.05, 2.6), (2.55, 2.6)), ((4.45, 2.6), (5.05, 2.6)), ((6.95, 2.6), (7.5, 2.6)),
                 ((4.45, .9), (5.1, .9)), ((6.0, 3.92), (3.9, 2.98)), ((6.4, 1.28), (3.9, 2.22))]:
        arr(a, b)
    ax.text(4.9, 3.55, '折現率上升，成長股估值被壓', fontsize=8.5, color=RED)
    ax.text(5.3, 1.75, '晶片股續跌', fontsize=8.5, color=BLUE)
    save(fig, 'crash_chain')

# 50. 利率上升時，成長股跌得比較多
def valuation_rate():
    r = np.linspace(.06, .12, 61)
    def pv(cfs, rr): return sum(c / (1 + rr) ** (t + 1) for t, c in enumerate(cfs))
    A = [10] * 300; B = [2 * 1.25 ** t for t in range(10)]; last = B[-1]; B += [last * 1.03 ** (t + 1) for t in range(290)]
    va = np.array([pv(A, x) for x in r]); vb = np.array([pv(B, x) for x in r])
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    ax.plot(r * 100, va / pv(A, .08) * 100, color=BLUE, lw=2, label='成熟公司：每年穩定配 10')
    ax.plot(r * 100, vb / pv(B, .08) * 100, color=RED, lw=2, label='AI 成長股：現在賺很少，未來快速成長')
    ax.axvline(8, color=GREY, ls=':', lw=1); ax.axvline(9, color=GREY, ls=':', lw=1)
    ax.annotate('折現率 8%→9%\n成熟股 −11%', (9, 88.9), (9.6, 98), fontsize=9, color=BLUE, arrowprops=dict(arrowstyle='->', color=BLUE))
    ax.annotate('成長股 −20%', (9, 79.9), (9.6, 72), fontsize=9, color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    ax.set_xlabel('折現率（%）'); ax.set_ylabel('股價（折現率 8% 時＝100）'); ax.legend(frameon=False, fontsize=9, loc='upper right')
    save(fig, 'valuation_rate')

# 51. 壽險業避險比率與四桶金
def fx_trend():
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    x = ['2025 年底', '2026/3', '2026/6', '2026/9']; hr = [50, 45.15, 42.89, 40.95]
    ax.plot(x, hr, color=RED, marker='o', lw=2, label='外匯避險比率（%，左軸）')
    for i, v in enumerate(hr): ax.text(i, v + .6, f'{v:g}%', ha='center', fontsize=9, color=RED)
    ax.set_ylim(35, 55); ax.set_ylabel('避險比率（%）')
    ax2 = ax.twinx(); ax2.bar([1, 2, 3], [9111, 10648, 11109], width=.35, color=LIGHT_GREEN, label='四桶金合計（億，右軸）', zorder=0)
    for i, v in zip([1, 2, 3], [9111, 10648, 11109]): ax2.text(i, v + 150, f'{v:,}', ha='center', fontsize=9, color=GREEN)
    ax2.set_ylim(0, 14000); ax2.set_ylabel('四桶金（億元）'); ax2.spines['right'].set_visible(True)
    ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=9, loc='lower left')
    ax.set_title('避險越來越少，防火牆越來越厚', loc='left', fontsize=10.5)
    save(fig, 'fx_trend')

# 52. 外資撤出時的「自然避險」（示意）
def natural_hedge():
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1), sharey=True)
    for ax, (t, a, b) in zip(axs, [('外資撤出：台股跌、台幣貶', -1.0, 1.05), ('外資湧入：台股漲、台幣升', 1.0, -1.05)]):
        vals = [a, b, a + b]; cols = [GREEN if v >= 0 else RED for v in vals]
        ax.bar(['台股部位\n（10，±10%）', '未避險美元資產\n（35，台幣 ±3%）', '合計'], vals, color=cols, width=.55)
        for i, v in enumerate(vals): ax.text(i, v + (.06 if v >= 0 else -.14), f'{v:+.2f}', ha='center', fontsize=10)
        ax.axhline(0, color=GREY, lw=.8); ax.set_title(t, loc='left', fontsize=10.5); ax.tick_params(axis='x', labelsize=8.5)
    axs[0].set_ylabel('損益（資產 100 的公司）'); axs[0].set_ylim(-1.4, 1.4)
    save(fig, 'natural_hedge')

if __name__ == '__main__':
    for f in [tail_var_cte, return_vs_loss, normal_vs_t, var_subadd, cte_same, payoff_basic, payoff_strategies, binomial,
              fia, gmxb, delta_gamma, pooling, duration_gap, survival, reins_layers, copula, kupiec, utility, clt, smile, swap, price_yield, bs_nd, iv_solve,
              ts_stationary, shock_decay, spurious, acf_pacf, rw_drift_fan, coint, garch_cluster, walk_forward, logit, yield_pca, hetero_auto,
              ols_fit, pvalue, iv_dag, chow,
              nanshan_bridge, merger_capital, covid_vs_auto, fx_buckets,
              parity, frontier, lln_running, pool_dist, stats_rm,
              crash_chain, valuation_rate, fx_trend, natural_hedge]:
        f()
