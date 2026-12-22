# Design references / 设计借鉴（2026-12-22）

Selected GitHub projects and their relevant public files were inspected to inform original management-specific instructions. Stars are not used as evidence of editing quality; the software below was not installed or executed. Design ideas were independently implemented; no external project code or published article text was copied into this round.

| 项目 | 学习内容 | 边界 |
|---|---|---|
| [blader/humanizer](https://github.com/blader/humanizer), [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh), [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | 通过具体反例识别空泛修饰、重复和刻意节奏，允许保留好句 | 普通文章的修辞禁忌不等于管理学规范；不以检测率为目标 |
| [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) | 原有学术保真底座、分层审查 | 本项目聚焦管理学，不照搬自然科学或海外基金模板 |
| [junbolian/Academic-Humanizer](https://github.com/junbolian/Academic-Humanizer/blob/main/academic-humanizer/scripts/check_revision.py) | 逐句变化、限制词和格式检查 | 限定词告警不能证明意思相同 |
| [Yila-AI/awesome-research-skills](https://github.com/Yila-AI/awesome-research-skills/blob/main/skills/sci-ssci-polishing/SKILL.md) | 改前证据账本、改后对照、分节复核 | 中译英为主要适用场景，非中文管理学语料标准 |
| [M1kasaYU/paper-expression-editor-skill](https://github.com/M1kasaYU/paper-expression-editor-skill) | 区分文体和段落承担的功能，语义审阅与事实审阅分离 | 不设固定压缩比例 |
| [Vale](https://github.com/vale-cli/vale), [AutoCorrect](https://github.com/huacnlee/autocorrect) | 可定位、有严重程度的局部规则与结构感知格式提示 | 本项目不增加对 Go/外部 CLI 的依赖 |
| [DawnJson/zh-paper-polish](https://github.com/DawnJson/zh-paper-polish), [HKUSTDial/Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills) | 先按体裁分流、再做表达与保真分离 | 部分文档为 CC BY-NC-SA；只借鉴一般方法，不复制内容；工科语料阈值不能直接迁移 |
| [binary-husky/gpt_academic](https://github.com/binary-husky/gpt_academic), [IA20201/academic-polish-skill](https://github.com/IA20201/academic-polish-skill) | 工具工作流、分学科/分章节的思路 | GPL 软件与不明确的文本语料只作设计参考，不并入代码 |
| [xiaofenggan01/aigc-reduce](https://github.com/xiaofenggan01/aigc-reduce) | 提醒核查事实前后是否一致 | 不采用检测分数优化、绕过检测或规避披露的流程 |
| [facebookresearch/EditEval](https://github.com/facebookresearch/EditEval) | 对不同编辑目标分别评估，冻结测试输入 | 英文指标不能自动衡量中文管理学写作质量 |

## 评估计划

保真和表达分开测试。保真回归由合成案例构成，覆盖数值、归属、限定、案例状态和引文语义，亦包括正常改写及段落调整。报告漏检和误拦；只有实际运行的测试才报告通过。当前测试验证字面门禁与人工/Agent 注释字段比较逻辑，不可据此宣称语义自动判定准确率或提升了论文录用率。

后续用隐去版本的冻结样本进行三组比较：基础模型直接改、上一版技能、新版技能。至少分层为理论假设、定量结果、案例证据、基金申请；由独立评阅者分别判断信息一致性、论证可追溯性、正式中文表达和作者声音，保留零改动选项。把规则开发样本和独立测试样本分开。没有足够样本时不宣称普遍效果。
