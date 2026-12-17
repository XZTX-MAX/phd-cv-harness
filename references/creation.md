# 从材料制作博士申请 CV

## 先读材料，再确定应写什么

用户可以只提供一种材料，也可以将论文、课题、项目文档、工作记录、个人网站和口述经历混合提供。直接阅读其指定材料，按来源记录文件、页码或段落、时间、申请人身份、可使用的事实和不确定处。用户的明确自述也可以作为依据。不要要求用户复述已经能从材料中读出的内容。

| 材料 | 提取和判断 |
|---|---|
| 学籍、成绩单、证书 | 使用学校认可的英文名称、学位名称及专业，区分毕业、在读和预计完成。保留成绩分制与排名范围。优先保留与申请方向相关的高级课程。 |
| 论文全文、录用信、预印本、会议材料 | 对照署名页、贡献声明和编辑通知。摘要与结果可说明团队发现，个人工作需来自可归属的贡献说明或用户陈述。核对本人姓名变体、顺序、共同一作标记和成果状态。 |
| 课题、开题报告、实验记录、代码和毕业设计 | 从问题、方法选择、本人操作、实验对象和阶段产出取材。分清立项、执行、复现与验证。标出基线、样本范围及验证条件。计划书只能支持拟开展的工作。 |
| 工作或实习、项目周报、经历邮件 | 记录雇主、实际岗位、时间、本人解决的问题、工具及交付物。优先选可迁移的分析、设计、协作与评估能力。保留企业研发与学术研究各自的背景。 |
| 软件、艺术、设计、数据集和其他作品 | 记录作品名、媒介或技术、个人环节、用途、年份和用户允许公开的链接。团队作品标明分工。区分完成、展示、上线与获奖。 |
| 教学、奖项、资助、志愿活动、专利等 | 按方向保留能说明训练、指导能力或同行认可的条目。分别核对主讲与助教、个人与团队、专利申请与授权。 |

同一课题跨多份材料时，按题名、作者、日期和标识符对齐。同一论文的不同版本合并，按可核实的当前状态引用。研究栏解释研究过程，论文或作品栏给出可查记录。若只有一篇多人论文且无法确定哪位是申请人，先整理书目信息和团队发现，询问署名及贡献后再写个人条目。

## 组织成稿

1. 按本次申请最看重的能力挑选经历。若没有指定项目，从有连续证据的研究问题归纳主线。保持不同学科的表达习惯。研究兴趣只使用本人表述或经材料明确支持的方向。
2. 对于早期申请人，通常以姓名与有效联系信息、教育背景、研究经历、相关成果为主。相关工作、作品、技能、奖项和教学按价值排序。缺少正式论文时可将代表项目、毕业设计或作品集提前。所有实际技能应能落到经历或用户的明确说明。
3. 先撰写可直接交付的文字，再排版。每个重点条目让读者看见研究问题、本人做法和有依据的结果。团队已有的仪器、他人完成的工作或目标实验室使用的技术不能自行写成个人技能。
4. 材料不完整时仍生成可核实部分。缺姓名、联系方式、教育信息、作者身份或关键日期时，说明稿件状态，集中列出少量决定性问题。缺项、内部标签、可疑数值和编造的示例不进入简历。
5. 有指定模板时，将已核实的正文填入副本并按 [对应格式回读](editing.md#交付与回读)。用户只要正文时直接给出文本。无指定版式时可使用下方本地工具交付可编辑 LaTeX 与 PDF。Word 请求使用原生可编辑段落和列表。

## 本地生成与逐条校验

由助手在本地临时目录整理 UTF-8 JSON。路径以 JSON 所在目录为准，仅关联本次允许读取的材料。以下是可复现的虚构示例。真实任务用申请人原始摘录，不能把自己生成的简历倒填为来源。

把以下内容视为用户提供的 `notes.txt`。

```text
Alex Chen, alex@example.invalid
MSc in Engineering, Example University, expected 2027.
I aligned signals from 3 recorded experiments and compared 2 models offline.
```

对应的 `profile.json` 如下。

```json
{
  "evidence": {
    "bio": {"file":"notes.txt", "quote":"Alex Chen, alex@example.invalid"},
    "degree": {"file":"notes.txt", "quote":"MSc in Engineering, Example University, expected 2027."},
    "study": {"file":"notes.txt", "quote":"I aligned signals from 3 recorded experiments and compared 2 models offline."}
  },
  "header": {"name":"Alex Chen", "contacts":["alex@example.invalid"], "refs":["bio"]},
  "sections": [
    {"title":"Education", "entries":[
      {"title":"MSc in Engineering", "detail":"Example University", "date":"Expected 2027", "refs":["degree"]}
    ]},
    {"title":"Research Experience", "entries":[
      {"title":"Sensor signal alignment", "bullets":["Aligned signals from 3 recorded experiments and compared 2 models offline."], "refs":["study"]}
    ]}
  ]
}
```

- 每个来源键对应一个原文片段。支持本地 TXT、Markdown 和可检索 PDF。Word、网页、图像或对话可先在本地提取必要的原文，保留来源位置并核对转写。原始申请材料和中间 JSON 仅作核查使用。
- `header` 使用姓名与联系方式列表。每个栏目用 `title` 和非空 `entries`。各条目使用标题，另可用 `date`、`detail`、`bullets` 以及公开作品地址 `url`。姓名栏及每条经历都通过 `refs` 指向一个或多个片段。只写有依据的字段。缺少抬头资料时可省略姓名或联系方式，交付为草稿。
- 编辑已有 CV 时默认沿用用户原稿。仅在需要重新排版、从混合材料重建或没有原稿时使用生成器。所有文字来自助手阅读材料后的选材与撰写，脚本负责原文定位、差异提示与排版。

从技能目录运行，真实任务请改用本地材料路径及新的输出目录。

```sh
python -B scripts/build_cv.py profile.json output
python -B scripts/build_cv.py profile.json draft --format md
```

默认使用 XeLaTeX 生成 `CV.tex` 和 `CV.pdf`，依赖 TeX Gyre 字体和标准 TeX Live 宏包。中文另用 ctex 与 Fandol。PDF 回读使用 `pdftotext` 或 `mutool`。只有在项目或用户给出页数上限时附加 `--max-pages N`。可用 `--format tex` 只生成源码，或用 `--format md` 输出 Markdown。输出目录须为新目录，便于保留历次稿件。

退出码 0 表示未触发脚本提示，1 表示已生成需复核的草稿，2 表示输入、取证或构建失败。按照报告定位栏目和条目，逐个核对新增数字、论文状态、限定词、署名及角色。语言转换可能产生合理提示。修复事实或版面问题后再生成。不要为了消除提示而修改源材料。逐字核对人名、机构、作者顺序、隐含的因果关系和成果归属，再按主技能验收。
