# 更新日志

本文件按 [Keep a Changelog](https://keepachangelog.com/zh-CN/) 的格式记录变更。

## [1.1.0] - 2026-12-18

### Changed

- 仓库与技能更名为 **k12-parent-kit**（K12 Parent Kit）——更易被 GitHub 检索（k12 / parent / kit）；旧链接自动重定向
- README 图文化：顶部横幅 `assets/banner.svg`、五场景图 `assets/five-scenes.svg`、工作流图 `assets/flow.svg`
- `SKILL.md` frontmatter `name` 同步改为 `k12-parent-kit`

## [1.0.0] - 2026-12-18

### Added

- 初版发布：K-12 家长协同技能包
  - `SKILL.md`：四条铁律、场景路由表、五件事做法（家长群沟通 / 成长报告 / 家长会发言 / 学习计划 / 亲子活动）、输出规范、红线、8 项交付闸门
  - `references/01-家长群沟通话术.md`：班级群 10 个场景 + 私聊老师 12 个场景 + 四段式模板 + 发送前自检
  - `references/02-成长报告模板.md`：六段结构、孩子版/家长版对照、填空模板、A4 打印 HTML 模板
  - `references/03-家长会发言与提问.md`：家长代表发言五段结构 + 完整范例 + 参会提问清单 + 被点名 30 秒应急
  - `references/04-学习计划方法.md`：开工四问、五级计划、ABC 三档任务、If-Then 卡、断签处置、假期计划
  - `references/05-亲子活动库.md`：每天 10 分钟小仪式、每周家庭活动、半天/假期活动、家庭会议流程、关系修复
  - `references/06-学段适配与红线.md`：小学低年级到高中四学段适配表、心理危机转介口径、红线
  - `examples/`：家长群回复、成长报告两份完整成品示例
  - `scripts/check_words.py`：家长话术自检脚本（15 类"炸雷话"+ 替换句；`--selftest` 17 条断言）
