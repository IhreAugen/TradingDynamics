# TradingDynamics

[研究计划](RESEARCH_PLAN.md) · [七页研究笔记](dyn/Dynamics.pdf) · [模型与数据说明](dyn/README.md) · [文献笔记](dyn/papers.md)

我们研究两个问题。订单流的持续性有多少能用交易记忆解释？在控制这种记忆后，交易者对另一侧未来判断的预期还有多少独立预测力？

## 当前证据

币安六个 USDT 交易对的现货与永续分钟数据，覆盖 2025 年 1 月至 2026 年 11 月。使用 BTC、ETH、SOL、XRP、BNB、DOGE。两个市场代表可观察的信息视角，未取得交易者身份及私人信念。

以最新一分钟两侧净主动买压为起点，加上两侧各自的指数加权历史，等待一分钟，预测后续 15 分钟永续净买压。下表为相对于预测零的样本外 $Q^2$，数值越大表示均方误差越小。

| 样本 | 原四阶 | 当前买压加慢变量 |
| --- | ---: | ---: |
| 2025 年 9–12 月，筛选后 | 2.073% | 2.432% |
| 2026 年 1–4 月 | 0.916% | 1.253% |
| 2026 年 5–10 月 | 1.146% | 1.583% |
| 2026 年 11 月，单独留出 | 0.794% | 1.379% |

10 分钟衰减时间来自探索。11 月没有重拟合。控制慢变量后，三阶相对二阶的 11 月增量为 −0.018 个百分点，95% 区间为 [−0.040, 0.006]。目前没有稳定的价格预测或扣除成本后的盈利证据。

[逐期对照](dyn/output/state_test.csv) · [11 月结果](dyn/output/november.csv) · [11 月分标的](dyn/output/november_symbols.csv) · [控制变量实验](dyn/controls.md) · [错时投影](dyn/forward.md)

## 复算

在项目根目录，使用 Python 3.12 和独立虚拟环境。

```bash
python -m pip install -r dyn/requirements.txt
python run.py
```

首次运行从[币安公开档案](https://github.com/binance/binance-public-data)下载缺失的月档，逐个比对原始 SHA-256，再核对 108 份快照的字段哈希。若访问受限或官方文件已变更，可直接使用原来的 Dynamics.zip，无须解压。

```bash
python run.py --archive /path/to/Dynamics.zip
```

- 已有快照时，用 `python run.py --offline` 完整复算。追加 `--data-only` 只做行情恢复与校验。
- 大体积行情、下载缓存及两张逐样本预测表不入 Git。复算会更新 dyn/output/ 下的结果。报告保留本次研究的固定数字。
- 仓库保留四份月档来源清单、历史筛选掩码、校验基准及 26 个结果表。PANEL.sha256 对每个快照的 op、cl、quote、buy、count 按此顺序拼接小端 float64 数据后计算，不是压缩文件哈希。
- [设计记录](dyn/design.md)和[11 月留出方案](dyn/holdout.md)记录了不同阶段看到数据的时间。继续探索时，11 月也已是看过的样本。
