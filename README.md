# Mechanical Patent Drafter (机械专利撰写)

通过 WorkBuddy 技能系统，扮演资深中国专利代理师，按七阶段流程完成高质量机械领域发明专利申请文件的全自动撰写。内置 30+ 条质检规则，覆盖附图标记层级编号、术语混用检测、安装连接完整性、流体/运动描述精确性、功能性限定说明书支持等机械专利高频问题。

## 功能

- **全自动撰写**：权利要求书 → 说明书（背景→发明内容→附图说明→实施方式）→ 摘要
- **层级编号**：附图标记自动按父-子层级分配（1→11/12/13, 2→21, 3→31）
- **格式合规**：发明内容无标记、权利要求带括号、实施方式裸数字、附图标记顿号列表
- **30+ 质检规则**：术语混用、部件重名、运动描述、温度分区、安装连接、流体路径等逐条核对
- **Word 输出**：支持 `.docx` 生成

## 安装

将本仓库克隆到 WorkBuddy 的 skills 目录：

```bash
git clone https://github.com/liuxuran123/mechanical-patent-drafter.git ~/.workbuddy/skills/mechanical-patent-drafter
```

或通过 WorkBuddy 技能市场安装。

## 使用

在 WorkBuddy 对话中输入：
```
帮我写一份机械发明专利：[技术方案描述]
```

Skill 将自动触发七阶段流程：
1. 信息采集 → 2. 发明点确认 → 3. 查重分析 → 4. 初稿撰写 → 5. 优化扩展 → 6. 质检复核 → 7. 终稿输出

## 文件结构

```
mechanical-patent-drafter/
├── SKILL.md              # 技能主文件（含完整撰写规范+质检清单）
├── references/
│   ├── claim-templates.md    # 权利要求模板
│   ├── ipc-mechanical.md     # IPC 分类速查
│   ├── risk-checklist.md     # 驳回风险清单
│   └── workflow.md           # 七阶段详细说明
├── scripts/
│   ├── generate_docx.py      # Markdown→Word
│   └── generate_xml.py       # ST.36 XML 生成
└── assets/
    └── patent-template.md    # 申请文件框架模板
```

## 许可

MIT License
