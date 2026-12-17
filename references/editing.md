# 润色实例与文件交付

## 只用可以归属到本人的事实

下面均为教学示例。成稿使用申请人的实际记录，样例中的经历、数字和工具只用于说明写法。

- **团队中的个人贡献。** 原文 “Responsible for data analysis in a team project.” 若记录只证明为团队分析数据，可写 “Analyzed data for the research team.” 若另有证据表明本人将传感器信号按触发时间对齐并比较两个模型，可写 “Aligned sensor traces by trigger time and compared the two models on the same test runs.” 只有后一组证据足以支持方法细节。
- **工程验证。** “参与团队项目，在离线回放中比较两种故障检测方法，并记录每种方法的误报。” 可改为 “Compared two fault detection methods during offline replay and logged false alarms for each.” 团队拥有硬件平台并不能证明该方法已在硬件上验证。若原文写的是误报次数，保留计数含义，误报率还需要分母。
- **人文社科研究。** “I was responsible for coding interview transcripts using a codebook developed by my supervisor.” 可改为 “Coded interview transcripts using a coding scheme developed by my supervisor.” 保留编码框架的归属。若论文仍在撰写，把已经完成的分析写入研究经历即可。
- **论文状态。** “第二作者，已提交，有预印本。” 保留原作者顺序和题名，注明 “Preprint” 并附实际链接。若要说明审稿进度，可追加 “Manuscript submitted”。只有明确处于审稿中才可写 “Under review”。收到录用通知后才可写 “Accepted”。
- **压缩。** 先合并研究方向概述与项目条目中重复的任务，删除只出现一次且不能说明水平的自评分。项目条目说明个人贡献，论文栏目保留准确书目。若仍超页，压缩无关实习或课程描述，保留研究所用的方法、比较条件和结果。

## 同一经历如何面向不同课题

假设申请人写了同步脚本，用实验室已采集的三组数据比较两个估计器，并记录了负载变化时的误差。根据目标调整叙述重点，保留同一组事实和验证条件。

- **数据处理方向。** “Wrote a script to synchronize signals from three recorded experiments for a comparison of two estimators.”
- **建模方向。** “Compared two estimators on three recorded datasets and measured errors during load changes.”

若岗位强调实验台搭建或在线部署，这段经历能支持信号处理和模型评价。搭建、在线部署等能力需要另外寻找证据。只做语言润色时保留用户原有的叙述重点。

## 申请邮件

先判断邮件角色。用户拿来做素材的旧邮件只提取本人陈述的经历，忽略引用的他人履历、签名和转发链。用户要求升级邮件时，识别收件人、申请项目、入学时间、联系目的和附件。用户要求 CV 与邮件一起交付时，用同一份核实后的事实生成两份独立文本。

- 用主题点明申请目的与具体研究方向。有岗位编号或规定主题时照用。称呼依可靠的姓名和职称，缺少姓名时使用合适的团队或招生办公室称呼。
- 首段交代学术身份和联系原因。用一项真正相关的工作说明本人贡献，再写与课题组或岗位的联系。引用对方具体论文、研究或空缺前查实出处。没有依据时用申请人的研究问题说明兴趣。
- 结尾只提一个可回答的请求，例如是否考虑该方向的博士生。按实际情况提及附件、公开作品和签名。避免复述整份 CV。默认只提供可复制的主题与正文，发送须另有明确授权。
- 核对称呼、项目名、入学时间、作者顺序、成果状态、研究条件和附件名。简历写在审时，邮件也应使用相同状态。若渠道仅允许网申，说明正式递交路径。

**教学示例。** 假定申请人为工程硕士生，已核实导师研究方向为传感器数据质量，用户会随信附上简历。

> **Subject — PhD inquiry on sensor data quality**
>
> Dear Professor Lee,
>
> I am a master’s student in engineering studying how timing errors affect sensor data. I wrote a script to align signals from three recorded experiments and compared two estimators during load changes.
>
> Your group’s work on sensor data quality relates to a question I would like to pursue in a PhD. How can we distinguish errors caused by timing offsets from changes in the underlying system?
>
> Would you be open to supervising a doctoral project on this topic? I have attached my CV for context.
>
> Best regards,
>
> Alex Chen

## 交付与回读

- **粘贴文本或 Markdown。** 直接返回可用稿。保持原有标题层级和链接。全稿审校时可把原文与候选稿的可见文字写入本地临时目录，检查后不把中间文件混入交付。
- **LaTeX。** 确定主文件及其 `\input`、`\include` 等依赖。例如 Awesome-CV 工程中分别读取主文件、项目、教育、工作与出版物分文件。仅修改所需正文，保留宏、字体、类文件和链接目标，转义百分号等特殊字符。按工程指定引擎在副本目录编译。确认正常生成新 PDF，检查日志、超出版心、字体替换及每页视觉结果。交付可编译的完整修订工程和对应 PDF，用户只要补丁时按要求处理。
- **Word。** 在副本上使用原生段落、列表、表格及已有样式，保留链接。用户指定修订模式时生成实际修订。审校用最终显示状态，避免把被删除的旧文计入正文。渲染后检查分页和导出。默认交付修订后的可编辑稿。
- **仅 PDF。** 结合页面图像核实阅读顺序、多栏、连字、页脚与作者名单。扫描件优先用本地 OCR 并对照原图。缺少源文件时按要求给出可编辑重排稿或逐条替换文本，说明重建范围。系统只收表单时按字段输出并核对长度。

## 本地差异检查

路径相对于本技能目录。使用 Python 3.9+ 标准库。输入可为可检索 PDF（使用 `pdftotext` 或 `mutool`）或 UTF-8 的 `.txt`、`.md`。Word 和 LaTeX 优先使用渲染得到的文本版 PDF，必要时比较整理过的可见文字。脚本只读取本地文件，向标准输出写入 JSON。差异可能包含邮箱和链接，核查时留在本地。

```sh
python scripts/audit_cv.py original.txt revised.txt
python scripts/audit_cv.py original.pdf revised.pdf --max-pages 2 --require "Research Experience" --pairs edits.json
```

第二条命令是假设项目明确要求两页上限和该栏目名的示例。每个 `--require` 检查一段确定须出现的文本，区分大小写。纯文本无法验证页数。全文比对按词项计数，对顺序和归属不敏感。对涉及多项目、指标或状态的重写，优先用 `--pairs` 逐条核对，避免数字互换被总数掩盖。例如以下本地临时 JSON 数组。

```json
[
  {
    "id": "research-A",
    "before": "I compared two models using 12 offline runs.",
    "after": "Compared two models across 12 offline runs."
  }
]
```

每对摘录应分别在输入和输出中唯一出现，连续空白会合并。摘录重复时加上项目标题或上下文。删掉整段、拆段重排时人工对照来源与去向，按最终稿更新摘录后再运行。

- 退出码 0（`no_flags`）表示规则未命中。仍需回读事实、作者顺序、方向和前后逻辑。
- 退出码 1（`review`）列出数字、部分单位、月份、链接、论文状态、角色、验证场景、变化方向、限定语等变化以及适用的页数、必含文本和草稿标记。逐项分类为有据修改、格式差异、须恢复或待确认。中英翻译和版式改变可能产生合理提示。保留合理修改并简述依据。
- 退出码 2 表示输入、抽取或参数错误。先处理实际错误再复查。无法运行时，按上述项目逐条人工复核，并明确标注哪些项目尚未核实。

词项检查无法判断因果关系、论文本身的真实性、网页链接目标是否有效、近义改写的强弱或所有单位换算。可见文字中的链接与文件内真实超链接应分别核对。
