"""Build the static research brief with embedded SVG formulas and charts."""
from pathlib import Path
import pandas as pd, numpy as np, io, base64
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
O=Path(__file__).resolve().parent
def read(x):return pd.read_csv(O/'output'/(x+'.csv'))
def math(x,height=27):
 b=io.BytesIO()
 math_to_image('$'+x+'$',b,prop=FontProperties(size=16),format='svg',color='#183b45')
 return '<div class="eq"><img style="height:'+str(height)+'px;max-width:100%;object-fit:contain" src="data:image/svg+xml;base64,'+base64.b64encode(b.getvalue()).decode()+'"></div>'
def fmt(x,n=3):return f'{x:.{n}f}'.replace('-','−')
def table(head,rows,hi=()):
 return '<table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr class="'+('focus' if j in hi else '')+'">'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for j,r in enumerate(rows))+'</tbody></table>'
pages=[]
def page(tag,title,deck,body):
 n=len(pages)+1
 pages.append(f'<section><header><b>高阶预期与交易动力学　 /　 研究笔记 02</b><span>{tag}</span></header><h1>{title}</h1><p class="deck">{deck}</p>{body}<footer><span>研究笔记　·　BTC　 ETH　 SOL　 XRP　 BNB　 DOGE</span><span>{n:02}　 /　07</span></footer></section>')
css="""*{box-sizing:border-box} @page{size:A4;margin:0}body{margin:0;background:#e4eaee;color:#1b333c;font:14.6px/1.58 'Noto Sans CJK SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}section{width:210mm;height:296.8mm;background:white;padding:13mm 15mm 14mm;position:relative;margin:12px auto}header,footer{display:flex;align-items:center;justify-content:space-between;font-size:12px;color:#527078}header{border-top:3px solid #126e70;padding-top:9px}header b{color:#11686b}footer{position:absolute;left:15mm;right:15mm;bottom:9mm;border-top:1px solid #c7d6d8;padding-top:8px;font-size:10.8px}h1{font-size:29px;letter-spacing:-.65px;margin:17px 0 7px;line-height:1.35}h2{font-size:17px;line-height:1.5;margin:16px 0 6px;color:#17545b}p{margin:6px 0 9px}.deck{font-size:16px;line-height:1.6;color:#31505b;margin:8px 0 15px}b{color:#0b5456}.box{background:#eff6f4;border-left:3px solid #28847b;padding:11px 14px;margin:11px 0}.eq{text-align:center;margin:11px auto}.eq img{display:block;margin:auto}table{border-spacing:0;width:100%;font-size:13.45px;border-top:1px solid #a3bec3;margin:10px 0}th,td{padding:5.7px 8px;text-align:right;border-bottom:1px solid #dfe7e9;white-space:nowrap}th{background:#f1f5f7;color:#43606b;font-size:12.6px;font-weight:600}td:first-child,th:first-child{text-align:left}tr.focus td{color:#115952;background:#e5f4ef;font-weight:600}.note{font-size:12.8px;color:#516b77;line-height:1.6}a{color:#0a6176;text-underline-offset:2px}svg{display:block;width:100%}.row{display:flex;gap:14px;margin:14px 0 13px}.row div{flex:1;padding:11px 12px;background:#f1f6f5}.row b{display:block;font-size:20px}.row small{font-size:12px;color:#3e6269}.ref{font-size:12.7px;line-height:1.63} section:nth-of-type(2) th,section:nth-of-type(2) td{padding:4.1px 6px}section:nth-of-type(2) h2{margin:11px 0 4px}section:nth-of-type(2) .row div{padding:7px 11px}section:nth-of-type(3) svg{width:93%;margin:0 auto}section:nth-of-type(3) td{padding:5px 8px} section:nth-of-type(5) p{margin-bottom:7px} @media print{*{print-color-adjust:exact;-webkit-print-color-adjust:exact}section{margin:0;break-after:page}section:last-child{break-after:auto}}"""
css+=""".sub{font-size:12.8px;color:#526977}.tight td,.tight th{padding:4px 7px}.plot{margin:10px 0 4px} .warn{border-color:#bd6944;background:#faf4ee}.eq img{max-width:98%}section:nth-of-type(3) svg{width:100%} .quote{font-weight:600;color:#0b6464}"""
def box(s,w=False):return '<div class="box'+(' warn' if w else '')+'">'+s+'</div>'
def p(s):return '<p>'+s+'</p>'
def note(s):return '<p class="note">'+s+'</p>'
def h(s):return '<h2>'+s+'</h2>'
def ci(r,n=3):return fmt(r.lo,n)+' 至 '+fmt(r.hi,n)
def plot(rows,lo,hi,ticks,title,labels,series,axis):
 w=674;top=34;bottom=171;left=49
 x=lambda i:left+37+i*(w-left-83)/(len(rows)-1)
 y=lambda d:bottom-(bottom-top)*(d-lo)/(hi-lo)
 def line(a,b,c,d,col,sw=1):return f'<path d="M{a} {b} L{c} {d}" stroke="{col}" stroke-width="{sw}"/>'
 def txt(a,b,s,col='#526977',align='middle',size=12):return f'<text x="{a}" y="{b}" text-anchor="{align}" font-size="{size}" fill="{col}">{s}</text>'
 parts=[f'<svg viewBox="0 0 {w} 201" xmlns="http://www.w3.org/2000/svg">',txt(0,15,title,'#174d56','start',14)]
 for v in ticks:
  parts+=[line(left,y(v),w-7,y(v),'#92a7ae' if v==0 else '#e1e9ec',1.5 if v==0 else .8),txt(left-9,y(v)+4,str(v).replace('-','−'),align='end')]
 for i,label in enumerate(labels):parts.append(txt(x(i),bottom+19,label))
 for j,(name,col) in enumerate(series):
  parts+=[txt(520+86*j,15,name,col,'start',13),line(498+86*j,10,515+86*j,10,col,3)]
  for i,r in enumerate(rows):
   a=x(i)+(-5 if j==0 else 5);u,m,v=r[j]
   parts.extend([line(a,y(u),a,y(v),col,1.6),line(a-4,y(u),a+4,y(u),col,1.4),line(a-4,y(v),a+4,y(v),col,1.4),f'<circle cx="{a}" cy="{y(m)}" r="3.45" fill="{col}"/>'])
 return '<div class="plot">'+''.join(parts)+'</svg></div>'
palette=[('SOL','#097971'),('BTC','#bc5b2d')]
resp=read('response').query("session=='utc00_08' and period=='26new' and side=='perp'")
def response(s,d,key):
 return resp.query('symbol==@s and block==@d and measure==@key').iloc[0]
def points(keys):return [[tuple(response(s,1,k)[['lo','impulse','hi']]) for s,col in palette] for k in keys]
t1=plot(points(['perp_'+k for k in ['0_1','1_2','2_3','3_5','5_10','10_15','15_30']]),-1.25,5.05,[-1,0,1,2,3,4,5],'信号结束后各段的永续净买压变化　·　百分点',['0–1 分','1–2','2–3','3–5','5–10','10–15','15–30'],palette,None)
t2=plot(points(['ret_same']+['ret_0_'+k for k in ['1','2','3','5','10','15','30']]),-2.12,1.38,[-2,-1,0,1],'当分钟及此后累计价格变化　·　基点（bp）',['当分钟','后 1 分','2','3','5','10','15','30'],palette,None)
page('01　固定尺度','买压延续时，价格还会继续涨吗？','在 2026 年 5–10 月的北京时段 08–16 时，SOL 永续合约意外多出一份买压，当分钟价格平均同向变动约 1 bp。下一分钟还有买压，但没有可靠的后续上涨证据。',
p('用当分钟主动买入额减主动卖出额，再除以总成交额，得到 −1 到 1 的净买压。先从过去 30 分钟预测它，实际值减预测值得到残差。图中一份买压指永续残差增加一个训练期标准差，SOL 为 33.76 个百分点，BTC 为 37.97 个百分点。')
+t1+t2+note('每个点为条件回归系数，竖线为 95% 逐点区间。每币各 4,035 个时点。横轴按观察窗口排列，间隔不等。下图当分钟从该分钟开盘算起，其余点均从信号结束后重新起算，不含当分钟。')
+h('等 1 分钟，再看之后 15 分钟')
+table(['标的','当分钟价格','延迟 1 分钟后买压','延迟后收益','收益 95% 区间'],[['SOL','+1.02 bp','+0.55 个百分点','−0.24 bp','−0.99 至 +0.50'],['BTC','+0.76 bp','+0.75 个百分点','−0.15 bp','−0.75 至 +0.44']])
+box('同一笔交易既进入买压，也进入当分钟价格。把同期变化算进预测就会高估趋势。SOL 在第 30 分钟出现反向估计，区间为 −1.98 至 −0.15 bp。这是多个时间点中的单点结果，暂不认定为反转规律。')
+note('数据为币安 USDT 永续及现货。回归同时控制两侧预期流、另一侧残差、其余五币当块两侧平均流和永续收益。它给出条件关联，分钟线无法确定谁先动。样本和验证方法在第 6 页。'))
from scipy.special import gammainc
def coeff(u):return (1/3)*(-1/3)**np.arange(4)*gammainc(np.arange(1,5),u/2)
page('02　模型的适用范围','先区分一次冲击和持续的目标仓位','最简单的反例是买压连续不变。一个已经调好仓位的人可以不再下单。同样的观测也可能来自接连到达的新订单。两种解释给出的未来价格完全不同。',
h('一次竞价可以推出逐阶响应')
+p('令 V 为终值相对参考价的变化。甲的收益为 q<sub>A</sub>[V−λ(q<sub>A</sub>+q<sub>B</sub>)]−γq<sub>A</sub>²/2。取 λ&gt;0、γ≥0，双方在各自信息下最大化期望收益，再以时间常数 τ 追向最优数量。记 z=λq，m 为两侧对 V 的条件均值，H 把对方的函数投影到自己的信息上。')
+math(r'q_i^*=\frac{E_i V-\lambda E_i q_j}{2\lambda+\gamma},\quad b=\frac{\lambda}{2\lambda+\gamma},\qquad \tau\dot z=bm-(I+bH)z.',44)
+p('从零开始，m 突然变成常量。第 n 项为 gₙ(u) Hⁿ⁻¹m，在各自实际档位取值后相加。条件期望在概率加权的二范数下为压缩映射，且 b≤1/2。截到 N 阶的向量尾项至多为 bᴺ⁺¹‖m‖/(1−b)。')
+math(r'g_n(u)=b(-b)^{n-1}F_n(u/\tau),\qquad F_n(x)=1-e^{-x}\sum_{j=0}^{n-1}\frac{x^j}{j!}.',56)
+table(['阶跃后时长','一阶','二阶','三阶','四阶'],[[str(u)+' 分钟']+[fmt(v,6) for v in coeff(u)] for u in [1,2,5,15]],(2,))
+note('沿用 b=1/3、τ=2 分钟。第 n 项的系数变化速率绝对值在 (n−1)τ 达峰，二阶在 2 分钟，四阶在 6 分钟。这些是模型规定的时钟。')
+h('进入连续交易，方程还缺一条输入规则')
+p('对固定 H，设 L=I+bH。若 mₖ 是第 k 块内保持不变的目标信号，精确推进为')
+math(r'z_{k+1}=D_\Delta z_k+bL^{-1}(I-D_\Delta)m_k,\qquad D_\Delta=e^{-L\Delta/\tau}.',30)
+p('若 m 在过去和将来都恒定且已经平衡，未来价格变化为零。旧实现把每块观测作为一个新阶跃叠加。沿 H 的本征值 λₕ 方向，令 r=(1+bλₕ)/τ。连续相同阶跃在过去无限长时，等待 ℓ 再看 h 分钟，响应为')
+math(r'\frac{b\,m}{1+b\lambda_h}\,\frac{e^{-r\ell}(1-e^{-rh})}{1-e^{-r\Delta}}.',43)
+box('若每块增量不随块宽缩小，这个量随 1/Δ 发散。固定回看 30 分钟仅多出因子 1−exp(−30r)。因此旧模型可用作有限历史滤波器，连续时间解释需要指定新信息如何进入。'))
b=read('bridge').query("period=='26new' and session=='AM' and endpoints=='rank5' and series=='perp' and cond=='both'")
bridge_rows=[]
for step in (1,5,15):
 for symbol in ['SOL','BTC']:
  r=b.query('symbol==@symbol and delta==@step').iloc[0]
  bridge_rows.append([symbol,str(2*step)+' 分钟',fmt(r.total,4),fmt(r['between'],4),fmt(r.within,4),fmt(r.within_lo,3)+' 至 '+fmt(r.within_hi,3)])
page('03　最小状态检验','给定中间时刻，两端还记得彼此吗？','把永续和现货当作两个信息视角。每一侧用最近一分钟的净买压分成五档。如果这 25 种组合已经足以描述当前状态，在同一组合里，过去与未来就应该条件独立。',
h('一个不需要拟合价格模型的检验')
+p('令 A 为 t 时刻的永续档位，C 为 t+2δ 时刻的永续档位，B 为 t+δ 时两侧档位组成的有序对。连续观察三次，每次都只取刚结束的那一分钟。把全协方差公式除以两端的标准差乘积。')
+math(r'\mathrm{Corr}(A,C)=\frac{\mathrm{Cov}(E[A|B],E[C|B])}{\sigma_A\sigma_C}+\frac{E[\mathrm{Cov}(A,C|B)]}{\sigma_A\sigma_C}.',43)
+p('第一项对应能由中间状态解释的相关。第二项是每个格子内的协方差加权平均。若两侧五档构成齐次的一阶马尔可夫状态，第二项必须为零。这里只检验这个必要条件。两侧是市场视角，没有交易者身份，参与者可能同时在两侧下单。')
+table(['标的','两端相隔','总相关','档间项','档内项','档内项 95% 区间'],bridge_rows,(0,1))
+note('2026 年 5–10 月，北京时段 08–16 时，4,035 个起点。分档阈值取自 2025 年 1–4 月，每档用 0 至 4 编码。三点数据均用于事后诊断，预测时没有读取中间档位。')
+box('以 SOL 为例。两端相隔 2 分钟时，总相关 0.0775，固定中间双侧状态仍留下 0.0715。相隔 10 分钟还留下 0.0413。相隔 30 分钟则没有足够证据。不同时间尺度上，遗漏的记忆强度不同。')
+h('把“空间”切得更细会怎样')
+p('若两端保留连续永续买压，SOL 的两分钟相关为 0.0863。中间只按现货五档分组，档内还剩 0.0839。改成现货十档后剩 0.0834。把永续和现货同时分成 5×5 档后剩 0.0799。BTC 也有相同现象。')
+p('全天六个标的分别检验，端点五档、中心 25 状态的两分钟档内项为 0.031 至 0.072，各自区间均为正。11 月独立重算仍为六个正值，其中 SOL 的区间跨零。')
+note('时段混合、市场状态变化、连续变量分档、持续的订单执行都可能造成剩余相关。结果排除了把当前 25 档直接当作充分状态的做法，无法区分这些机制。'))
cross=read('cross').query("period=='26fresh' and target=='flow'")
crossci=read('cross_ci').query("period=='26fresh' and target=='flow'")
cr=[]
for row in cross.itertuples():
 delta,hist=row.delta,row.history
 r=crossci.query("delta==@delta and history==@hist and test=='3-2'").iloc[0]
 cr.append(['同时' if delta==0 else '错开 1 分','30 分钟' if hist else '仅当前',fmt(row.q2,4),fmt(row.q3,4),fmt(row.q4,4),fmt(r['diff'],4)+'〔'+ci(r,3)+'〕'])
page('04　预期的时间次序','“我猜他下一刻怎么想”要用另一个算符','把推断顺序和信号历史分开。每次比较都预测同一件事，永续合约在 t+4 至 t+19 分钟期间的净买压。这样第四阶即使每层相隔一分钟，最内层也早于目标。',
h('三阶从最里面向外推')
+p('X 是某一侧最近一分钟的买压档位。Y 是上述固定窗口的目标。用 A、B 表示永续和现货。把两侧交换再算一次，最后按当前档位相加。')
+math(r'M_{3,A}^{\delta}=E\!\left[ E\!\left[E[Y\mid X^A_{t+2\delta}]\mid X^B_{t+\delta}\right]\mid X^A_t\right].',34)
+p('当 δ=0，三阶就是同一时刻来回做两次投影。δ=1 时，先估计甲两分钟后的判断，再估计乙一分钟后如何预判甲，最后回到甲现在看到的信息。训练时估计条件表，预测时只查当前档位。')
+math(r'M_n^\delta=H_0 H_1\cdots H_{n-2}\,m_{n-1},\quad H_k^{AB}(a,b)=P(X^B_{t+(k+1)\delta}=b\mid X^A_{t+k\delta}=a).',25)
+box('若所有人只有同一套随时间增加的公共信息，迭代期望定律使多层预期退回当前一阶预期。这里各层只看不同侧的一个档位，信息集不嵌套。这个假设让各阶有差别，也限制了信念解释。')
+h('同一未来窗口，分别只看当前和回看 30 分钟')
+table(['推断顺序','输入历史','二阶','三阶','四阶','三减二〔95% 区间〕'],cr,(3,))
+note('六币全天，2026 年 5–10 月。分数是零预测基准的样本外 Q²（%），差值为百分点。历史版把相同的冻结映射逐分钟作用于过去，再用第 n 阶响应的窗口差加权。')
+p('只看当前时，错时三阶比二阶多 0.0093 个百分点，区间跨零。加入历史后多 0.0492，但把最后一项换成“一阶映射配第三阶时间核”，分数反而从 0.5238% 到 0.5431%。原三阶减替代项的区间为 −0.069 至 +0.027 个百分点。')
+h('信号衰减和预测得分是两个量')
+p('训练期三阶投影后的均方根除以最内层条件均值的均方根，六币均值从同时的 14.11% 降至错时的 0.195%。回归可以放大微弱信号，不能把放大后的分数当成真实反应强度。上述四种三阶收益预测的 Q² 全为负。')
+note('在额外的 t+16 至 t+31 窗口，单时刻、每轮相隔 5 分钟的二、三、四阶订单流 Q² 为 0.236%、0.227%、0.229%。详见 forward.md。'))
controls=read('controls').query("scope=='pool'").set_index('control')
cr2=[]
for k,l in [('none','截距'),('A','同币永续分段历史'),('B','再加现货分段历史'),('C','再加其他五币双侧流'),('D','再加本币和其他币收益'),('raw4','仅双侧原始流的两个核'),('D_raw4','全部控制')]:
 r=controls.loc[k];cr2.append([l,fmt(r.base),fmt(r.plus2),fmt(r.plus3),fmt(r.delta)+'〔'+ci(r)+'〕'])
page('05　三阶的来源','三阶增量有多少来自时间加权？','回到上轮的主问题。等 1 分钟，再预测接下来 15 分钟的永续净买压。三阶比二阶好，这个现象可以重复。但它对已纳入的历史信息很敏感。',
h('固定回看 30 分钟，改变组成时间块的宽度')
+table(['块宽 Δ','二阶 Q²','三阶 Q²','四阶 Q²','原始流四斜率','三减二〔95% 区间〕'],[['1 分钟','0.784%','1.111%','1.146%','1.287%','+0.326〔0.236 至 0.422〕'],['5 分钟','0.606%','0.779%','0.811%','0.891%','+0.173〔0.109 至 0.233〕'],['15 分钟','0.496%','0.519%','0.522%','0.547%','+0.023〔0.002 至 0.042〕']],(0,))
+p('记 Mₙ 为同时投影得到的两侧分数之和。原模型把每块都作为一个新阶跃。用第 2 页的 Fₙ 定义时间核，按阶汇总后拟合共享斜率。原始流对照把同样的前两个核分别作用在两侧未分档的买压上。')
+math(r'O_n(t)=\sum_{0\leq j\Delta<30}\left[F_n\!\left(\frac{16+j\Delta}{\tau}\right)-F_n\!\left(\frac{1+j\Delta}{\tau}\right)\right]M_n(t-j\Delta).',49)
+note('1 分钟净买压四阶回归的斜率依次为 0.177、−0.802、3.774、−2.476。强制使用 b(−b)ⁿ⁻¹ 并配截距，Q² 只有 0.515%。流量是代理目标，不能用自由拟合的成绩证明竞价方程的系数。')
+h('对 1 分钟输入做三次替换')
+p('<b>换输入。</b> 把每块 Mₙ 换成相邻差分，四阶分数降至 0.259%，三减二为 −0.018 个百分点。改用对上一块两侧分数线性回归后的残差，四阶为 1.134%，三减二为 +0.343。流量里有可重复的记忆，连续目标仓位的解释并未得到支持。')
+p('<b>换状态。</b> 前两项不动，只将 O₃ 中的 M₃ 换成 M₁，三阶分数仍有 0.993%。恢复 M₃ 又多 0.117 个百分点，区间为 0.065 至 0.170。这个比较说明同一核下档位映射也有作用。')
+p('<b>换参照。</b> 在同一套控制上分别加入一至二阶、一至三阶。下面每格重新拟合，共用相同测试时点。')
+'<div class="tight">'+table(['控制集','仅控制 %','加至二阶 %','加至三阶 %','三减二〔95% 区间〕'],cr2,(6,))+'</div>'
+note('六个互不重叠的历史段以距今 0、1、2、5、10、15、30 分钟为边界，收益均取永续。最后两行纳入逐分钟历史，三阶增量难以区别于零。拆单、共同信号及分钟以内的传播仍不能分别识别。'))
ss=read('state_test').query("scope=='pool' and target=='flow' and late=='raw10' and early=='free'").set_index('period')
n=read('november').query("target=='flow' and late=='raw10' and early=='free'").iloc[0]
rr=[]
for lab,r in [('2025 年 9–12 月 · 筛选',ss.loc['25calm']),('2026 年 1–4 月',ss.loc['26early']),('2026 年 5–10 月',ss.loc['26new']),('2026 年 11 月 · 单独验证',n)]:
 rr.append([lab,f'{int(r.n/6):,}',fmt(r.q_early)+'%',fmt(r.q_late)+'%',fmt(r.gain)+'〔'+ci(r)+'〕'])
page('06　样本外检验','给每一侧加一个慢变量，再检验高阶','从当前两侧净买压出发，各加一条 10 分钟指数衰减的历史。这个选择来自前面的数据探索。固定形式和系数后，单独打开 11 月的数据验证。',
h('四个斜率，一眼能算清的模型')
+p('P、S 分别是永续和现货的净买压，取值在 −1 与 1 之间。历史均值排除最新的一分钟。目标 y 是延迟 1 分钟后 15 分钟的永续净买压，除以本币训练期标准差，未减去均值。')
+math(r'L_{i,t}=\frac{\sum_{j=1}^{29} e^{-(j-1)/10}X^i_{t-j}}{\sum_{j=1}^{29} e^{-(j-1)/10}},\qquad i=P,S.',70)
+math(r'\widehat y_t=-0.09388+0.17171P_t-0.03300S_t+0.93802L_{P,t}-0.32178L_{S,t}.',23)
+p('给定当下的两侧压力，历史永续的系数为正，历史现货的系数为负。两者同时增加 0.10，预测提高 0.0616 个标准差。一增一减各 0.10 时，提高 0.1260 个标准差。这里有同向分量，也有两侧的差异分量。')
+table(['期间','时点数','原四阶','加慢变量','分差〔95% 区间〕'],rr,(3,))
+note('两模型各四个斜率加截距，原四阶还有分档条件表。差值为百分点。11 月六币分数都相对提高，但 SOL 和 DOGE 分别为 −0.030% 和 −0.090%，仍低于预测零。11 月只有 30 天，区间仅作参考。')
+box('加了慢变量再放入一、二阶，11 月订单流 Q² 为 1.352%。再放入三阶，降至 1.334%。差值 −0.018 个百分点，95% 区间为 −0.040 至 +0.006。5–10 月同一比较为 −0.005〔−0.014 至 +0.004〕。')
+h('订单流预测和收益预测分开评价')
+p('用同一设计单独拟合收益。1 分钟输入下，原四阶和慢变量模型在 5–10 月分别为 −0.012% 和 −0.072%，11 月分别为 +0.016% 和 −0.047%。原定 5 分钟输入四阶策略在 5–10 月按符号开仓，单笔毛收益 −0.077 bp，尚未扣费。')
+h('检验口径')
+note('2025 年 1–4 月估计分位点、条件表与标准差，5–8 月匹配系数。2025 年沿用公告日和历史活跃度筛选。2026 年取可用全样本，不保证无新闻。UTC 每日 00:30–23:30 每 20 分钟取点，跳过 07:50、15:50。六币同刻保留。')
+note('Q²=100×(1−预测平方误差和/目标平方和)，单位 %。各币按训练波动率缩放后合并。同步按 UTC 日循环抽 7 日块，4,000 次，参数固定，未校正多重检验。局部回归用线性化区间。'))
mx=read('mix').query("target=='flow'").groupby('block').mean(numeric_only=True)
mixrows=[[f'{d} 分钟',fmt(100*r.rel_hidden,2)+'%',fmt(100*r.rel_source,2)+'%',fmt(r.cosine,5),fmt(r.trace_tau,5)+' 分',fmt(100*r.bare_error15,2)+'%'] for d,r in mx.iterrows()]
page('07　消去细档以后','第三阶的两条路径与一个遗漏的源项','先固定同一时刻的投影模型，再做十档到五档的粗化。这一步回答模型内部哪些量会混合。它没有把 10 分钟的经验记忆推导出来。',
h('三阶为何集中在一个主方向')
+p('按边际概率白化后的同时投影算符 W，其两个非对角块为 S 与 Sᵀ。W² 因而在两侧分别作用为 SSᵀ 与 SᵀS。每做一次往返，奇异方向按相应奇异值的平方缩放。若各侧只有两档，去均值后就有 H²m=ρ²m。')
+p('对五档、1 分钟流量，第一对非常数奇异方向占第三阶加权范数平方的 99.76% 至 99.98%。只保留该对，Q² 为 1.113%，完整三阶为 1.111%。这说明少数方向已能复现这组预测。')
+h('十档相邻合并，五档保留，档内差异消去')
+p('用 U、V 分别表示保留子空间与正交补的标准正交基。A=UᵀWU，C=VᵀWU，D=VᵀWV。白化后的输入写成 m=Um<sub>P</sub>+Vm<sub>Q</sub>。第三阶精确分解为')
+math(r'U^\top W^2m=A^2m_P+C^\top C m_P+U^\top W^2V m_Q.',29)
+p('第一项只走粗档，第二项进入细档再返回，第三项来自输入本身的细分量。下表前两项百分比均为对应修正的范数除以第一项范数，再对六币取平均。方向余弦比较完整投影和只走粗档的结果。')
+table(['块宽','往返修正','源修正','方向余弦','核积分时间','直接粗化误差'],mixrows)
+note('末列为阶跃后 15 分钟直接粗化相对精确投影的误差。补回记忆及源项后，36 组模型各查五个时长，最大向量误差低于 4×10⁻¹⁶。仅补往返项时，1 分钟订单流分数增加 0.0073 个百分点，完整修正只增 0.0006〔−0.0093 至 +0.0098〕。')
+h('消元后，往返项变成时间记忆')
+p('令 p=Uᵀz。消去细分量后，τṗ 的右端增加一个作用在过去 p 上的卷积，另有初态项与细源项。')
+math(r'K(u)=\frac{b^2}{\tau} C^\top e^{-(I+bD)u/\tau} C,\qquad K(0)=\frac{b^2}{\tau}C^\top C.',40)
+box('因为 D 的谱落在 [−1,1]，在 b=1/3、τ=2 分钟下，所有核的衰减时间都在 1.5 至 3 分钟。不能用这一次消元解释 10 分钟的慢变量。10 分钟也是人为选择的滤波尺度，还不能称为市场固有模。')
+note('核积分时间取核迹的积分除以初值。以上谱结论限于同时投影，错时转移一般不自伴。完整消元、数据来源、复算及文献见同包 README.md、papers.md。'))
doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>交易记忆与高阶预期｜固定尺度检验</title><style>'+css+'</style><body>'+''.join(pages)+'</body></html>'
(O/'Dynamics.html').write_text(doc)
