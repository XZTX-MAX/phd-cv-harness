# PhD CV Harness

用论文、课题、作品集、工作经历和零散笔记制作博士申请学术简历，或把已有简历改成面向目标项目的申请稿。需要联系导师时，可以一起准备附简历的邮件。

## 调用技能

将本仓库下载或克隆到 Codex 技能目录，文件夹命名为 `phd-cv-harness`。确保 `phd-cv-harness/SKILL.md` 和同级的 `agents`、`assets`、`references`、`scripts` 都在。提供原始材料或旧稿即可。

**从材料制作**

```text
$phd-cv-harness 根据附件中的论文、实习记录和课程作品，制作一份申请计算机视觉方向博士的英文 CV。核对每项个人贡献和论文状态，交付 PDF 和可编辑源稿。
```

**升级简历与导师联系邮件**

```text
$phd-cv-harness 请根据目标课题组的招聘说明，升级这份博士申请 CV 和联系邮件。保留原有模板，突出最相关的研究，核对简历和邮件中的时间、结果和署名。
```

可以只做其中一项，也可以指定语言、页数、导师研究方向和输出格式。技能参考 [QS 2026 前 30 高校公开指南](references/qs30.md)，实际申请条件以目标项目当年的要求为准。

## 工作方式

- **已有 CV** 按项目重新选材、组织和改写，默认沿用原模板。可处理粘贴文本、Word、可检索 PDF 和多文件 LaTeX 工程。[升级与邮件示例](references/editing.md)
- **从零制作** 由助手读材料、辨认个人贡献、归并重复成果，整理成带出处的条目。无指定模板时可以生成可编辑 LaTeX 与 PDF，也可输出 Markdown。Word 稿由支持文档编辑的助手处理。[制作流程与示例](references/creation.md)
- **复核** 逐条回查数字、单位、作者顺序、角色和验证范围。脚本会提示可疑变化，语义和贡献归属由助手结合原始证据复核。使用虚构示例测试，个人材料和临时数据放在本地私有工作目录。

## 本地工具

需要 Python 3.9+。处理 PDF 时使用 `pdftotext` 或 `mutool`。生成 PDF 还需要 XeLaTeX、TeX Gyre 字体以及模板所用的宏包，中文稿另需 ctex 和 Fandol。以下命令在技能目录下运行。生成命令使用助手根据原始材料整理的本地配置，输出到新目录。

```sh
python -B scripts/audit_cv.py before.txt after.txt
python -B scripts/build_cv.py profile.json output
python -B scripts/build_cv.py profile.json markdown-output --format md
python -B -m unittest discover -s scripts -p "test_*.py"
```

退出码 0 表示脚本未发现需复核项，1 表示有提示需逐项检查，2 表示输入或运行错误。完整操作规则见 [SKILL.md](SKILL.md)。
