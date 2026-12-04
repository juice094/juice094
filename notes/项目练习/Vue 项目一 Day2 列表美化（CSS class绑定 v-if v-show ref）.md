---
title: "Vue 项目一 Day2 列表美化（CSS / :class / v-if / v-show / ref）"
date: 2026-10-09
tags:
  - 项目
  - vue
---
# Day 2 · 列表美化（CSS / :class / v-if / v-show / ref）

> 项目一 · 在线考试系统 · Day2（第 2 单元）
> 配套工程：`day2/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day2/讲义.md`。**2026-10-15 按教师包统一口径重建**——原蒸馏稿（微信课件 《Day2-列表美化-课件.html》 版）把小节散文压缩了（如「CSS 基础」5.7KB→2.3KB），本次正文改用讲义全文、保留原 13 坑速查表，并补齐「今日配套检查点工程」。

---

## 写在前面：后端同学先对个坐标

上一单元把列表写出来了，本单元给它"穿衣服"——用 CSS 三件套（选择器 / 盒模型 / flex）把列表排成卡片，用 `:class` 做导航高亮，用 `v-if` / `v-show` 做空状态与加载提示，建立"**class 不是写死的，是算出来的**"这个直觉。

| 前端 | 后端类比 |
|---|---|
| CSS 给页面化妆 | 给页面套主题样式表 |
| CSS 选择器 | Thymeleaf 的 `th:classappend`——但 CSS 是"按规则批量命中"，不是"一个标签一个标签设" |
| `padding` / `margin` | 数据库表的 cellPadding / 表格之间的间距 |
| `:class` 动态绑定 | `th:classappend="${path == '/'} ? 'active' : ''"`（按状态字段拼 class） |
| `<style scoped>` | `@Transactional` 加限定——本组件内生效，不扩散 |
| `v-if` / `v-show` | JSP 的 `<% if (x) { %>…<% } %>`：前者那段 HTML 根本不输出，后者先输出再切 `display` |
| `ref` 响应式变量 | Service 里被监听的 `private boolean loading` 字段——一变，视图自动重算 |
| box-sizing 超额宽度 | 算好的 `width: 200px` 实际占 242px（含 padding/border）——后端同学最熟悉的"我算好的宽度怎么变了" |

区别：Thymeleaf 在**服务端**拼字符串，Vue 在**前端响应式**地拼——数据一变，class 自动重算，不用刷新页面。

**本日标签**：CSS 卡片三件套 / scoped 隔离 / `:class` 动态绑定 / v-if vs v-show / ref 响应式

---

> 项目一《在线考试系统》第 2 个教学单元：上一单元把列表写出来了，本单元给它"穿衣服"。
> 后端类比（帮你快速对上）：CSS ≈ 给页面套主题样式表；`:class` 动态绑定 ≈ 根据后端返回的状态字段，给标签拼不同的 class。

## 今日目标

1. 用 CSS 三件基础（选择器 / 盒模型 / flex）把考试列表排成卡片。
2. 用 `v-bind`（`:class`）做导航"当前页高亮"。
3. 用 `v-if` / `v-show` 做空状态与加载提示。
4. 搞清楚 `scoped` 样式为什么不会污染别的页面。
5. 建立"数据驱动 class"的直觉——class 不是写死的，是算出来的。

## 核心知识点

### 1. CSS 基础：选择器 / 盒模型 / flex / hover

**是什么**：CSS 是给 HTML 标签"化妆"的语言。Vue 里样式写在 `.vue` 的 `<style scoped>` 里（`scoped` 表示这些样式只对当前组件生效，不污染别的页面）。

**为什么**：上一单元写出来的列表是浏览器默认的丑样式——黑字、下划线链接、无间距。后端同学做项目也知道，接口跑通只是第一步，界面能不能看是另一回事。本单元把列表排成整齐卡片。

**什么时候用**：只要页面要"好看一点"，就写 CSS。后端同学别上来就引 UI 组件库——先手写几行 CSS 建立手感，后面用组件库才知道它帮你省了什么。

**常见误解**：
- 误解一：CSS 是"前端美工"的事，后端不用学——错。你做的后台管理系统，90% 的调优是 CSS 微调，不学写不出来。
- 误解二：`<style scoped>` 里写的样式全局生效——不是，scoped 是"只作用于本组件"，后续细讲。

Vite 工程里样式怎么写，三种位置：

```vue
<!-- 位置一：组件内 <style>，推荐 -->
<style scoped>
.card { border: 1px solid #ddd; }
</style>

<!-- 位置二：组件内 <style> 不写 scoped，全局生效（慎用） -->
<style>
.global-tip { color: red; }
</style>

<!-- 位置三：src/assets/ 下放一个全局 css，在 main.js 里 import -->
<!-- import './assets/global.css' -->
```

- **选择器**：`.card` 选中所有 `class="card"` 的元素；`#app` 选中 id 为 app 的元素；`.card h3` 选中 card 内部的 h3。
- **盒模型**：每个 HTML 元素都是一个盒子，从内到外：内容(content) → 内边距(padding) → 边框(border) → 外边距(margin)。
- **flex 布局**：父元素设 `display: flex`，子元素自动横向排列。
- **hover**：鼠标悬停时的反馈样式。

```css
.card {
  border: 1px solid #e2e2e2;
  border-radius: 8px;       /* 圆角 */
  padding: 16px;            /* 内容到边框的距离 */
  margin-bottom: 12px;     /* 卡片之间的纵向间距 */
  background: #fff;
}

.cards {
  display: flex;            /* 弹性布局，卡片横向排列 */
  flex-wrap: wrap;          /* 一行放不下就换行 */
  gap: 16px;                /* 卡片之间的间距 */
}

/* hover：鼠标悬停在卡片上时 */
.card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);  /* 浮起阴影 */
  transform: translateY(-2px);                 /* 微微上浮 2px */
  transition: all 0.15s ease;                   /* 过渡动画，让浮起不生硬 */
}
```

**进阶写法**：flex 常用属性对照表，后端同学记住这几个就够排版：

| flex 属性 | 作用 | 常用值 |
| --- | --- | --- |
| `display: flex` | 开启弹性布局 | 父元素上写 |
| `flex-direction` | 主轴方向 | `row`（横向，默认）/ `column`（纵向） |
| `justify-content` | 主轴对齐 | `flex-start` / `center` / `space-between` |
| `align-items` | 交叉轴对齐 | `center`（垂直居中最常用） |
| `flex-wrap` | 换行 | `wrap`（放不下换行） |
| `gap` | 子元素间距 | `16px` |

**盒模型直观对照**（后端同学画一下就懂）：

```text
┌─ margin（盒子外的距离，和邻居隔开） ─┐
│  ┌─ border（边框） ─────────────┐  │
│  │  ┌─ padding（内边距） ────┐  │  │
│  │  │  内容文字 / 图片        │  │  │
│  │  └────────────────────────┘  │  │
│  └─────────────────────────────┘  │
└───────────────────────────────────┘
```

**水平垂直居中小抄**：后端同学最常问的"怎么把一个块居中"，就这三行：

```css
.center-box {
  display: flex;
  justify-content: center;   /* 水平居中 */
  align-items: center;       /* 垂直居中 */
}
```

以后做弹窗、空态图标、loading 转圈，都是这三行。

**颜色写法小抄**：

| 写法 | 例子 | 说明 |
| --- | --- | --- |
| 十六进制 | `#4f46e5` | 最常用，设计稿给的就是这种 |
| RGB | `rgb(79, 70, 229)` | 等价 |
| RGBA | `rgba(0, 0, 0, 0.1)` | 最后一位是透明度 0~1，阴影/遮罩用 |
| 颜色名 | `red` / `gray` | 只在调试时用，正式代码别写 |

**常用文字 / 间距属性小抄**：后端同学不用全记，先混个脸熟：

| 属性 | 作用 | 常用值 |
| --- | --- | --- |
| `font-size` | 字号 | `14px` / `16px` |
| `font-weight` | 字重 | `normal` / `bold` |
| `color` | 文字颜色 | `#333` |
| `line-height` | 行高 | `1.5`（无单位，是字号的倍数） |
| `text-align` | 对齐 | `left` / `center` / `right` |
| `width` / `height` | 宽高 | `100px` / `100%` |
| `border-radius` | 圆角 | `8px` |
| `box-shadow` | 阴影 | `0 2px 8px rgba(0,0,0,0.1)` |

**box-sizing 坑**：默认情况下，你给一个 div 设 `width: 200px; padding: 20px; border: 1px solid`，实际占的宽度是 200 + 20*2 + 1*2 = 242px，不是 200px。后端同学第一反应肯定是"我算好的宽度怎么变了"。解决办法是全局加一行：

```css
/* 让 padding 和 border 算在 width 内部，宽度更可预测 */
* { box-sizing: border-box; }
```

这行一般写在全局 css 里，本项目可以先放 `App.vue` 的非 scoped style 里。

> 💡 后端同学先对个坐标：CSS 选择器 ≈ 你在 Thymeleaf 里写的 `th:classappend`，但 CSS 是"按规则批量命中"，不是"一个标签一个标签设"。`padding` ≈ 数据库表的 cellPadding，`margin` ≈ 表格之间的间距。

### 2. scoped：样式为什么不串台

**是什么**：`<style scoped>` 表示这段 CSS 只对当前 `.vue` 组件里的元素生效。Vue 会给组件内每个标签自动加一个 `data-v-xxxx` 属性，然后把 CSS 选择器改写成 `.card[data-v-xxxx]`，这样别的组件里的 `.card` 就不会被命中。

**为什么**：后端项目里你写一个全局 `.btn { color: red }`，所有按钮都变红，改都改不回来。scoped 就是为了避免这种"一处改样式，全站跟着变"的灾难。

**对比**：

```vue
<!-- ❌ 不加 scoped：.card 是全局的，别的组件也有 class="card" 就一起被改 -->
<style>
.card { border: 1px solid red; }
</style>

<!-- ✅ 加 scoped：只改当前组件里的 .card -->
<style scoped>
.card { border: 1px solid red; }
</style>
```

**常见误解**：
- 误解一：scoped 里可以随便写，不会影响子组件——子组件的根元素会受父组件 scoped 影响（Vue 的设计），但子组件内部元素不受父组件样式控制。要深入调子组件样式，用 `:deep()`（后续单元提）。
- 误解二：scoped 会让样式失效——不是失效，是"加了限定条件"。如果你的元素是 `v-if` 渲染的、或 class 拼错了，照样不生效，先查这两个。

> 💡 后端同学先对个坐标：scoped ≈ 你在 Spring 里用 `@Transactional` 给方法加限定——方法内部生效，不扩散到别的类。样式也一样，加了 scoped 就只在本组件里"事务内"生效。

### 3. v-bind（冒号 `:`）：动态绑定 class

**是什么**：普通写 `class="active"` 是死的，字符串写死就永远是这个类。加冒号 `:class` 后，等号后面跟的是一个 JS 表达式，class 由数据算出来。

**为什么**：导航高亮就是典型场景——当前在哪个页面，哪个链接就高亮。这个信息（当前路径）是动态的，不能写死 class。后端同学熟悉这个：你在 Thymeleaf 里也会写 `th:classappend="${path == '/list'} ? 'active' : ''"`，一模一样。

**什么时候用**：只要 class 不是写死的、要根据数据/状态变化，就用 `:class`。

```vue
<script setup>
import { useRoute } from 'vue-router'
const route = useRoute()   // route.path 就是当前 URL 路径
</script>

<template>
  <nav class="nav">
    <!-- 对象写法 { 类名: 布尔值 }：布尔值为真，就加上这个类 -->
    <router-link to="/" :class="{ active: route.path === '/' }">考试列表</router-link>
    <router-link to="/exam/1" :class="{ active: route.path === '/exam/1' }">开始考试</router-link>
  </nav>
</template>

<style scoped>
.active {
  color: #4f46e5;            /* 高亮文字色 */
  border-bottom: 2px solid #4f46e5;  /* 高亮下划线 */
}
</style>
```

**三种写法对照表**（`:class` 是高频考点）：

| 写法 | 语法 | 适用场景 |
| --- | --- | --- |
| 对象语法 | `:class="{ active: isOn, disabled: !canClick }"` | 多个类按条件开关，最常用 |
| 数组语法 | `:class="['card', { active: isOn }]"` | 固定类 + 动态类混着写 |
| 字符串拼接 | `:class="'card ' + status"` | 简单拼接，少用 |

**数组写法实战**：

```vue
<!-- 固定 class="card" 永远带上，再根据状态动态加 doing / done -->
<li class="card" :class="[exam.status === 'doing' ? 'tag-doing' : 'tag-done']">
  {{ exam.title }}
</li>
```

**和普通 class 并存**：`class="card"` 和 `:class="{ active: true }"` 可以同时写在一个标签上，Vue 会合并，不冲突。

```vue
<!-- 最终渲染出来是 class="card active" -->
<div class="card" :class="{ active: true }">...</div>
```

> 小提示：`v-bind` 不只能绑 class，任何 HTML 属性都能用 `:` 绑，比如 `:href`、`:src`、`:disabled`。本质就是"等号右边是 JS 表达式而不是字符串字面量"。

> 💡 后端同学先对个坐标：`:class="{ active: route.path === '/' }"` ≈ 你在 Thymeleaf 里写 `th:classappend="${path == '/'} ? 'active' : ''"`。区别是 Thymeleaf 在服务端拼字符串，Vue 在前端响应式地拼——数据一变，class 自动重算，不用刷新页面。

### 4. v-if vs v-show

**是什么**：
- `v-if`：条件为假，这个元素**根本不渲染进页面**（DOM 里没有它）。
- `v-show`：元素**始终渲染**，只是用 CSS `display: none` 藏起来。
- **高频考点一句话**：`v-if` 决定"渲不渲染"，`v-show` 决定"显不显示"。

**为什么**：后端同学写 JSP 也会 `if (list != null) { ... } else { ... }`，逻辑一样。但 Vue 多了 v-show 这个选项——它不销毁 DOM，只切 CSS，适合"频繁切换"的场景，避免反复创建销毁 DOM 的开销。

**什么时候用**：
- `v-if`：整块内容"有没有"，切换不频繁（空状态、权限控制、登录/未登录两种完全不同的布局）。
- `v-show`：同一块内容"显不显示"，切换频繁（loading 提示、tooltip、下拉浮层）。

空状态（没数据时给提示）：

```vue
<script setup>
import { ref } from 'vue'
const isEmpty = ref(false)   // 改成 true 就能看到空状态效果
const loading = ref(false)   // 加载提示开关
</script>

<template>
  <!-- 空状态：没考试时才渲染提示，有考试时整个提示不进 DOM -->
  <div v-if="isEmpty" class="empty">暂无考试，请稍后再来</div>

  <!-- 有数据才渲染卡片列表 -->
  <div v-else class="cards">
    <div class="card">
      <h3>计算机基础</h3>
      <p>共 20 题 · 满分 100</p>
    </div>
    <div class="card">
      <h3>JavaScript 入门</h3>
      <p>共 15 题 · 满分 75</p>
    </div>
  </div>

  <!-- 加载提示：用 v-show，切来切去只切 display，DOM 不销毁，适合短暂闪烁的场景 -->
  <div v-show="loading" class="loading">加载中…</div>
</template>
```

**v-if vs v-show 对照表**（务必背下来）：

| 维度 | v-if | v-show |
| --- | --- | --- |
| 条件为假时 | DOM 里没有这个元素 | DOM 还在，只是 `display: none` |
| 切换开销 | 高（销毁/重建 DOM） | 低（只切 CSS） |
| 初始条件为假 | 不渲染，零开销 | 照样渲染，只是隐藏 |
| 支持 else 分支 | ✅ 支持 `v-else` / `v-else-if` | ❌ 不支持 |
| 适用场景 | 整块内容有没有（空态、权限） | 频繁切换的显隐（loading、tooltip） |

**v-else-if 链式写法**：

```vue
<!-- 实战片段：根据状态显示不同提示 -->
<div v-if="score >= 90">优秀</div>
<div v-else-if="score >= 60">及格</div>
<div v-else>不及格</div>
```

注意：`v-else` / `v-else-if` 必须紧跟在 `v-if` 后面写，中间不能插别的元素，否则 Vue 找不到配对。

> 选型经验："整个区块有没有"用 `v-if`（如空状态）；"短暂显示又很快消失"的提示用 `v-show`（如加载中）。

> 💡 后端同学先对个坐标：`v-if` ≈ JSP 里 `<% if (x) { %>...<% } %>`，不满足条件那段 HTML 根本不输出；`v-show` ≈ 你先把 HTML 都输出了，然后在某个 `<div style="display:none">` 里藏着，用 JS 控制显示。前者省 DOM，后者省重建开销。

### 5. ref：声明一个会变的数据

**是什么**：`ref(初始值)` 声明一个响应式数据。模板里直接用变量名，`<script>` 里读写要加 `.value`。

**为什么**：上一单元我们写的列表是死的——文字写死在模板里。本单元要让 `isEmpty`、`loading` 这种开关能被我们改、页面跟着变，就需要"响应式变量"。后端同学把它理解成"数据库里的一个字段，一改就刷新缓存视图"。

```vue
<script setup>
import { ref } from 'vue'

// 声明两个响应式开关，初始都是 false
const isEmpty = ref(false)
const loading = ref(false)

// 一个方法：模拟点击"刷新"按钮
function refresh() {
  loading.value = true       // 脚本里读写 ref 要加 .value
  // 实际项目里这里会发请求，请求完 loading.value = false
}
</script>

<template>
  <!-- 模板里直接用变量名，不要 .value -->
  <button @click="refresh">刷新</button>
  <div v-show="loading">加载中…</div>
  <div v-if="isEmpty">暂无数据</div>
</template>
```

**常见误解**：
- 误解一：模板里也要写 `isEmpty.value`——不要。Vue 模板编译时会自动帮你解包 ref，模板里直接写 `isEmpty` 就行。
- 误解二：`let isEmpty = false` 也能响应式——不能。普通 JS 变量改了 Vue 不知道，页面不会重渲染；必须用 `ref()` 包一下。

> 💡 后端同学先对个坐标：`ref(false)` ≈ 你在 Service 里维护的一个 `private boolean loading` 字段，但 Vue 的 ref 是"被监听的"——它一变，所有用到它的地方（模板、computed）自动重算。你自己写 Java 变量变了视图不会刷新，得手动调接口。

### 6. 实战：把考试列表重写成卡片

把前面几个点串起来，完整走一遍 `ExamList.vue` 改造后的样子。后端同学照着这个片段对坐标，能看到 CSS + `:class` + `v-if/v-else` + `ref` 是怎么协作的：

```vue
<script setup>
import { ref } from 'vue'

// 两个开关：是否空态、是否加载中
const isEmpty = ref(false)
const loading = ref(false)
</script>

<template>
  <div class="page">
    <h2>我的考试</h2>

    <!-- 加载中提示：v-show 高频切换 -->
    <div v-show="loading" class="loading">加载中…</div>

    <!-- 空态：v-if 整块有没有 -->
    <div v-if="isEmpty" class="empty">暂无考试，请稍后再来</div>

    <!-- 有数据才渲染 -->
    <div v-else class="cards">
      <div class="card">
        <h3>计算机基础</h3>
        <p>共 20 题 · 满分 100</p>
        <span class="tag tag-doing">进行中</span>
      </div>
      <div class="card">
        <h3>JavaScript 入门</h3>
        <p>共 15 题 · 满分 75</p>
        <span class="tag tag-done">已结束</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page { padding: 24px; }

.cards {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.card {
  width: 240px;
  border: 1px solid #e2e2e2;
  border-radius: 8px;
  padding: 16px;
  background: #fff;
  transition: all 0.15s ease;
}

.card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.tag-doing { background: #eef2ff; color: #4f46e5; }
.tag-done  { background: #f3f4f6; color: #999; }

.empty, .loading {
  padding: 40px;
  text-align: center;
  color: #999;
}
</style>
```

这段代码把本单元所有点都用上了：flex 卡片布局、hover 动效、scoped 样式、v-if/v-else 空态、v-show 加载、写死的状态 tag。后续单元会把写死的卡片换成 `v-for` 循环、把写死的 tag 换成 `:class` 动态绑——但骨架就是这个。

> 💡 后端同学先对个坐标：这一整个 `.vue` 文件 ≈ 你写的一个 `ExamListController` + 它对应的 `list.html` + 该页专属 css。controller 里那两个 boolean 字段就是 `isEmpty` / `loading`。

## 常见坑与答疑

### 坑点速查表

| # | 坑 | 现象 | 正确做法 |
|:---|:---|:---|:---|
| 1 | v-if vs v-show 选错 | loading 用 `v-if`，频繁切换就卡 | 初始不渲染、切换少 → v-if（空态、权限）；频繁切换 → v-show（loading、tooltip、弹窗） |
| 2 | class 与 :class 并存 | 以为 `:class` 覆盖 `class`，样式乱了 | Vue 是**合并**：最终 `class="card active"`；固定写 class、动态写 :class，是推荐写法 |
| 3 | 样式写了不生效 | scoped 里 `.card{color:red}` 文字还是黑的 | 四种可能：类名拼错、scoped 管不到子组件元素、优先级被盖、v-if 为假没渲染。F12 看 Computed：命中且被划掉=优先级；没命中=选择器/scoped |
| 4 | hover 手机上失效 | 电脑悬停有浮起，手机没反应 | 触屏没有 hover；手机反馈靠 `:active` 或点击事件。hover 只是桌面端锦上添花 |
| 5 | 空态/加载条件写反 | 界面看着完全反了 | 先用中文写逻辑再照写："loading 为 true → 显示 loading、不显示卡片" |
| 6 | v-else 前面插了别的元素 | 警告 `v-else has no adjacent v-if` | v-else 必须**紧贴** v-if 的兄弟节点，中间不插任何元素（含注释） |
| 7 | flex 卡片挤成一团 | 只写 display:flex，无间距不换行 | 父容器三件套一起写：`display:flex` + `flex-wrap:wrap` + `gap:16px` |
| 8 | 改了 ref 页面没反应 | 写 `isEmpty = true` 页面不变 | 脚本里改 ref 必须 `isEmpty.value = true` |
| 9 | transition 加了没动画 | hover 时卡片瞬移 | `transition` 写在**元素默认状态**（不是 :hover 里），离开 hover 才有回程过渡 |
| 10 | scoped 改不点子组件 | 父 scoped 里 `.el-button{color:red}` 无效 | scoped 打不到子组件内部 DOM；穿透用 `:deep(.el-button)`（后续单元讲） |
| 11 | flex 子项被挤压变形 | 卡片内容一多被挤窄长 | 固定宽度 + 禁止收缩：`.card { width:240px; flex-shrink:0; }` |
| 12 | hover 手机端无反馈 | 手机点选无任何视觉反馈 | 关键交互用 `:class` 数据驱动，不依赖 hover |
| 13 | px 和 rem/em 搞不清 | 设计稿 14px 写成 1.4rem 字巨大 | 本项目全程 px；rem/em 响应式适配以后再学 |

### 坑 1：v-if vs v-show 到底怎么选

- **现象**：后端同学拿到"做一个 loading 提示"的需求，随手写了 `v-if="loading"`，跑起来也对，但一频繁切换就卡。
- **为什么**：v-if 每次都销毁/重建 DOM，频繁切换时开销大。loading 这种高频闪烁的场景该用 v-show。
- **正确做法**：
  - 初始就不渲染、切换不频繁 → v-if（空态、权限块）。
  - 初始要渲染、频繁切换 → v-show（loading、tooltip、弹窗）。

```vue
<!-- ❌ loading 用 v-if，频繁切换性能差 -->
<div v-if="loading">加载中…</div>

<!-- ✅ loading 用 v-show -->
<div v-show="loading">加载中…</div>
```

### 坑 2：`:class` 对象语法和普通 class 并存冲突

- **现象**：写了 `class="card"` 又写 `:class="{ active: true }"`，以为后者会覆盖前者，结果样式乱了。
- **为什么**：Vue 不会覆盖，是合并——最终 class 属性是 `"card active"`。
- **正确做法**：放心并存，固定类写在 `class`，动态类写在 `:class`，这是推荐写法。

```vue
<!-- ✅ 合并后渲染为 class="card active" -->
<div class="card" :class="{ active: true }">...</div>
```

### 坑 3：样式写了不生效

- **现象**：在 `<style scoped>` 里写了 `.card { color: red }`，页面文字还是黑的。
- **为什么**：四种可能——① 类名拼写不一致（模板 `exam-item`，样式 `examitem`）；② scoped 限制下，你想改的元素是子组件里的，scoped 管不到；③ CSS 优先级被别的样式盖了；④ 元素是 v-if 为假根本没渲染。
- **正确做法**：先 F12 选中元素看 Computed 面板，看这条 CSS 到底有没有命中；命中了但样式划掉了，就是优先级问题；没命中就是选择器写错或 scoped 隔离。

### 坑 4：hover 动效在手机上失效

- **现象**：电脑上鼠标悬停卡片有上浮阴影，用手机打开却没反应。
- **为什么**：手机是触屏，没有"悬停"这个状态，`hover` 只在鼠标设备上触发。
- **正确做法**：别把 hover 当主要交互手段，它只是桌面端的"锦上添花"反馈。手机端的反馈靠 `:active`（手指按下时）或点击事件。本项目先不管，知道原因即可。

### 坑 5：空态/加载态条件写反

- **现象**：写了"加载时显示卡片、加载完显示 loading"，界面看着完全反了。
- **为什么**：`v-if` / `v-else` 的判断条件写反了。比如 `v-if="loading"` 应该显示 loading，结果写成了 `v-if="!loading"`。
- **正确做法**：动笔之前先用中文把逻辑写一遍："loading 为 true 时 → 显示 loading 提示、不显示卡片；loading 为 false 时 → 显示卡片"。然后照着写：

```vue
<!-- ✅ 正确：loading 时只显示提示，不显示卡片 -->
<div v-if="loading">加载中…</div>
<div v-else>卡片列表...</div>
```

### 坑 6：v-else 前面插了别的元素

- **现象**：控制台报警告 `v-else/v-else-if has no adjacent v-if`。
- **为什么**：`v-else` 必须紧贴 `v-if` 的兄弟节点，中间插了一个 `<p>`、一个注释、甚至一个空格换行外的标签，Vue 就找不到配对。
- **正确做法**：`v-if` 和 `v-else` 之间不要插任何元素。

```vue
<!-- ❌ 中间插了 <hr>，v-else 找不到配对 -->
<div v-if="loading">加载中…</div>
<hr>
<div v-else>卡片</div>

<!-- ✅ 紧贴 -->
<div v-if="loading">加载中…</div>
<div v-else>卡片</div>
```

### 坑 7：flex 布局卡片挤成一团

- **现象**：写了 `display: flex`，所有卡片挤在左上角，没有间距。
- **为什么**：只开了 flex，没设 `gap` 或 `flex-wrap`。卡片宽度不够时也不会换行。
- **正确做法**：父容器三件套一起写：

```css
.cards {
  display: flex;
  flex-wrap: wrap;   /* 换行 */
  gap: 16px;         /* 间距 */
}
```

### 坑 8：改了 ref 页面没反应

- **现象**：方法里写了 `isEmpty = true`，页面没变。
- **为什么**：脚本里改 ref 必须加 `.value`。你写 `isEmpty = true` 只是给局部变量赋了个布尔，Vue 监听不到。
- **正确做法**：

```js
// ❌ 错：没加 .value，Vue 不知道
isEmpty = true

// ✅ 对
isEmpty.value = true
```

### 坑 9：transition 加了但没动画

- **现象**：写了 `.card:hover { transform: translateY(-4px); }`，hover 时卡片"瞬移"过去，没有平滑过渡。
- **为什么**：忘写 `transition`。CSS 的 transition 是"告诉浏览器：这个属性变化时要补间动画"，不写就是瞬间跳变。
- **正确做法**：在元素本身（不是 :hover 上）加 `transition: all 0.15s ease;`。注意 transition 写在默认状态上，不要只写在 hover 里——写在 hover 里，离开 hover 时就没过渡了。

```css
/* ✅ transition 写在 .card 本体上，进和出都有动画 */
.card { transition: all 0.15s ease; }
.card:hover { transform: translateY(-4px); }
```

### 坑 10：scoped 样式改不点子组件

- **现象**：你在父组件 scoped 里写 `.el-button { color: red }`，想改某个 UI 库按钮的颜色，没反应。
- **为什么**：scoped 只作用于当前组件的 DOM，子组件内部元素（比如 `<el-button>` 内部的 span）父组件 scoped 选择器打不到。
- **正确做法**：本单元先知道这个限制即可。真要穿透，用 `:deep(.el-button)`（后续单元讲组件库时会提）。现在自己写的组件不会有这问题。

### 坑 11：flex 子项被挤压变形

- **现象**：卡片内容一多，flex 子项被挤得窄长变形。
- **为什么**：flex 子项默认 `flex-shrink: 1`，空间不够就压缩。卡片要固定宽度就别让它缩。
- **正确做法**：给卡片设固定宽度 + 不让缩：

```css
.card {
  width: 240px;
  flex-shrink: 0;
}
```

### 坑 12：hover 只在桌面端有效，手机没反馈

- **现象**：电脑上卡片 hover 有浮起，手机上点选时没有任何视觉反馈。
- **为什么**：手机触屏没有 hover 状态。这是已知限制，本项目接受。
- **正确做法**：把关键交互（选中态）用 `:class` 数据驱动，不要依赖 hover。hover 只是桌面端加分项。

### 坑 13：px 和 rem / em 搞不清

- **现象**：设计稿给 14px，你写成 1.4rem，页面字巨大。
- **为什么**：px 是固定像素，rem/em 是相对单位。本项目全程用 px 就行，不用 rem。
- **正确做法**：前端工程化（响应式适配）以后再学，本阶段所有尺寸用 px，简单直接。

## 随堂练习

### 基础练习

1. 给每张考试卡片加 hover 上浮效果（阴影 + `translateY(-2px)`）。
2. 把 `isEmpty` 改成 `true`，确认空状态提示出现、卡片消失；再改回 `false` 看恢复。
3. 给导航链接加上 `active` 高亮，切换页面时高亮跟着当前页走。
4. 给"加载中"提示加 `v-show`，把 `loading` 开关在 `true/false` 之间切，观察 DOM 里元素是否始终在（用 F12 Elements 面板看）。
5. 给卡片之间加 `gap: 16px`，确认间距均匀。

### 进阶练习

6. 用数组语法 `:class="['card', ...]"` 给不同状态的卡片加不同边框颜色（进行中蓝色、已结束灰色）。
7. 加一个"加载中"按钮：点击后 `loading = true`，停留一会（可以先手动设回 `false`）观察 v-show 的显隐。
8. 把空状态提示也加个图标占位（用个大号 emoji 即可），练一下 v-if 区块内可以放任意内容。
9. 试一下 `v-else-if`：根据 `score`（先写死一个数字）显示"优秀 / 及格 / 不及格"三档。

## 挑战题

### 挑战 1：hover 上浮 + 加载中 v-show

**题干**：卡片 hover 时有上浮阴影；点"进入考试"按钮先显示"加载中…"提示（v-show），再进入试卷页。

**提示**：卡片 hover 用 CSS `:hover`；加载提示用 `v-show="loading"`；按钮点击事件本单元先手写一个 `@click` 占位（下单元会系统讲事件，这里先体验一下）。

**参考思路**：
- CSS：`.card:hover { transform: translateY(-4px); box-shadow: ...; transition: all 0.2s; }`。
- 数据：`const loading = ref(false)`。
- 按钮：`<button @click="loading = true">进入考试</button>`。先不用真跳转，把 loading 置 true 就算完成。

### 挑战 2：用 :style 动态绑定主题色

**题干**：给每张卡片动态绑定一个主题色（比如进行中卡片用蓝色左边框、已结束用灰色左边框），用 `:style` 而不是 `:class`。

**提示**：`:style="{ borderLeftColor: color }"`，`color` 是 JS 表达式；可以在每条卡片数据里先写死一个 `themeColor` 字段。

**参考思路**：
- 模板里：`<div class="card" :style="{ borderLeft: '4px solid ' + card.color }">`。
- 数据里每条加 `color: '#4f46e5'` 或 `'#999'`。
- 观察：`:style` 和 `:class` 一样，等号右边是 JS 表达式，字符串拼接用 `+`。

### 挑战 3：三态切换（加载中 / 空态 / 有数据）

**题干**：页面要同时处理三种状态——正在加载（loading=true）、加载完但没数据（isEmpty=true）、加载完且有数据。三种状态互斥，同一时刻只显示一种。

**提示**：用 `v-if / v-else-if / v-else` 链式写，顺序很重要：先判 loading，再判 empty，最后才渲染列表。

**参考思路**：
- 顺序：`v-if="loading"` → `v-else-if="isEmpty"` → `v-else` 渲染卡片。
- 为什么 loading 要放最前面：如果数据还在加载，isEmpty 也可能是 true（因为数组还空着），不先挡 loading 就会闪一下"暂无数据"。

### 挑战 4：导航高亮用精确匹配

**题干**：现在 `/` 和 `/exam/1` 两个链接，当 URL 是 `/exam/1` 时，"考试列表"不应该也亮着。用精确比较 `route.path === '/'` 而不是模糊匹配。

**提示**：对照 `route.path === '/'` 和 `route.path.startsWith('/exam')` 两种写法，想一下什么时候该用哪个。

**参考思路**：
- 一级导航用精确等于 `===`。
- 如果以后有 `/exam/1`、`/exam/2` 都归在"开始考试"组下，就用 `route.path.startsWith('/exam')` 模糊匹配，这是分组高亮的套路。

## 验收点

- [ ] 考试列表变成卡片式布局，排列整齐（flex），卡片间距一致。
- [ ] 鼠标悬停卡片有 hover 反馈（阴影 / 上浮）。
- [ ] 当前所在页的导航链接高亮（`v-bind` 的 `:class`）。
- [ ] 列表为空时显示"暂无考试"空状态（`v-if` / `v-else`）。
- [ ] `v-show` 的"加载中"提示能正常显示 / 隐藏。
- [ ] `<style scoped>` 写的样式不会污染别的页面（在 About 页写个 `.card` 样式，回考试列表看是否互相影响）。
- [ ] `:class` 对象语法与普通 `class` 能正确合并，不冲突。
- [ ] 三态切换（loading / 空态 / 有数据）逻辑顺序正确，不闪屏。
- [ ] ref 数据在脚本里读写都正确加了 `.value`。
- [ ] 浏览器控制台无报错、无警告。

## 本日指令速查

| 指令 | 作用 |
| --- | --- |
| `<style scoped> ... </style>` | 组件内 scoped 样式（不污染别组件） |
| `display: flex` | 开启弹性布局 |
| `flex-wrap: wrap` | 子项放不下换行 |
| `gap: 16px` | flex 子项间距 |
| `padding` / `margin` / `border` | 盒模型三件套 |
| `:hover` | 鼠标悬停伪类 |
| `transform: translateY(-2px)` | 元素位移（上移 2px） |
| `transition: all 0.15s` | 过渡动画（让变化平滑） |
| `v-bind:class`（`:class`） | 动态绑定 class |
| `:class="{ active: isOn }"` | 对象语法：条件为真才加 active |
| `:class="['card', cls]"` | 数组语法：固定类 + 动态类 |
| `:style="{ color: c }"` | 动态绑定行内样式 |
| `v-if` / `v-else` | 条件渲染：假则整个元素不渲染 |
| `v-else-if` | 链式多分支判断 |
| `v-show` | 条件显隐：始终渲染，只切 `display` |
| `ref(初始值)` | 声明响应式数据 |
| `变量.value = x` | 脚本里写 ref（模板里不用 .value） |
| `useRoute()` | 拿到当前路由对象，读 path |
| `:style="{ color: c }"` | 动态绑定行内样式 |
| `box-sizing: border-box` | 宽度含 padding/border，布局更可预测 |
| `:hover` 加 transition | 让 hover 过渡平滑 |
| `text-align: center` | 文字对齐 |
| `font-size` / `color` | 文字字号 / 颜色 |
| `border-radius` | 圆角 |
| `box-shadow` | 阴影 |
| `flex-shrink: 0` | 禁止 flex 子项被压缩 |

## 今日配套检查点工程

- 代码目录：`day2/代码/`
- 启动方式：

```bash
cd day2/代码
npm install
npm run dev
```

- 该工程已实现本日全部教学点：卡片式考试列表 + 导航高亮 + 空状态 / 加载提示。

> 本单元小结：本单元做的事，相当于给原本丑的管理后台列表套了一套 Bootstrap 主题，再加了"当前菜单高亮"和"加载中转圈"两个细节。CSS 不用背，记住 flex + gap + hover + scoped 这四件套，80% 的后台页面能排出来。
