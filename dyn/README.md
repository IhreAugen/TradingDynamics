# 固定几个尺度，检验三阶究竟提供什么

先读 Dynamics.pdf。第 1 页是买压和价格的时间轨迹。第 2 页检查单次竞价进入连续时间时的输入假设。第 3–4 页分别检验状态充分性和真正的错时嵌套。第 5–6 页对照时间核与慢变量。第 7 页做固定模型内部的精确消元。

## 复算

从仓库根目录运行。建议使用 Python 3.12。首次运行自动下载并核对行情，已有原始离线包时可用 `python run.py --archive /path/to/Dynamics.zip` 替代第二行。

```bash
python -m pip install -r dyn/requirements.txt
python run.py
```

仓库未收录大型行情快照和逐行预测表。后者由首次复算生成，之后可单独运行 `python dyn/verify.py` 复核数值和解析恒等式。重建 HTML 运行 `python dyn/report.py`。报告含本次分析的固定结论和数值，更新样本后正文需要同步修改。要得到相同版式的 PDF，安装 playwright 及 Chromium 并运行 `python dyn/render.py`。可用环境变量 CHROME 指定浏览器，排版使用 Noto Sans CJK SC。普通阅读与数值计算均无需浏览器。请保留原始压缩包作为只读快照。

## 数据与时间约定

[币安公开数据](https://github.com/binance/binance-public-data) 的 BTC、ETH、SOL、XRP、BNB、DOGE 对 USDT 的现货和 U 本位永续 1 分钟 K 线。每个市场按 UTC 顺序无缺分钟，op、cl、quote、buy 表示开盘价、收盘价、计价资产成交额和主动买入计价资产成交额。净买压为区间内 2Σbuy/Σquote−1。来源 URL 和原始压缩包哈希在 base/TradingScale/data/sources.csv、extra/sources.csv、dyn/fresh/source.csv、dyn/nov/source.csv。分别覆盖 2025 全年、2026 年 1–4 月、5–10 月、11 月。共 276 个交易对月档、12,078,720 行，其中本轮新增 3,697,920 行。npz 文件是提取的字段快照。原始离线包中的 SHA256SUMS 为该离线包的校验清单。Git 版本使用根目录 PANEL.sha256 校验行情数值。

如要从源重建字段，分别在副本中运行 base/TradingScale/acquire.py、extra_fetch.py、dyn/fetch.py、dyn/fetch_nov.py。下载器核对官方压缩包 SHA-256。检查来源清单中的行数与失败信息，谨防官方修订。旧版时钟和得分核对表分别在 base/TradingScale/results/times.csv 和 validation.csv。核验 2025 年公告日见 calendar.md、events.csv。历史采样掩码作为输入保留，复算不会重新做新闻分类。

订单流与价格预测是两个独立回归。t 对应上一个完整分钟结束，新一分钟开盘。主预测的输入只读 [t−30,t)，每块的信号为该块的净买压。等一分钟，标签取 [t+1,t+16) 的永续净买压或 10,000×(open[t+16]/open[t+1]−1)。每段训练目标除以各币 2025 年 1–4 月训练标准差，不减去均值。Q²=100×(1−SSE/Σy²)。基准为零，常数也可获得正分。按日同步循环抽取连续 7 日区块，4,000 次，固定拟合参数，百分位 95% 区间。没有校正多重选择。局部投影采用回归影响函数线性化。forward 与 cross 的重采样种子不同，同一点估计下区间略有不同。各币共享时钟，行数不等于独立样本数。

每天 UTC 00:30 到 23:30 每 20 分钟一次，跳过 07:50、15:50。主样本要求过去 30 分钟十二条序列及标签所需永续记录有成交。此项是事后可用性筛选，无法在交易前保证。局部投影另要求完整的前置及后续窗口。2025 年用上轮 7 类公告剔除与过去 30 分钟历史活动筛选，估计条件表与尺度 5,859 个时点，匹配回归 5,956 个，旧测试 5,826 个。2026 年按可用全样本评价，1–4 月 8,160 个，5–10 月 12,489 个，11 月 2,036 个。26low 只限制过去活动，没有新闻排除。所有切分都按 UTC，AM 指起点在 UTC 00–08 时。

design.md 记录 5–10 月实验的预先选择。文中有些诊断在浏览结果之后加入，特别是 25 状态充分性、2×2 交叉对照与 10 分钟指数均值。holdout.md 是单独读取 11 月行情前的追加设计。两份记录都是本地研究记录。2026 年 11 月没有再拟合，只有 30 天，区间应谨慎使用。样本不等于无消息的纯内生过程。收益以开盘价模拟，未建模点差、滑点、资金费用和可成交性。

## 看哪些表

- local.py 生成 response、state、events、first。按信号块开始前的两侧 1、5、15、30 分钟流和永续对数收益预测该块买压。把两侧残差标准化后，与两侧预测及其余五币同块平均流和收益一起做条件回归。ret_same 为同期，ret_0_h 为 t 后 h 分钟累计，ret_1_16 为延迟一分钟的开盘到开盘对数收益，均为 bp。perp 和 spot 流量单位为百分点。first 是本时段首个绝对残差超过 1.5 个训练标准差的单点过程，不能代替总体均值。可从 first.csv 中 SOL 的 2026-05-01 00:50 UTC 开始看。
- bridge.py 生成 bridge。选 period=26new、cond=both、endpoints=rank5、series=perp。A、C 是两端 1 分钟流量所在的五分位编码，B 为中间时刻的双侧五档。先用全部样本统计每格的矩，再以相同边际标准差归一化。total=between+within 逐行成立。重采样时重算组内均值和标准差。delta 是间隔的一半，同主模型的聚合块宽含义不同。剩余相关可能源于非平稳或未观测状态，不能直接断言存在某种策略。
- higher.py 生成 scores、paired、symbols、gross、coefficients、collinear、modes、mix、kernel、两份 holdout.csv.gz。stairs 是原来的阶跃叠加；level 把相邻档位分数的变化送入各核，隐含 30 分钟前已平衡并保持最新值；innov 对第 n 阶分数用前一块两侧同阶分数估计再取残差。后两者是替代输入检验，改变信号时的结构动态尚未识别。原基线一阶表为单侧对 [t,t+15) 永续流或相应收盘价收益的条件均值，按训练均值中心化。匹配标签另推迟一分钟。固定系数 fixed 不含截距，state_test 中的 fixed_const 另配截距。
- 以 n=3 为例，echo3 用第三阶核作用于一阶状态；top3 保留主要奇异对；path3 仅补往返项；project3 补全源项。前三阶截断的前两项都保持原样并重估斜率。raw4 是双侧未分档净买压各用一、二阶时间核。coefficients 的 coef 为未标准化特征的斜率，scaled 为特征增加一个拟合期标准差的贡献，constant 为截距。gross 只按预测符号计算每次开仓平均毛基点。
- forward.py 和 cross.py 在 [t+4,t+19) 比较 δ=0,1 的同一终点嵌套。cross 再给两个版本加上同一历史滤波规则。对历史起点 s，内层条件表在训练时针对 [s+4,s+19) 建立，推断只把冻结映射作用于 s 当时的档位，高阶不会读取尚未发生的观测。cross_ci 的 3-timing 是错时减同时，3-history 是加入历史减只看当前，3-echo 是三阶减同时间核的一阶替代。forward 另有 [t+16,t+31) 实验。程序中 26fresh 同 26new，26all 同 26early。
- controls.py、state_test.py 和 nov_check.py 分别生成分层控制、短长记忆对照和 11 月独立结果。raw0 为两侧当前流，raw10 另加两侧各自的 10 分钟历史均值，rawboth 同时使用 2 和 10 分钟。sat 用共用的 25 个联合档位取代两个当期连续变量。slowplus2/3 是在 raw10 中加入一至二阶或一至三阶。所有候选都在同一匹配期单独拟合。补充对照的详表在 controls.md 和 forward.md。
- papers.md 为相关论文导读。另可参照 [Golub 与 Morris 的高阶预期框架](https://arxiv.org/abs/2009.13802) 和 [Tóth 等关于拆单的实证方法](https://arxiv.org/abs/1108.1632)。现有成交数据没有账户、母单与子单的对应关系，无法执行同一投资者与不同投资者的分解。

## 消元的完整形式

以白化坐标分拆 $`z=Up+Vq`$，记 $`m_P=U^T m,m_Q=V^T m`$，$`A=U^TWU,C=V^TWU,D=V^TWV`$，$`E(u)=\exp[-(I+bD)u/\tau]`$。从 $`\tau\dot z=bm-(I+bW)z`$ 得到

```math
\begin{aligned}
\tau\dot p(t)={}& b m_P(t)-(I+bA)p(t)-b C^T E(t)q(0) \\
 &+\frac{b^2}{\tau}\int_0^t C^T E(t-s) C p(s)\,ds
 -\frac{b^2}{\tau}\int_0^t C^T E(t-s)m_Q(s)\,ds.
\end{aligned}
```

因此 $`K(0)=b^2 C^T C/\tau`$，$`U^T W^2 U-A^2=C^T C`$。这个关系只在固定的同时投影模型下直接成立。verify.py 在额外的非零隐藏初值与非零细源例子上直接数值积分检验。若只改一个常数 b，通常无法同时补偿历史卷积和源项。第 7 页是消去细档的一次计算，没有假定存在跨时间尺度的普适流或不动点。
