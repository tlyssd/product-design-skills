# 规格 JSON 结构

`scripts/build_mock.py` 的输入格式。照抄下面的结构改内容即可。

## 完整示例

```json
{
  "title": "打卡之后",
  "intro": "完成的一刻是峰值，不是终点。用户此刻有三种真实状态，必须都接住，但只能有一个主动作。",
  "screens": [
    {
      "status": "21:47",
      "eyebrow": "12月7日 · 周一",
      "h1": "今天，一件事",
      "note": "连续 13 天",
      "noteWarm": true,
      "art": { "type": "tree", "seed": 20261207, "leaves": 49, "fresh": 4 },
      "sheetHeight": 414,
      "sheetTitle": "今天完成了",
      "sheetSub": "不用规划全年。选一件今天就能做完的，做完才算。",
      "done": { "title": "今天完成了", "sub": "第 13 天 · 叶子 48 → 49" },
      "body": "<div class=\"pills\"><div class=\"pill\">太轻了</div><div class=\"pill on\">刚好</div><div class=\"pill\">有点重</div></div>",
      "primary": "收工，明天见",
      "secondary": ["再做一件 · 3 分钟", "记一句"],
      "caption": {
        "title": "状态一 · 打卡后的主界面",
        "text": "主动作是收工，另两条出路藏在下方不抢戏",
        "risk": "不这么做的话：完成即死路，次日靠记忆回来。"
      }
    }
  ]
}
```

## 字段说明

### 顶层

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` | 否 | 页面大标题，显示在设计稿上方 |
| `intro` | 否 | 一段引导文字，解释这组屏在解决什么 |
| `screens` | 是 | 屏幕数组，1–4 屏最合适。480px 容器内 4 屏会挤压，建议 3 屏 |

### screen

| 字段 | 必填 | 说明 |
|---|---|---|
| `status` | 否 | 状态栏时间，默认 `09:41`。用它暗示场景（`21:47` 是晚上，`07:12` 是早上） |
| `eyebrow` | 否 | 顶栏上方的小字，放日期和阶段 |
| `h1` | 否 | 顶栏主标题 |
| `note` | 否 | 顶栏右侧的短标注，如「连续 13 天」「98 片叶子」 |
| `noteWarm` | 否 | `true` 时标注用赭石色（用于连续天数、成就类正向数字） |
| `art` | 否 | 顶部插图，见下表。省略则不画 |
| `sheetHeight` | 否 | 三种取值：数字＝固定 px（380–480，抽屉从底部顶起）；`"auto"`＝高度由内容决定，抽屉自底部向上长；`"fill"`＝**没有可视化层时用**，取消抽屉样式（无抓手／无圆角／无阴影），内容从标题下方直接排版并铺满到屏底。**`art` 为 `none` 时用 `"fill"`** |
| `sheetTitle` | 否 | 抽屉标题 |
| `sheetSub` | 否 | 抽屉副标题，可含 `<b>` 强调 |
| `done` | 否 | 勾选成功块 `{title, sub}`，会在抽屉内容顶部插入绿底对勾 |
| `body` | 否 | 自定义 HTML 片段，见下方「可复用组件」 |
| `primary` | 否 | 主动作按钮文案。一屏只能有一个 |
| `primaryGhost` | 否 | `true` 时主按钮用浅底描边样式（用于次要场景，慎用） |
| `secondary` | 否 | 次出路文案数组，最多 2 个，自动用竖线分隔 |
| `caption` | 否 | 屏下方说明 `{title, text, risk}`，`risk` 会显示为赭石色 |

### art

| type | 参数 | 用途 |
|---|---|---|
| `tree` | `seed` 数字、`leaves` 叶子数 (1–49)、`fresh` 最新几片为赭石色、`hollowTop` 布尔 | 成长树。同一 seed 形状恒定，适合表达「同一棵树在变化」 |
| `forest` | `seed`、`leaves` | 三棵树组合（两大一小），用于满级/毕业场景 |
| `sprout` | 无 | 一株小苗，用于 D0 第一次打开 |
| `none` 或省略 | — | 不画插图，抽屉上移 |

**重要**：`seed` 固定时树的形状不变，只有叶子数量变化。这正是「同一棵树的成长」需要的视觉效果。不同 seed 得到不同形状的树，用于森林里的其他树。

### 可复用 body 组件

直接把这些 HTML 字符串放进 `body`：

```html
<!-- 单选列表 -->
<div class="opt on"><div class="rd"></div><div><div class="o-t">每天读 20 页书</div><div class="o-s">约 25 分钟 · 适合晚上</div></div></div>
<div class="opt"><div class="rd"></div><div><div class="o-t">每天走 6000 步</div><div class="o-s">约 40 分钟</div></div></div>

<!-- 三档难度 -->
<div class="pills"><div class="pill">太轻了</div><div class="pill on">刚好</div><div class="pill">有点重</div></div>

<!-- 周视图（实心/空心/描边三态，不靠颜色区分） -->
<div class="wk"><div class="dots">
  <div class="d full"></div><div class="d full"></div><div class="d broke"></div>
  <div class="d today"></div><div class="d broke"></div>
</div><span class="lg">实心已完成 · 空心未到</span></div>

<!-- 微任务卡片 -->
<div class="mini"><div class="tg">额外 · 不计入主线</div><div class="tt">标题</div><div class="mm">副说明</div><div class="why">为什么是这件</div></div>

<!-- 引述（用于「昨天你写的是」） -->
<div class="quote"><i>昨天你写的是</i><p>「内容」</p></div>

<!-- 单行输入 -->
<div class="input"><p>已输入的内容<span class="ph">…</span></p><span class="cnt">38 字</span></div>

<!-- 里程碑提示 -->
<div class="milestone">SVG图标<div><div class="mt">标题</div><div class="ms">说明</div></div></div>

<div class="divider"></div>
```

## 常见错误

1. **`art` 为 `none` 却用了数字或 `"auto"` 的 `sheetHeight`** → 上半屏留出一大片死白（`"auto"` 也会，因为抽屉只按内容长）。必须用 `"fill"`。
2. **`sheetHeight` 数字给小了** → 内容溢出被裁切。出图后检查底部是否有截断。
2b. **`"fill"` 下内容太少** → 下方会空一块。这不是 bug，是产品信息不足的信号：真机上这块应该有历史、统计或列表。别用拉高按钮来填空。
3. **一屏放了两个 `primary`** → 结构上不支持，且违反红线。第二个出口用 `secondary`。
4. **`art.seed` 每次随机** → 树形状跳变，看起来像不同产品。固定 seed。
5. **忘了 `--then-shot`** → 只生成 HTML 没生成图片。
6. **`leaves` 超过 49** → 树已长满，应该转 `forest`。

## 出图检查清单

每次生成后必须真的看一眼 PNG，重点查：

- [ ] 抽屉顶部没有被顶栏标题压住
- [ ] 抽屉底部最后一个按钮没有被裁切
- [ ] 没有大片空白（`art: none` 时最容易出现）
- [ ] 主按钮视觉重量明显大于次出路
- [ ] 三屏之间的字阶、间距、圆角看起来是同一个产品
