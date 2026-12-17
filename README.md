# PhD CV Harness

一个基于 QS 2026 前 30 高校 CV 指南整理的 Codex 技能，适用于博士申请学术简历的润色、压缩、定向修改及复核。支持文本、Word、LaTeX 和可检索 PDF。具体申请要求以项目当年的官方说明为准。

## 在 Codex 中使用

将本仓库放到 Codex 的技能目录下，保留文件夹名称 `phd-cv-harness` 和内部目录结构。随后在 Codex 中调用。

```text
$phd-cv-harness 请润色这份博士申请 CV，保留原模板和已核实的事实。请给出修订稿、主要修改和待确认事项。
```

可以同时提供目标项目的官方申请页、研究方向、目标语言和页数要求。技能入口为 [SKILL.md](SKILL.md)，写作依据和示例见 [references](references/)。

## 本地差异检查

脚本使用 Python 3.9 及以上版本。检查 PDF 时还需要 `pdftotext`。

```sh
python scripts/audit_cv.py before.txt after.txt
python -B scripts/test_audit_cv.py
```

差异检查提示数字、单位、论文状态、角色和验证条件等变化。请结合原稿及申请材料核实每一处变化。逐条比对及页数检查的用法见 [改写与交付示例](references/editing.md#本地差异检查)。
