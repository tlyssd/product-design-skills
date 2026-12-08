# 产品构建技能库

为产品设计/构建工作准备的 Agent Skills 集合。

每个技能是一个独立目录，含 `SKILL.md`（开放标准，已捐给 Linux 基金会下属 AAIF），可用在 Codex、Claude Code、Cursor、WorkBuddy 等支持该标准的工具里。

---

## 已收录

### checkin-product-designer · 打卡产品设计师

判断「打卡 / 习惯养成 / 计划目标类 App」该怎么设计的技能。

不美化界面，回答的是更根本的问题：**什么时候该给用户什么。**

比如：打卡完成后该给几个按钮？断签那天该说什么？用户第 3 天为什么不来了？「我想做个树成长的产品」这句话里，缺的是什么？

**核心主张：**

- **「树 / 森林 / 金币」是层，不是产品。** 层只能放大动机，不能创造动机。
- **生死点是第一次断签，不是第一天。** 而且是静默流失：用户不卸载，只是再也不打开。
- **打卡后只给一个出口是死路。** 至少三个分支，但只有一个主动作。
- **不允许用负向激励。** 红字警告、排行榜末尾示众触发的是回避，不是靠近。
- **满级不是终点。** 树长满了要有森林。

→ [查看详情](./checkin-product-designer/)　|　[下载 zip](./checkin-product-designer.zip)　|　[体验说明](./技能体验说明.md)

**只做 C 端。** B 端管理后台、企业内部系统不适用——那里的判断基准是反的（考勤里归零是对的）。

```bash
# 安装
git clone https://github.com/tlyssd/-product-construction.git
cd -- -product-construction/checkin-product-designer
./install.sh
```

---

## 结构约定

```
.
├── <skill-name>/          # 每个技能一个目录
│   ├── SKILL.md           # 必需：YAML frontmatter + 指令正文
│   ├── install.sh         # 可选：一键安装
│   ├── references/        # 可选：按需加载的详细资料
│   ├── scripts/           # 可选：确定性脚本
│   └── assets/            # 可选：模板、示例数据
├── <skill-name>.zip       # 打包好的离线分发包
└── README.md              # 本文件
```

**为什么拆 references：** SKILL.md 常驻上下文，references 只在需要时读取。装很多技能也不炸上下文，这是 Agent Skills 和普通 prompt 的本质区别。

---

## License

各技能独立授权，见其目录内的 LICENSE。
