# 2025 年主要宏观数据与央行决议日

按 7 类指定公告筛选。events.csv 每行对应一项，date 为发布机构所在地的日历日期。按同名 UTC 日期整体剔除 00:00 至下一日 00:00 前的记录，重复日期取并集。全年 73 条、68 个不同日期，单独应用此表保留 297 个自然日。3 月 19 日、4 月 10 日、7 月 15 日、7 月 31 日、12 月 10 日各有两项。

| 事件代码 | 采用的公告 | 次数 |
|---|---|---:|
| US_FOMC | [美联储](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)例会决议日，取会议末日，排除规则不含纪要和 8 月 22 日长期战略书面投票 | 8 |
| JP_BOJ | [日本央行](https://www.boj.or.jp/en/mopo/mpmdeci/state_2025/index.htm)货币政策决定 | 8 |
| US_CPI | [美国劳工统计局 CPI](https://www.bls.gov/bls/news-release/cpi.htm)，逐期新闻稿见 CSV | 11 |
| US_NFP | [美国劳工统计局 Employment Situation](https://www.bls.gov/bls/news-release/empsit.htm)，逐期新闻稿见 CSV | 11 |
| CN_NBS_CPI_PPI | 中国国家统计局居民消费价格、工业生产者价格同日发布，合并登记 | 12 |
| CN_NBS_PMI | 中国国家统计局采购经理指数，2 月份报告于 3 月 1 日公布 | 12 |
| CN_NBS_ACTIVITY | 中国国家统计局经济运行和工业、零售等数据，含季度与年度发布，2 月不单发 1 月数据 | 11 |

按[美国劳工统计局修订说明](https://www.bls.gov/bls/2025-lapse-revised-release-dates.htm)和实际稿件处理联邦政府停摆。[9 月 CPI](https://www.bls.gov/news.release/archives/cpi_10242025.htm)和[9 月非农](https://www.bls.gov/news.release/archives/empsit_11202025.htm)分别在 10 月 24 日和 11 月 20 日公布。10 月两项均无独立新闻稿，其中机构调查的 10 月就业数据随 11 月报告发布。11 月非农和 CPI 分别在 12 月 16 日和 18 日公布。这里按最终公告日剔除，原计划但取消或延期的日期不作为对应事件处理。这一处理使用了事后日历。

## 中国数据核对

[国家统计局年度日程](https://www.stats.gov.cn/xxgk/sjfb/fbrcb/202412/t20241230_1957931.html)中采用项目 1、4、5、6。下列每个日期链接至少一份当日经济数据稿，同日多项合并时仅列代表。

- CPI 与 PPI　[01-09](https://www.stats.gov.cn/sj/zxfb/202501/t20250109_1958170.html)、[02-09](https://www.stats.gov.cn/sj/zxfb/202502/t20250209_1958646.html)、[03-09](https://www.stats.gov.cn/sj/zxfb/202503/t20250309_1958915.html)、[04-10](https://www.stats.gov.cn/sj/zxfb/202504/t20250410_1959261.html)、[05-10](https://www.stats.gov.cn/sj/zxfb/202505/t20250510_1959771.html)、[06-09](https://www.stats.gov.cn/sj/zxfb/202506/t20250609_1960094.html)、[07-09](https://www.stats.gov.cn/sj/zxfb/202507/t20250709_1960370.html)、[08-09](https://www.stats.gov.cn/sj/zxfb/202508/t20250809_1960635.html)、[09-10](https://www.stats.gov.cn/sj/zxfb/202509/t20250910_1961112.html)、[10-15](https://www.stats.gov.cn/sj/zxfb/202510/t20251015_1961520.html)、[11-09](https://www.stats.gov.cn/sj/zxfb/202511/t20251109_1961826.html)、[12-10](https://www.stats.gov.cn/sj/zxfb/202512/t20251210_1962015.html)
- 国民经济与月度数据　[01-17](https://www.stats.gov.cn/sj/zxfb/202501/t20250117_1958332.html)、[03-17](https://www.stats.gov.cn/sj/zxfb/202503/t20250317_1959012.html)、[04-16](https://www.stats.gov.cn/sj/zxfb/202504/t20250416_1959321.html)、[05-19](https://www.stats.gov.cn/sj/zxfb/202505/t20250519_1959864.html)、[06-16](https://www.stats.gov.cn/sj/zxfb/202506/t20250616_1960173.html)、[07-15](https://www.stats.gov.cn/sj/zxfb/202507/t20250715_1960414.html)、[08-15](https://www.stats.gov.cn/sj/zxfb/202508/t20250815_1960783.html)、[09-15](https://www.stats.gov.cn/english/PressRelease/202509/t20250915_1961179.html)、[10-20](https://www.stats.gov.cn/sj/zxfb/202510/t20251020_1961612.html)、[11-14](https://www.stats.gov.cn/sj/zxfb/202511/t20251114_1961852.html)、[12-15](https://www.stats.gov.cn/sj/zxfb/202512/t20251215_1962075.html)
- 官方 PMI　[01-27](https://www.stats.gov.cn/sj/zxfb/202501/t20250127_1958493.html)、[03-01](https://www.stats.gov.cn/sj/zxfb/202503/t20250301_1958837.html)、[03-31](https://www.stats.gov.cn/sj/zxfb/202503/t20250331_1959176.html)、[04-30](https://www.stats.gov.cn/sj/zxfb/202504/t20250430_1959521.html)、[05-31](https://www.stats.gov.cn/sj/zxfb/202505/t20250531_1959985.html)、[06-30](https://www.stats.gov.cn/sj/zxfb/202506/t20250630_1960283.html)、[07-31](https://www.stats.gov.cn/sj/zxfb/202507/t20250731_1960551.html)、[08-31](https://www.stats.gov.cn/sj/zxfb/202508/t20250831_1960937.html)、[09-30](https://www.stats.gov.cn/sj/zxfb/202509/t20250930_1961438.html)、[10-31](https://www.stats.gov.cn/sj/zxfb/202510/t20251031_1961740.html)、[11-30](https://www.stats.gov.cn/sj/zxfb/202511/t20251130_1961945.html)、[12-31](https://www.stats.gov.cn/sj/zxfb/202512/t20251231_1962218.html)

## 适用范围

该表按公告类别筛日，不参考币价涨跌或策略盈亏。没有覆盖突发政策、地缘冲突、交易所事故、币种公告、衍生品到期、清算潮或全部经济数据。公告前的交易也会被整日删去，公告后的跨日反应可能保留。不能由此认定已隔离外部消息或识别出纯粹的交易者信念。建议将日历筛选样本与全部日期并列比较。若只研究某一日内窗口，应说明该窗口与发布时间的先后关系。
