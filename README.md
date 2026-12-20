# 订单计价回归测试排序实验

在 Windows / CPython 3.12.14 下运行，无第三方依赖。解压后在本目录执行：

    python run.py
    python summary.py

run.py 重新生成 cases.csv、runs.csv，耗时约半分钟。请在副本运行以保留原始计时。summary.py 读取结果并计算剔除 M1–M3 后的均值和双缺陷检出次数。replay.csv 为课程版实际回放的脱敏结果。若有第七周原版 order_processor.py，放在同一目录再执行 python replay.py 和 python summary.py。公开仓库不分发课程源码；无该文件可完整运行排序与单故障实验，回放统计使用存档数据。

## 数据约定
- cases.csv 按从零开始的 id 排列，n 为每件 25 元的商品件数，split=1 表示拆成 1 与 n−1 件。GZ、SZ、BJ 分别为广州、深圳、北京。金额单位为元。lines 是无故障模型执行行号，detected 是与独立判定函数输出不同的单故障版本。
- D1、D2 分别模拟单行半价券失效和会员优惠覆盖已有折扣。M1–M3 分别翻转半价、会员、包邮等号，M4 固定券仅减 5，M5 半价改为减 40%，M6 取消工作日限制，M7 按原价包邮，M8 取消深圳包邮。
- runs.csv 每行是一个种子、方法、前 k 项。R 随机，L 新增执行行，P 新增参数值对，B 新增等值边界。按字母顺序依次比较增量，同分沿用洗牌顺序。ids 保存顺序，known、mutants 和 total 为检出的不同版本数。ms32 是生成 32 项的毫秒数，同一轮的四个前缀共享一次计时。计时及追踪行号可能因环境变化。
- replay.csv 的 active 来自单故障标签，diff 来自原程序与规则预期的比较。不得用 active 表示原程序能独立诊断根因。原程序与排序模型分离，模型仅覆盖指定计价子域。
- 算法背景 https://digitalcommons.unl.edu/csearticles/9/ 和 https://csrc.nist.gov/pubs/sp/800/142/final


## 补充复核与更强对照
在本目录用 CPython 3.12 执行 python check.py（无需第三方包或课程源码）。读取 cases.csv、runs.csv、replay.csv 和 history.csv，核对主实验前 8 条的版本数并生成 additional.csv。使用默认解释器，不要加 -O。若有课程原版 order_processor.py，可在副本执行 python check.py --trace 重新采集并覆盖 history.csv、replay.csv 和 additional.csv。history.csv 仅含用例编号与执行行号。课程文件 SHA-256 为 339056FB06C1DE02CCE70C59776923724B9CA25CC320E4C34AA3AD6BBD4B6668。
补充实验以课程原程序的历史行替换计价模型行。L+ 在剩余最大新增行数为零时清空行并集并重新选择，已选订单不回池。每种方法 50 轮，每轮 8 条。both 允许同一条订单同时检出 D1 与 D2；separate 要求分别存在只触发 D1 和只触发 D2 的不同订单。failures 是原程序偏离预期的订单数。输出的 rate 是比例，乘以 50 得轮数。参考结果为 L、L+、LP、LB、LBP 的 total 均值依次 5.92、5.12、6.40、8.34、8.58，separate 轮数为 25、0、42、23、17。
