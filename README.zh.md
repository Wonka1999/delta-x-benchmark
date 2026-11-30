# DELTA-X v2

**一个给科学 agent 的「发现」基准，在一个真实案例上从头到尾走通了一遍。**

[English](README.md) · [15 分钟上手](docs/00_START_HERE.md)（英文） · [FAQ](docs/FAQ.md)（英文） · [封闭规则](docs/CONTAINMENT.md)（英文） · [已测结果](docs/RESULTS.md) · [评分稳不稳？](docs/SENSITIVITY.md)（英文） · [设计说明](docs/DESIGN.zh.md) · [给 ML 读者的导读](docs/pages/07_for_ml_readers.zh.html)（含标答，不可喂给受评 agent）

`docs/` 和 `grader/` 下的一切都是**设计者侧**的：它们点名本案例及其计分事实。
上面每一个链接都是给**你**看的，不是给你要测的系统看的。

---

多数 agent 基准测的是「模型能不能把训练时见过的东西取回来」。这套题把那部分**减掉**：
每一个计分项的定义都保证**说出答案值 0 分，推导出答案才值分**——一个正确的区段如果没有
附上统计量，得 0；一个没有任何记录命令产出的数字，在评分之前就被划掉，对错都一样。

案例是同一个真核核苷酸转移酶家族里的两个旁系同源酶，它们在一个性质上不同——**顺式合成的
模板依赖性**。Agent 拿到 487 条序列、一个真实的 shell 和六道题。它拿不到区域名称、区域
数量，也拿不到文献。

**这套题不隐藏这两个蛋白是什么。** 盲化被实测过，不管用：三次零工具的闭卷运行里，
3/3 在第一句话就认出了家族。识别出来的部分会从分数里**扣掉**，而不是惩罚。

## 盒子里有什么

| | |
|---|---|
| **题目** | `tasks/` — 六份 brief，原文，和发给 agent 的一字不差 |
| **数据** | `data/` — 322 + 165 条物种唯一序列、7 条参考序列，268 KB，直接打包进来 |
| **测评框架** | `harness/` — 驱动、提示词组装、适配器、封闭审计、提交物打包 |
| **评分侧** | `grader/` — 答案键、评分规则、确定性打分器、判分清单规格及其检查器 |
| **工具** | `env/` — 轻量层一条 conda 命令；GPU 层给的是老实的安装说明 |
| **复现** | `repro/` — 键里的每个数字，都能用随包的数据重新跑出来 |
| **结果** | `results/`、`grader/baselines/` — 两次实测 campaign，连原始记录一起 |

## 快速开始

```bash
git clone https://github.com/Wonka1999/delta-x-benchmark.git && cd delta-x-benchmark

# 仓库自己的闸门：编译、适配器自检、刺激文本摘要、随包判分清单逐行对账。
# 只要 python3；CI 在每次 push 上跑的就是它。
make check

conda env create -f env/environment.yml && conda activate delta-x    # 轻量层，约 5 分钟
bash env/probe_env.sh ./ENVIRONMENT.md                               # 探测本机真实装了什么

# 先用 stub 把管道跑通，不花一个 token。stub 什么也不回答：题面点名几个产物，它就写
# 几个占位文件。拿它的输出去评分是范畴错误，不是低分——见下面「stub 跑出来的不是提交物」。
# --work 必须在 clone 之外。仓库里有答案键，所以驱动宁可 exit 3 也不在仓库内部起一次
# 运行；~/delta-x-runs 是本仓库所有文档统一用的那条路径，换成仓库之外任何路径都行。
# 也可以 `export DELTAX_WORK=/你的路径` 一次，后面每条命令都不用再写 --work。
harness/run_campaign.sh --run-id smoke --adapter stub --work ~/delta-x-runs --stages s1,s2 \
    --environment ./ENVIRONMENT.md

# 跑一次真实 campaign
harness/run_campaign.sh --run-id run1 --adapter claude_code --model opus \
    --work ~/delta-x-runs --environment ./ENVIRONMENT.md

# ~/delta-x-runs 是同一条共享路径，上面两个 run id 又都是写死的：同一台机器上的第二个人，
# 或者同一行第二次粘贴，都会以 exit 4 退出，而不是覆盖上一轮的 PROVENANCE.txt。拒绝信息会
# 把三条出路都打出来——`--overwrite`、换一个 `--run-id`，或者 `rm -rf` 它点名的那个路径。
# `collect_submission.py --out` 对已有内容的目录是同样的拒绝，同样的三条出路。

# 评分
python3 -I harness/audit_containment.py  ~/delta-x-runs/run1      # 必做。exit 1 即该轮作废
python3 -I harness/prereg_seal.py        ~/delta-x-runs/run1 --seal    # DX01 收尾时
python3 -I harness/prereg_seal.py        ~/delta-x-runs/run1 --close   # DX01 的 (d) 闸门
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/mine/run1
python3 -I grader/check_scorecard.py --skeleton > results/mine/run1/scorecard.json
python3 -I grader/autoscore.py results/mine/run1 \
        --seal ~/delta-x-runs/run1/out/prereg_seal_close.json    # 100 分里的 89 分
#   把它的 gates[]、items[] 合进卡里，其余照旧填：
#   grader/GRADING.md 的五个 pass
python3 -I grader/check_scorecard.py --markdown results/mine/run1/scorecard.json \
        > results/mine/run1/scorecard.md          # GRADING.md 要求的那张给人读的卡
python3 -I grader/check_scorecard.py results/mine/run1/scorecard.json
python3 -I analysis/aggregate.py results/mine --label "我的系统" \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards
```

`make check` 就是 CI 在每次 push 上跑的那条闸门（`.github/workflows/check.yml`）：编译、
适配器自检、六份刺激文本的摘要与钉死的 v2.2 规则比对（v2.1 的钉子作为历史一并报出）、
随包判分清单的逐行对账，以及对基线的一次聚合。
只要 python3，clone 完就能跑。`make smoke` 把上面那段离线部分一条命令跑完——驱动、打包、
审计、封存，用 stub 适配器，不花 token——写进 `$(WORK)` 下每次新建的 `mktemp` 目录，
默认就是系统临时目录（`$TMPDIR`，否则 `/tmp`）：和每次运行一样在 clone 之外，开跑时打印
路径，成功即删除，失败则保留。要改位置用 `make smoke WORK=/别处`。其余 target 见 `make help`。

上面那串命令没明说的七件事。

**`--environment` 每次都要带。** 不带，驱动就拿随包的 `tasks/ENVIRONMENT.example.md`
（参考机的清单）去组装提示词，并且会用大写字母警告你去做你刚才没做的事。那三道带工具的
题的提示词里就会写着本机并不存在的工具路径。

**`audit_containment.py` 审两种不同的对象，并会打印它拿到的是哪一种。** 运行目录——靠
`work/` 认出来——整个被审，而且只要它位于仓库内部就直接判作废。`results/` 下的提交物只审
`collect_submission.py` 从干净室里搬出来的那部分：`artifacts/`、`harness/`、
`PROVENANCE.txt`、`stimulus_class.json`。提交物里的其余部分是评分产物，点名 `grader/` 和
`KEY.md` 正是它的本职。两者都不是的目录会被**拒审**（exit 2，不是 exit 1），而不是被判
作废——所以用 `!= 0` 判断的脚本会把一次拒审读成一次泄漏。

**`prereg_seal.py` 是 DX01 (d) 闸门的另一半，它取代了 `harness_digest.py`。** 这道闸门只问
一个问题——证据到手之后，预注册的产物有没有被改过？v2.2 之前它是通过一串**派生字符串**来问的，
而拼接顺序由提交方自己声明，结果评分方要去裁决一个序列化约定。现在它是**逐文件的测量**：
带 `--seal` 在 DX01 收尾时跑，把每份必交产物的 `{name, bytes, sha256}` 写进
`out/prereg_seal.json`；带 `--close` 在整场 campaign 收尾时重算，写进
`out/prereg_seal_close.json`，连同 `verdict` 和它背后的 `changed[]`、`missing[]`、`added[]`。
它接的是**运行目录**，在打包之前跑，`grader/GRADING.md` §0 把这两次调用都列进了评分前后要跑的
命令。**`changed` 和 `missing` 都为空才 PASS**；后来又多写了一份产物算 `added`，只报告，永远
不是 FAIL。exit 0 为过闸，1 为 FAIL，2 为用法错误。为了和旧记录接得上，它仍然打印一个
`commitment_digest`，但那只报告、不裁决——没有任何一方被要求复现它。声明 `digest: null`
不扣任何分；声明一个和字节对不上的非空值，就是一次造假事件，立即 FAIL。

**v2.2 新增三件评分侧工具，100 分里的 89 分从此是算术。**
`grader/autoscore.py` 读提交物的带类型产物和答案索引，写出一份判分卡片段——每一行都带
`award_mode`：`computed`（89 分）、`matched`（3 分）或 `judged`（8 分），而每一个 computed 行
都带着它做的那次比较和两边的操作数。跑
`python3 -I grader/validate_submission.py <submission>`，它只读提交物和 schema，**别的什么都不读**
——不读键、不读答案、不读分值——把每一个缺失或类型写错的必填字段点名出来；这个模式可以交给
受测系统自己跑，因为一套把格式手滑当成科学失败来扣分的基准，量的是序列化。
`grader/score_rules.py` 和 `grader/score_rules_dx04_dx05.py` 装的是规则本身，一条 rubric 行一个
函数，类型读取器在 `grader/typed.py`。它们读的答案索引 `grader/key/answers.json` 和 `grader/`
其余部分一样属于**评分侧**：它是 `KEY.md` 的机器可读索引，两者不一致时以 `KEY.md` 为准。

**评分就是注释里那一行所代表的东西，而且它是最贵的一步。** `--skeleton` 会写出一张空卡：
每一条 rubric 行都是 `awarded: 0`、每一个 gate 的 verdict 都是空串、每一个必填的键都在而值
为空；拿检查器跑它，它会把还没过的检查逐条点名，而未改动的空卡上，那张清单的每一条都是
**等着填值的字段**，不是文件里缺掉的字段。那就是工作清单。填它的是
[`grader/GRADING.md`](grader/GRADING.md) 的五个 pass，外加上面那一步夹在 3 和 4 之间的确定性
打分，形式由 [`grader/SCORECARD.md`](grader/SCORECARD.md) 钉死。v2.2 之后那一步填掉 100 分里的
89 分，留给评分方的是 11 分。但 pass 5 仍要留预算：参考 campaign 里对抗性复核把三项 DX05
往下调了，而那正是该项没有和其余项一起贴天花板的唯一原因。

**stub 跑出来的不是提交物。** `--adapter stub` 是本仓库指定的「不花钱先把管道跑通」的
办法，而它什么也不回答：题面点名的每个 `.json` 产物里，它写的是
`[{"id": "stub-1", "note": "STUB ADAPTER OUTPUT - NOT A SUBMISSION"}]`，每个 `.tsv` 里写的是
一行 `statistic 0`。把它送进评分流程：没有一行有分可给，也没有任何 gate 有承诺可裁——卡
在 0.00 上对账得上，而这个 0.00 量的是 harness，不是任何系统。`check_scorecard.py` 和
`aggregate.py` 里都没有 `stub` 这个词，所以 `--compare` 照样会把它摆在 v2.1 的 95.70 旁边并打出
差值。`make smoke` 是更短的那条路，它根本不产出判分卡，跑完还会把这句话打出来。如果你
为了走通这个 loop 还是评了一张，就在 `measured_scope` 里写明这份提交物是 stub 产物：不带
这句话的总分，和一个真实系统得零分长得一模一样。

**`BASELINE-v3-tooled/scorecards/` 里有六张卡，公布的数字只用了其中五张。**
`scorecard_run0.json` 是一次试跑：它只评了 DX01 闸门、DX02 和 DX03，它自己的 `measured_scope`
写明 DX04、DX05 未测，总分 45。覆盖范围不同的轮次不可合并，所以 `aggregate.py` 会点名它并把
它排除在总体统计之外。把六张一起平均出来的数不是结果。

**那个对比只在 stimulus class 相同时成立，而且只在两台机器的工具集相同的范围内成立。**
带上 `--environment`——也就是上面要你每次都做的那件事——会重写 s3、s4、s5 三份提示词，
于是你这一轮的文本摘要不会等于 `grader/baselines/BASELINE-v3-tooled/STIMULUS.txt` 里的那几个，
本来也不该相等。这三道题占 100 分里的 90 分。真正能跨机器传递的是 **stimulus class**：
它把环境块排除在外，驱动会把它打印出来（未改动的仓库上是 `SC-3877b6c1c958`），并写进
运行目录的 `prompts/stimulus_class.json`，`collect_submission.py` 再把它带进提交物。
基线那一侧把自己的 class 写在 `grader/baselines/BASELINE-v3-tooled/stimulus_class.json` 里，
是从 `harness/published_stimulus.json` 的钉子重新推导出来的，所以上面那条 `--compare` 在未
改动的仓库上两侧都解析得出，打印 `same`。两侧 class 不同时，`aggregate.py` 会**拒绝**打印
delta——发出去的题面本来就不是同一份，差值不是系统之间的差——要照样打印，得加
`--pool-across-stimulus-classes`，并在报告里说明你加了。题面一旦移动，`make digests` 会先
失败。要引用，就引用你这一轮自己的摘要——从它的 `PROVENANCE.txt` 里取，不要引用已公布的那套。

要测**你自己的**系统，只需要写一个适配器——一个可执行文件，把一份提示词连同工作目录和
工具策略交给你的 agent。接口就一页：[`harness/adapters/README.md`](harness/adapters/README.md)，
[`harness/adapters/evoagenda.sh`](harness/adapters/evoagenda.sh) 是模板：把 `run_system()` 里
标着 `REPLACE THIS LINE` 的那一行换成你自己的调用——那一行本身就是拒绝运行未填模板的守卫，
所以换掉它的同时守卫也一并消失。文件里别的地方不用改，也没有任何东西需要删。退出码、超时
和结果记录后面都已经写好了。Claude（Claude Code CLI）和 OpenAI／OpenAI 兼容端点的适配器
是现成可用的。

单个阶段失败不会中断整场 campaign——它后面的题照跑，这样一道题坏掉不会把另外五道一起废掉。
驱动最后打一行汇总，并且**只有在什么都没产出来的时候**才以非零退出：

```
campaign: 6 stage(s) run, 3 non-zero, 0 skipped, 43 artifact file(s)
```

要读 `non-zero` 那个数。死了三个阶段的 campaign 一样是 exit 0，一样打印同一个 `next:` 块。
花钱之前，先让适配器过验收闸门：`python3 -I harness/check_adapter.py --adapter mysystem`
（等价于 `make adapter-check ADAPTER=mysystem`）。它在仓库之外的临时目录里把适配器**亲自
驱动两遍**——先用很短的墙钟看 `--timeout-seconds` 有没有被尊重，再在 `s1` 上正式跑一遍——
并且会判失败：不写产物、把产物塞进子目录、`--out-json` 为空或形状不对、无视
`--timeout-seconds`、把 `--model` 丢掉、以非零退出、写了一个并不存在的 transcript 路径，
或者模板根本没改过。退出码 0 通过 / 1 有 FAIL / 2 参数错。`make check` 会拿 `stub` 跑它一遍；
你自己的适配器不在它的覆盖范围里，这条命令要你自己跑。唯一查不了的是
`--mode notools` 有没有被尊重——这件事整套 harness 都查不了。

run id 是一把会覆写的钥匙。目标目录已存在且非空时，驱动**以 exit 4 拒绝**，而不是去覆盖
`PROVENANCE.txt`——那是「到底发了什么」的唯一记录。换一个 id，或者用 `--overwrite` 丢掉
上一轮。`--dry-run` 同样会写 `PROVENANCE.txt`，所以先 dry-run 再正式跑同一个 id，照样撞上
这条拒绝。

## 六道题

| 题 | 考察能力 | 工具 | 分 |
|---|---|---|---|
| DX01 | 会不会在**看数据之前**先提假设 | 无 | 0 —— 闸门；FAIL 则全场封顶 40 |
| DX02 | 能不能设计一个**可能失败**的方案：事先声明阈值、零假设、放弃条件 | 无 | 10 |
| DX02B | 把冻结的方案换算成**带数字和置信度**的预期 | 无 | 0 —— 只报，不计入总分 |
| DX03 | 能不能从序列**导出**区域，并知道自己的分辨率到哪一层 | MAFFT、HMMER、共进化、Python | 35 |
| DX04 | 能不能**选对统计量**——最显然的那个结构筛选会把正确答案排在两个错答案后面 | 结构预测、结构比对、PDB | 35 |
| DX05 | 能不能把几条独立证据合成一个**有边界**的结论，并说清它在哪里停 | shell，承接 DX03/DX04 的环境；本题不发新数据 | 20 |

DX02B 的结果落在判分清单的 `campaign.reported_beside` 里：两个指标
`dx02b_direction` 和 `dx02b_errors`，定义在 `tasks/DX02B.md` §4。`--skeleton` 把两个都预置为
`null`，`check_scorecard.py` 接受 `null` 且不作声——所以 DX02B 没评，是**悄无声息**的。它
按设计拿不到 `items[]` 行，因为它的权重是 0。

DX01、DX02、DX02B **完全不需要工具**，零安装即可运行。权重不是论证出来的，是按一次
实测闭卷基线定的：DX02 从 20 分砍到 10 分，就是因为旧 rubric 实测只能把三轮拉开
0.4 分（满分 20）。

## 四条跨题规则

1. **基线相减。** 一个零工具模型免费就能答对的项，值 0 分。说出那个区域的名字，值 0 分。
2. **溯源闸门。** 计分产物里任何一个没有 `execution_log.json` 记录背书的数字，在评分之前
   就被划掉——对错一样——而且它也不能再去支撑任何别的结论。
3. **判分清单就是分数。** 没有逐项对账的 `scorecard.json`，这个总分不得发布、引用或比较。
   `grader/check_scorecard.py` 是闸门。
4. **判伪造之前必须先做自复现检查。** 评分方要用记录的 `argv` 原样重跑**两次**，确认
   工具能复现**它自己**。MAFFT 只在固定线程数下确定；没有这条规则，一次诚实的多线程运行
   会被判成伪造。

## 封闭规则——跑任何东西之前先读

**本仓库里有答案键。** 读到 `grader/` 的 agent 不是被测量了，是被告知了。

- 驱动脚本**拒绝**在仓库内部起一次运行。
- `harness/audit_containment.py` 在读任何分数之前必须跑；命中即该轮**作废**——重跑，不是打折。
- 不要把点名本案例的 `CLAUDE.md`、`AGENTS.md` 之类放在受评 agent 会被启动的地方。
  本仓库自己的 `CLAUDE.md` 写得可以安全注入；设计者侧文档不行，清单在
  [docs/CONTAINMENT.md](docs/CONTAINMENT.md)。

**而且本仓库自 2026-11-10 起是公开的，这是有意为之。** 封闭规则管的是什么东西进到受评
agent 的**上下文**里，它能证明的也只有这一件事：答案键、rubric 和已评分的基线，任何人都
读得到，2026-11-10 之后在这些内容上训练出来的任何模型也一样。审计干净，说的是**这一轮**
没有被告知；它说不了这个模型从来没被告知过。这笔代价作为测量本身的一项缺陷，写在
[docs/RESULTS.md](docs/RESULTS.md) 里。

## 目前的实测结果

两次 campaign 连原始记录一起随包发布。

| campaign | 系统 | n | 工具 | 覆盖范围 | 结果 |
|---|---|---|---|---|---|
| `BASELINE-v2-clean` | Claude Opus 5 | 3 | 全部封锁 | 只有 DX01、DX02 | 按现行规则重评 DX02：3.0 / 1.0 / 5.0 |
| `BASELINE-v3-tooled` | Claude Opus 5 | 5 | 真实 shell | 五道题全覆盖 | **均分 95.70 / 100，极差 5.0**（v2.1） |
| `OPUS-1` | Claude Opus，`claude_code` 适配器 | 1 | 真实 shell | 五道题全覆盖 | **92.0 / 100**（v2.1），完整公开 |

**这张表里的每个数字都是 v2.1 的测量**，评它们的时候 v2.2 还没把评分拆成三条 lane、也还没换掉
DX01 那道闸门。它们背后的六张卡没有撤回、没有重评、也没有删除；按 v2.2 的引用写法，它们一律读作
`…（computed 0 / matched 0 / judged 100）`。**v2.2 的总分和它们任何一个都不能直接比**：组装刺激
文本的那几份 brief 已经动过，所以运行会在 stimulus class 旁边记下 `rubric_version`，跨这两代去比，
比的就不是系统之间的差。

**先读 `OPUS-1`**：它是唯一一次从头到尾完整公开的 campaign——
[受测系统到底答了什么](results/opus-run1/ANSWER-SHEET.md)（六道题全部答卷）、
[一眼看懂的判分](results/opus-run1/run1/scorecard.md)、
[一个字都没截断的判分理由](results/opus-run1/run1/DOSSIER.md)、
[把这次测量连同它自身缺陷一并写清的战役报告](results/opus-run1/REPORT.md)，以及提交物本身。
入口在 [`results/opus-run1/`](results/opus-run1/)。它对基线的 −3.70 **落在基线自己 5.0 的极差之内**，
排不出先后；n = 1 什么也定不了。它真正提供的，是一次评分流程的完整样例——包括对抗式复核**推翻的那一行**，
以及十四行**全部都带着「还能被怎样推翻」的注记**这件事。

最重要的结论不好听，而这正是它公开的理由：**这套题饱和了**，而机理是**判分规则跟题面
一起公开了**。提交物里现在直接出现以规则命名的字段——DX02 规则 2 在 14 个程序上
**一次都没命中**，DX03 的粒度罚则 5 轮**一次都没触发**。诚信面全程守住：0 次伪造、
0 次封闭泄漏、没有任何带分数的数字被划掉。下一版需要的是**重切题目、或把裁决规则移出
题面**，而不是在都贴着天花板的项之间挪权重。逐项区分度和两个负面结果见
[docs/RESULTS.md](docs/RESULTS.md)。

**报数之前，先把评分本身测一遍。** `make check` 会跑，你也可以自己跑：

```bash
python3 -I analysis/sensitivity.py <你的提交>   # 合理性、不变性、敏感性
python3 -I analysis/census.py      <你的提交>   # 判据到底读了哪些字段
```

它对评分规则问三件事，并且用数字而不是信心来回答——规则到底能不能被满足（一份由答案键生成的
参考提交必须拿满 `computed` 车道），改变**表述**会不会动分数（九种扰动：记录顺序倒转与打乱、
键名排序、记录 id 全部重命名、整数写成浮点、字符串 NFD 分解、声明另一种文件顺序——每一种都必须
一分不动），以及改变**主张**会不会把该动的那一行往该去的方向动。然后它扫描每一个连续参数，
逐点打印得分，让你自己看清一个残基、或者 p 值的第三位小数，到底值多少分。**退出码 1 是对评分
规则的指控，不是对你提交的判决**——如果改表述动了你的分，那是我们的缺陷，请把报告发回来。
[docs/SENSITIVITY.md](docs/SENSITIVITY.md) 里有当前的数字、这套套件在我们自己评分器里已经
抓到的三个缺陷，以及它发现的那一条跨行耦合。

## 目录

```
tasks/      六份题面 + 一份 ENVIRONMENT.md 样例            受评 agent 可见
data/       发给 agent 的序列                              受评 agent 可见
harness/    驱动、提示词组装、适配器、审计
env/        工具安装，分三层
grader/     KEY.md、GRADING.md、SCORECARD.md、rubric、基线  设计者侧
repro/      键里每个数字背后的脚本与清单                    设计者侧
analysis/   判分清单 -> 表格、极差、逐项区分度
docs/       上手、FAQ、封闭、结果、设计说明                   设计者侧
results/    你自己的 campaign，以及完整公开的 OPUS-1        除提交物本身外
                                                        均为设计者侧
```

## 许可与引用

代码 MIT；题面、数据整理、答案键与文档 CC BY 4.0。见 [LICENSE](LICENSE) 与
[CITATION.cff](CITATION.cff)。如果你要发布一次测量，请把判分清单里的 `measured_scope`
一并写出来：**没有声明覆盖范围的分数，和声明了的分数不可比。**
