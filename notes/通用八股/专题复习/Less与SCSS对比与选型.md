---
aliases:
---

| 维度   | Less                   | SCSS                              |
| ---- | ---------------------- | --------------------------------- |
| 变量语法 | `@primary-color`       | `$primary-color`                  |
| 功能   | 变量、混合、嵌套等基础预处理能力       | 在基础能力上支持条件、循环、函数等更高级功能            |
| 编译环境 | 可在浏览器端或 Node.js 等服务端编译 | 通常需服务端编译                          |
| 适用场景 | 小到中型项目、快速原型、动态主题       | 大型项目、框架、Angular/Vue/React 等复杂样式管理 |
| 特点   | 简单直观、上手快               | 功能强、灵活、适合复杂工程                     |

**选型建议：**
- 项目较小、团队追求简单、需要快速开发：选 **Less**。
- 项目较大、样式逻辑复杂、需要条件/循环/函数等能力：选 **SCSS**。
- 最终还要看团队熟悉度和现有技术栈。

另外，文中代码示例有几处需要修正：
1. Less 示例里 `.button()` 混合未定义，`button-large`、`button-warning` 也缺少 `.` 类选择器前缀。
2. SCSS 示例里 `@extend .button;` 但前面定义的是元素选择器 `button`，不是 `.button`，应统一为类选择器或改为 `@extend button;`。

总体结论：**Less 胜在简单，SCSS 胜在能力完整；中小项目可选 Less，大型复杂项目更推荐 SCSS。**

下面给出一组**最小可运行教学示例**，分别用 Less 和 SCSS 实现同一效果：变量 + 复用样式 + 嵌套。

### 1. Less 最小示例

保存为 `styles.less`：

```less
@primary: #4CAF50;
@warning: #f44336;

.button-base() {
  padding: 10px 15px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.button {
  .button-base();
  background: @primary;
  color: #fff;

  &:hover {
    opacity: 0.9;
  }
}

.button-warning {
  .button-base();
  background: @warning;
}
```

编译：

```bash
npx lessc styles.less styles.css
```

教学点：

- `@primary`：Less 用 `@` 定义变量。
- `.button-base()`：定义可复用混合。
- `.button-base();`：调用混合。
- `&:hover`：嵌套中引用父选择器。

---

### 2. SCSS 最小示例

保存为 `styles.scss`：

```scss
$primary: #4CAF50;
$warning: #f44336;

@mixin button-base {
  padding: 10px 15px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.button {
  @include button-base;
  background: $primary;
  color: #fff;

  &:hover {
    opacity: 0.9;
  }
}

.button-warning {
  @include button-base;
  background: $warning;
}
```

编译：

```bash
npx sass styles.scss styles.css
```

教学点：

- `$primary`：SCSS 用 `$` 定义变量。
- `@mixin`：定义可复用样式块。
- `@include`：调用 mixin。
- `&:hover`：嵌套写法与 Less 类似。

---

### 3. 编译后关键 CSS 对照

两者编译后大致都会生成：

```css
.button,
.button-warning {
  padding: 10px 15px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.button {
  background: #4CAF50;
  color: #fff;
}

.button:hover {
  opacity: 0.9;
}

.button-warning {
  background: #f44336;
}
```

---

### 4. 一句话记忆

| 能力 | Less | SCSS |
|---|---|---|
| 变量 | `@color` | `$color` |
| 复用 | `.mixin();` | `@mixin` + `@include` |
| 嵌套 | `&:hover` | `&:hover` |
| 编译 | `lessc` | `sass` |

**最小教学结论：**  
Less 和 SCSS 的核心用法非常接近；主要记住 **Less 用 `@` 和 `.mixin()`，SCSS 用 `$` 和 `@mixin/@include`** 即可。

1.App.vue 注册与引用组件 

```ts
<script setup lang="ts">
import ScssVar from '@/components/ScssVar.vue'
</script>

<template>
  <ScssVar />
  <router-view />
</template>

<style lang="scss">
/* 全局样式 */
</style>
```

包名叫sass

伪类选择器

---

# CSS `@keyframes` + `animation` 动画

`@keyframes` 定义动画的**各个阶段**；`animation` 把它应用到元素上。

## 基本语法

```css
@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(300px); }
}

.box {
  animation: move 2s ease-in-out infinite;
}
```

`from` 等于 `0%`，`to` 等于 `100%`，也可以用任意百分比：

```css
@keyframes move {
  0%   { transform: translateX(0)     rotate(0deg); }
  50%  { transform: translateX(150px) rotate(180deg); }
  100% { transform: translateX(300px) rotate(360deg); }
}
```

## `animation` 简写

```css
animation: 名称 时长 速度曲线 延迟 循环次数 方向 填充模式 播放状态;
```

| 属性 | 示例 | 含义 |
|---|---|---|
| `animation-name` | `move` | 使用哪个 `@keyframes` |
| `animation-duration` | `2s` | 一次循环的时长 |
| `animation-timing-function` | `ease`、`linear`、`cubic-bezier(.2,.8,.2,1)` | 速度曲线 |
| `animation-delay` | `0.5s` | 开始前的等待时间 |
| `animation-iteration-count` | `3` / `infinite` | 重复次数 |
| `animation-direction` | `normal` / `reverse` / `alternate` | 播放方向 |
| `animation-fill-mode` | `forwards` / `backwards` / `both` | 开始前/结束后保留的样式 |
| `animation-play-state` | `running` / `paused` | 运行 / 暂停（例如 hover 时暂停） |

只有 `name` 和 `duration` 是必需的 —— 第一个时间值是时长，第二个是延迟。

## 实用示例

**鼠标悬停触发移动**
```css
.card:hover { animation: move 0.4s ease-out forwards; }

@keyframes move {
  to { transform: translateY(-8px); opacity: 0.9; }
}
```

**上下弹跳 / 循环**
```css
@keyframes move {
  0%, 100% { transform: translateY(0); }
  50%      { transform: translateY(-20px); }
}
.dot { animation: move 1s ease-in-out infinite; }
```

**同一元素上多个动画**
```css
animation: move 2s linear infinite, fade 1s ease-in forwards;
```
（每个逗号分隔的条目是一整套值。）

## 小贴士

- **优先动画 `transform` 和 `opacity`**，而不是 `left`/`top`/`width` —— 它们由 GPU 合成，不会触发重排。
- 如果只关心最终状态，可以省略 `from`/`to` 中的一端，配合 `animation-fill-mode: forwards`。
- 在 JS 中重新启动动画：先移除 class，强制重排（`el.offsetWidth`），再加回 class。
- 尊重用户的减弱动效偏好：
```css
@media (prefers-reduced-motion: reduce) {
  .box { animation: none; }
}
```

需要某个具体效果（滑入、加载动画、跑马灯等）？告诉我目标，我直接给你写对应的 keyframes。

---

下面给出 **`animation` + `@keyframes move`** 的最小教学示例，分别用 Less 和 SCSS 写，并给出编译后 CSS 和 HTML 验证。

---

## 1. 目标效果

一个方块从左向右移动：

```css
@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(200px); }
}
```

---

## 2. Less 最小示例

保存为 `move.less`：

```less
@duration: 1s;
@distance: 200px;

@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(@distance); }
}

.box {
  width: 50px;
  height: 50px;
  background: #4CAF50;
  animation: move @duration ease-in-out infinite alternate;
}
```

编译：

```bash
npx lessc move.less move.css
```

教学点：

- `@duration`、`@distance`：Less 变量。
- `@keyframes move`：Less 可直接识别 at-rule。
- 在 `@keyframes` 内部可以使用 Less 变量。
- 若某些旧版 Less 报错，可把 `@keyframes` 写成 `~"@keyframes"` 转义。

---

## 3. SCSS 最小示例

保存为 `move.scss`：

```scss
$duration: 1s;
$distance: 200px;

@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX($distance); }
}

.box {
  width: 50px;
  height: 50px;
  background: #4CAF50;
  animation: move $duration ease-in-out infinite alternate;
}
```

编译：

```bash
npx sass move.scss move.css
```

教学点：

- `$duration`、`$distance`：SCSS 变量。
- `@keyframes move` 直接写即可。
- `@keyframes` 内部的属性值可以直接用 `$变量`。
- 如果想让动画名也由变量控制，需要插值：

```scss
$name: move;

@keyframes #{$name} {
  from { transform: translateX(0); }
  to   { transform: translateX(200px); }
}

.box {
  animation: #{$name} 1s infinite;
}
```

---

## 4. 编译后关键 CSS

两种写法编译后都大致生成：

```css
@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(200px); }
}

.box {
  width: 50px;
  height: 50px;
  background: #4CAF50;
  animation: move 1s ease-in-out infinite alternate;
}
```

---

## 5. HTML 验证

```html
<!DOCTYPE html>
<html>
<head>
  <link rel="stylesheet" href="move.css">
</head>
<body>
  <div class="box"></div>
</body>
</html>
```

打开页面后，绿色方块会左右往返移动。

---

## 6. 一句话对比

| 能力 | Less | SCSS |
|---|---|---|
| 动画时长变量 | `@duration` | `$duration` |
| 关键帧内用变量 | 直接写 `@distance` | 直接写 `$distance` |
| 动画名用变量 | `@keyframes @name` 可能需转义 | `@keyframes #{$name}` |
| 最小写法 | `@keyframes move { ... }` | `@keyframes move { ... }` |

**最小记忆：**  
`@keyframes` 本身两种预处理器都支持；差别只在**变量符号**，SCSS 若用变量做动画名需要 `#{}` 插值，Less 一般直接写即可，旧版报错时用 `~"@keyframes"` 转义。

---

## `n%` 与 `from` / `to` 的差异

### 1. 核心等价关系

```css
@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(200px); }
}
```

**完全等价于：**

```css
@keyframes move {
  0%   { transform: translateX(0); }
  100% { transform: translateX(200px); }
}
```

`from` 就是 `0%` 的别名，`to` 就是 `100%` 的别名。

---

### 2. 关键差异

| 维度 | `from` / `to` | `n%` |
|---|---|---|
| 表达能力 | 只能定义**起点和终点** | 可定义**任意中间状态** |
| 可读性 | 简单动画更直观 | 复杂动画更精确 |
| 中间帧 | 不支持 | 支持 `25%`、`50%`、`75%` 等 |
| 合并写法 | 不能合并 | `0%, 100% { ... }` 可合并 |
| 小数 | 不支持 | `33.3%` 合法 |
| 编译结果 | 编译后仍是 `from/to` | 编译后仍是 `n%` |

---

### 3. 最小对比示例

**A. 只用 from/to（只能往返或单向）**

```css
@keyframes move {
  from { transform: translateX(0); }
  to   { transform: translateX(200px); }
}
```

**B. 用 n% 定义中间帧（可实现复杂路径）**

```css
@keyframes move {
  0%   { transform: translateX(0); }
  25%  { transform: translateX(200px); }
  50%  { transform: translateX(200px) translateY(100px); }
  75%  { transform: translateX(0) translateY(100px); }
  100% { transform: translateX(0); }
}
```

效果：方块走一个矩形轨迹。**用 from/to 无法表达。**

---

### 4. 合并相同状态的写法

```css
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50%      { opacity: 0.3; }
}
```

等价于：

```css
@keyframes pulse {
  0%   { opacity: 1; }
  50%  { opacity: 0.3; }
  100% { opacity: 1; }
}
```

**`from` / `to` 无法合并**，只能写两遍。

---

### 5. 省略 0% 或 100% 时

```css
@keyframes fade {
  50% { opacity: 0; }
}
```

浏览器会用**元素当前计算样式**自动补全 `0%` 和 `100%`。  
但**不建议依赖这个行为**，显式写全更可控。

---

### 6. 在 Less / SCSS 中的变量用法

**Less：**

```less
@mid: 50%;

@keyframes move {
  0%   { transform: translateX(0); }
  @mid { transform: translateX(100px); }
  100% { transform: translateX(200px); }
}
```

> 注意：Less 中变量做关键帧选择器时，部分版本需写成 `~"@{mid}"` 转义。

**SCSS：**

```scss
$mid: 50%;

@keyframes move {
  0%   { transform: translateX(0); }
  #{$mid} { transform: translateX(100px); }
  100% { transform: translateX(200px); }
}
```

> SCSS 中变量做选择器**必须用 `#{}` 插值**，否则会报错。

---

### 7. 一句话记忆

> **`from` = `0%`，`to` = `100%`；要中间帧就用 `n%`，要合并状态就用 `0%, 100% {}`。简单动画用 from/to 更易读，复杂动画用百分比更灵活。**

---

`darken()` 这类内置函数在 Less 和 SCSS 中非常常用，它们核心的区别在于：**Less 的此类函数目前是稳定的标准用法，而 SCSS 正经历着向模块化系统的重大更新，许多旧的全局函数（包括 `darken`）已被官方标记为“弃用”（Deprecated）。**

下面我为你梳理了 Less 和 SCSS（Sass）中一些核心的内置函数分类，并重点说明了 SCSS 的现代化写法。

### 🎨 颜色操作函数 (Color Functions)

这类函数用于调整和操作颜色，是日常开发中最常用的一类。

| 功能描述 | Less 函数示例 | SCSS 传统函数 (已弃用) | SCSS 现代模块化写法 (推荐) |
| :--- | :--- | :--- | :--- |
| **变暗** | `darken(@color, 10%)` | `darken($color, 10%)` | `color.adjust($color, $lightness: -10%)` 或 `color.scale($color, $lightness: -10%)` |
| **变亮** | `lighten(@color, 10%)` | `lighten($color, 10%)` | `color.adjust($color, $lightness: 10%)` |
| **增加饱和度** | `saturate(@color, 10%)` | `saturate($color, 10%)` | `color.adjust($color, $saturation: 10%)` |
| **降低饱和度** | `desaturate(@color, 10%)` | `desaturate($color, 10%)` | `color.adjust($color, $saturation: -10%)` |
| **增加不透明度** | `fadein(@color, 10%)` | `fade-in($color, 10%)` | `color.adjust($color, $alpha: 0.1)` 或 `color.opacify($color, 0.1)` |
| **降低不透明度** | `fadeout(@color, 10%)` | `fade-out($color, 10%)` | `color.adjust($color, $alpha: -0.1)` 或 `color.transparentize($color, 0.1)` |
| **设置透明度** | `fade(@color, 50%)` | `transparentize($color, 0.5)` | `color.change($color, $alpha: 0.5)` |
| **旋转色相** | `spin(@color, 10)` | `adjust-hue($color, 10deg)` | `color.adjust($color, $hue: 10deg)` |
| **混合颜色** | `mix(@color1, @color2, 50%)` | `mix($color1, $color2, 50%)` | `color.mix($color1, $color2, 50%)` |

> **SCSS 现代化指南**：要使用 `color.adjust()` 或 `color.scale()`，你需要在 SCSS 文件顶部通过 `@use "sass:color";` 来引入颜色模块。官方推荐优先使用 `color.scale()`，因为它能更直观地按比例调整颜色，结果通常更符合预期。

### 🧮 数学函数 (Math Functions)

用于在样式表中进行数值计算。

| 功能描述 | Less 函数示例 | SCSS 函数示例 |
| :--- | :--- | :--- |
| **向上取整** | `ceil(2.1)` → `3` | `ceil(2.1)` → `3` |
| **向下取整** | `floor(2.9)` → `2` | `floor(2.9)` → `2` |
| **四舍五入** | `round(2.5)` → `3` | `round(2.5)` → `3` |
| **绝对值** | `abs(-10px)` → `10px` | `abs(-10px)` → `10px` |
| **百分比转换** | `percentage(0.5)` → `50%` | `percentage(0.5)` → `50%` |
| **最大值/最小值** | `min(1px, 2px)` → `1px` | `min(1px, 2px)` → `1px` |
| **平方根** | `sqrt(25)` → `5` | `math.sqrt(25)` → `5` (需 `@use "sass:math"`) |
| **幂运算** | `pow(2, 3)` → `8` | `math.pow(2, 3)` → `8` (需 `@use "sass:math"`) |

> **SCSS 现代化指南**：数学相关的函数大多已整合到 `sass:math` 模块中，使用时需要先 `@use "sass:math";`。

### 📝 字符串函数 (String Functions)

用于处理字符串类型的数据。

| 功能描述 | Less 函数示例 | SCSS 函数示例 |
| :--- | :--- | :--- |
| **字符串长度** | 无直接等价函数 | `str-length("hello")` → `5` |
| **查找子串** | 无直接等价函数 | `str-index("hello", "e")` → `2` |
| **插入字符串** | 无直接等价函数 | `str-insert("hello", " world", 6)` → `"hello world"` |
| **转大写/小写** | 无直接等价函数 | `to-upper-case("hello")` → `"HELLO"` |
| **字符串转义** | `e("hello")` | `unquote("hello")` |

> **SCSS 现代化指南**：字符串函数通常位于 `sass:string` 模块，需要 `@use "sass:string";`。

### 🔍 类型函数 (Type Functions)

用于检测或转换数据类型。

| 功能描述 | Less 函数示例 | SCSS 函数示例 |
| :--- | :--- | :--- |
| **判断是否为数字** | `isnumber(5)` → `true` | `math.is-unitless(5)` 或 `type-of(5) == "number"` |
| **判断是否为字符串** | `isstring("hello")` → `true` | `type-of("hello") == "string"` |
| **判断是否为颜色** | `iscolor(#fff)` → `true` | `type-of(#fff) == "color"` |

### 💎 总结与核心建议

*   **Less**：内置函数体系稳定且直观，`darken()`、`lighten()` 等函数可放心使用，无需额外模块引入。
*   **SCSS (Sass)**：正处在从旧全局函数向新模块化系统的过渡期。**强烈建议**在新项目或重构时，全面采用 `@use "sass:color";` 及 `color.adjust()` / `color.scale()` 的现代写法，以拥抱未来，并避免在处理颜色时遇到意料之外的结果。

---

关于:deep() 可能出现优先级问题 可用 ! importent 尝试

---

playwright是什么

喜欢

不喜欢
FIM（Fill-In-the-Middle）格式是一种训练和推理策略，允许语言模型在已知文本的前缀和后缀的情况下，生成或填充中间缺失的内容。
FIM的基本概念
FIM技术的核心在于通过在训练数据中插入特殊标记，帮助模型理解和执行“中间填充”任务。具体来说，FIM格式通常包括三个部分：

前缀（Prefix）：输入文本的开头部分，提供上下文信息。
后缀（Suffix）：输入文本的结尾部分，提供补充信息。
中间部分（Hole）：需要模型生成的部分，通常用特殊标记（如 <fim_hole>）来表示。
FIM的工作原理
在FIM模式下，模型根据前缀和后缀的上下文，自动推断需要生成的中间部分。例如，在代码生成的场景中，模型可以根据函数的上下文生成函数体的逻辑。FIM的目标是使模型能够在理解了问题的开始和结束部分后，构思中间的实现细节 
知乎
知乎
+1
。

FIM的应用
FIM技术在自然语言处理和代码生成领域得到了广泛应用。通过将文档随机分为三部分（前缀、中间、后缀），并在训练过程中使用这些部分，模型能够学习如何在保持原有生成能力的同时，填充文本中的空白部分。这种方法强调了训练FIM模型的计算效率，尤其是在训练大型语言模型时的重要性 
CSDN
CSDN
+1
。

训练策略
FIM的训练策略通常包括以下几个步骤：

数据转换：将文档中部的文本移至末尾，形成前缀和后缀。
特殊标记的使用：在训练数据中插入特殊标记，以帮助模型识别不同部分。
双向理解能力：通过交替使用前缀和后缀的顺序进行训练，模型学会从双向理解上下文并生成中间内容 
知乎
知乎
+1
。
FIM格式的引入为语言模型的训练和应用提供了新的视角，尤其是在处理复杂的文本生成任务时，能够显著提高模型的表现。
