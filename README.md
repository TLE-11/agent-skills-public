# Agent Skills

**简体中文** · [English](README.en.md)

12 个中文技能，帮你和 AI 一起做工程决策、开发验证和技术研究。每个技能都给出具体的判断方法，可以单独阅读，也可以按任务配合使用。

## 先试一个例子

假设团队在做一份年度报告。登录由统一身份服务负责，开发者看到的测试账号都使用 `.com` 邮箱，于是想在报告页面再加一次后缀校验。

| 阶段 | 可以直接问 AI | 希望得到的判断 |
| --- | --- | --- |
| 方案 | 用 `design-review` 看看这个限制依据够吗？先别写代码。 | 找到谁负责验证身份，核实合法邮箱范围。样本不能证明只有一种后缀。 |
| 实现 | 用 `development-delivery` 检查这个判断会误拦谁，保留必要的鉴权。 | 用契约允许的另一种后缀和一个无权限账号验证，分别检查误拒和误放。 |
| 复盘 | 用 `code-walkthrough` 带我读懂从登录到查看报告的代码。 | 指出每一步拿到什么证据，在哪一层决定能否访问，怎样复现。 |

## 选择技能

| 场景 | 技能 | 适合解决的问题 |
| --- | --- | --- |
| 工程 | [development-delivery](skills/development-delivery/SKILL.md) | 从需求、反例和实现到独立验收，排查同类 Bug |
| 工程 | [git-delivery](skills/git-delivery/SKILL.md) | 选择目标分支，整理提交，核对评审版本 |
| 工程 | [release-watch](skills/release-watch/SKILL.md) | 只读观察发布，区分部署完成和业务生效 |
| 设计 | [design-review](skills/design-review/SKILL.md) | 找出会改变决策的前提和替代方案 |
| 研究 | [technical-research](skills/technical-research/SKILL.md) | 核对论文、文档和开源实现中的技术主张 |
| 研究 | [experiment-design](skills/experiment-design/SKILL.md) | 设计对照实验，判断回放或压测是否可比 |
| 研究 | [data-analysis](skills/data-analysis/SKILL.md) | 对齐指标、样本和统计范围，识别缺失数据 |
| 研究 | [research-logic-review](skills/research-logic-review/SKILL.md) | 检查研究问题、论证、实验和结论是否衔接 |
| 学习 | [code-walkthrough](skills/code-walkthrough/SKILL.md) | 从一次调用读懂实现和设计取舍 |
| 学习 | [technical-notes](skills/technical-notes/SKILL.md) | 将查证结果整理成能复用的笔记 |
| 复盘 | [work-review](skills/work-review/SKILL.md) | 区分个人决策、协作分工和实际结果 |
| 表达 | [shuorenhua](skills/shuorenhua/SKILL.md) | 用清楚自然的语言解释技术问题 |

## 使用

先阅读要用的 `SKILL.md`。可以直接把它作为任务说明，或将对应的完整目录复制或链接到客户端识别的技能目录。保留目录内的脚本和参考文件，按需安装关联技能。

下面示例在 macOS 或 Linux 的仓库根目录运行，只安装一个技能。将 `name` 换成需要的目录名。已有同名目录或链接时跳过，不覆盖本地版本。

```sh
name=design-review
dest="$HOME/.agents/skills"
mkdir -p "$dest" &&
  test -f "$PWD/skills/$name/SKILL.md" &&
  if [ ! -e "$dest/$name" ] && [ ! -L "$dest/$name" ]; then
    ln -s "$PWD/skills/$name" "$dest/$name"
  fi
```

Codex 和 Antigravity 可共用 `~/.agents/skills`。若客户端未识别共享目录，可按配置将 `dest` 换成 Codex 的 `$HOME/.codex/skills` 或 Antigravity 的 `$HOME/.gemini/config/skills`，同一客户端避免重复安装。链接安装后保留仓库位置，在新会话中核对技能列表。

- `development-delivery` 处理 Git 操作时需同时安装 `git-delivery`。从 `design-review` 转入实现也会用到 `development-delivery`。
- `release-watch` 转入排障时需 `development-delivery`，分析指标时按需配合 `data-analysis`。设计对照实验可加装 `experiment-design`。

## 能力和授权边界

- 这些文件提供工作方法。独立测试和评审需要客户端支持独立会话，缺少能力时明确未完成项。只看方案、只读排查都不授权修改或发布。
- 仓库不安装全局规则、后台服务或 Git 钩子。报告位置、模型选择、分支和评审方式由使用者及项目决定。不要把密钥或真实用户数据写进共享材料。
- [Git 检查脚本](skills/git-delivery/scripts/check_delivery.py) 使用 Python 3 标准库和 Git。已有 PR/MR 或项目指定目标时传 `--target <目标分支>`，否则查询远端默认分支。脚本获取目标分支、更新远端跟踪引用，检查基线、提交数和差异格式，不会推送。离线运行脚本测试可用 `python3 -B -m unittest discover -s skills/git-delivery/tests`。

## 许可

[Apache License 2.0](LICENSE)
