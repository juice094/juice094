---
title: "Vue 项目一 Day4 答题交互（click / 数据驱动 / 选中反馈）"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 4 · 答题交互（@click + 数据驱动 + 选中反馈）

> 项目一 · 在线考试系统 · Day4（第 4 单元）
> 配套工程：`day4/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day4/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元让题目选项"能点、能选中、能高亮"，并用一张 `answers` 数组把"选了哪题哪个选项"记下来，界面长什么样由数据推导——这是本项目交互部分的核心一课。

| 前端 | 后端类比 |
|---|---|
| `@click` 绑定点击事件 | 给按钮注册事件回调 / Thymeleaf 的 `th:onclick` |
| `answers` 数组记录每题选择 | Service 里维护的 `Map<Integer, Integer> userAnswers` |
| 改 `answers` → 高亮自动重算 | 状态一变视图自动重渲染，不用手动改 DOM |
| `:class="{ selected: answers[index] === i }"` | 按 `status` 字段加 `tag-doing` / `tag-done` 样式 |
| 事件 `.stop` 阻止冒泡 | 异常在子层 catch 掉、不再往上抛 |
| 顶部已答进度 X / N | `answers.stream().filter(a -> a != -1).count()` |
| `console.log` 调试数据 | Java 的 `System.out.println` / slf4j 的 `log.info()` |

---

> 项目一《在线考试系统》第 4 个教学单元：上一单元题目能显示了，本单元让选项"能点、能选中、能高亮"。
> 后端类比（帮你快速对上）：`@click` ≈ 前端给按钮注册的事件回调；"改一个数组，界面自动刷新" ≈ 状态一变、视图自动重渲染，不用自己去改 DOM。

## 今日目标

1. 给选项绑定 `@click`，点一下就选中。
2. 用 `answers` 数组记录每题的选择，数据一变、高亮自动跟着变。
3. 统计已答题数。
4. 理解"数据驱动 UI"这个 Vue 核心思维——不要手动操作 DOM。
5. 学会用 console.log 调试事件传参是否正确。

## 核心知识点

### 1. 事件绑定 @click

**是什么**：`@click` 是 `v-on:click` 的缩写，等号后面写点击时要执行的 JS 代码。这是 Vue 里"用户点按钮 → 执行逻辑"的标准接法。

**为什么**：后端同学写 Thymeleaf 时代，按钮点击要么 submit 表单整页刷新，要么写一堆原生 `document.getElementById('xxx').addEventListener(...)`。Vue 把事件监听直接写在标签上，和 HTML 内聚，不用去 JS 文件里到处找"这个按钮绑了哪个函数"。

**什么时候用**：任何"用户点了要发生点什么"的场景——选选项、点提交、点下一题、点删除，全用 `@click`。

```vue
<!-- 最简写法：直接写一行 JS 表达式 -->
<button @click="count = count + 1">点我+1</button>

<!-- 调函数：函数在 <script setup> 里定义 -->
<li class="option" @click="selectAnswer(0, 2)">点我就选 C</li>
```

**三种写法对照表**：

| 写法 | 语法 | 适用场景 |
| --- | --- | --- |
| 内联表达式 | `@click="count += 1"` | 一行能写完的简单逻辑 |
| 调无参函数 | `@click="reset"` | 函数逻辑独立，模板干净 |
| 调有参函数 | `@click="selectAnswer(index, i)"` | 需要把当前 item/index 传进去 |

**传参详解**：在 v-for 里绑事件，要把当前题目下标和选项下标传进去，否则函数不知道用户点的是哪道题的哪个选项：

```vue
<template>
  <div v-for="(q, index) in questions" :key="q.id">
    <li
      v-for="(opt, i) in q.options"
      :key="i"
      @click="selectAnswer(index, i)"
    >
      {{ opt }}
    </li>
  </div>
</template>
```

**`$event` 是什么**：如果你既想传自己的参数，又想拿到原生事件对象（比如阻止冒泡），用 `$event`：

```vue
<!-- $event 是 Vue 提供的原生 DOM 事件对象 -->
<button @click="handleClick(index, $event)">按钮</button>
```

本项目暂时用不到 `$event`，先知道有这东西。

**常见误解**：
- 误解一：`@click="selectAnswer"` 后面要加括号——看情况。`@click="selectAnswer"` 是把函数引用传过去，Vue 自动把原生 event 当参数传给它；`@click="selectAnswer(0, 2)"` 是立即执行表达式。要传自定义参数就必须加括号。
- 误解二：`@click` 只能绑按钮——任何标签都能绑，li、div、span 都行。本项目选项就是 li。

> 💡 后端同学先对个坐标：`@click="selectAnswer(index, i)"` ≈ 你在 Thymeleaf 里写 `th:onclick="selectAnswer(${index}, ${i})"`。区别是 Thymeleaf 拼出的 onclick 是全局 JS 函数，Vue 是组件作用域内的函数，不用挂到 window 上。

### 2. 数据驱动 UI：answers 数组

**是什么**：用一个 `answers` 数组记录每题选了哪个选项下标，`-1` 表示这题还没选。**点击只改数据，不直接改 DOM**；高亮由 `:class` 根据数据自动算出来。

**为什么**：这是 Vue 和原生 JS 最大的思维差别。原生 JS 你点了选项要写 `document.querySelector('.option').classList.add('selected')`，手动改 DOM——繁琐、容易漏、状态一多就乱。Vue 的方式是：你只维护"数据"（answers 数组），DOM 长什么样由数据推导出来。数据变了，DOM 自动跟着变。

**什么时候用**：任何"界面状态"——选中了哪个、勾选了几个、展开了哪个面板、当前是第几页——都应该是数据，而不是 DOM 上的 class。

```vue
<script setup>
import { ref } from 'vue'

// 题目沿用 Day3 的 questions
const questions = ref([
  { id: 1, title: '下列哪个是 JS 关键字？', options: ['var', 'function', 'include', 'class'], answer: 0 },
  { id: 2, title: 'Vue 是前端框架吗？', options: ['正确', '错误'], answer: 0 }
])

// answers 长度 = 题目数，初始全是 -1（未选）
// 用 map 生成：questions 有几题，就有几个 -1
const answers = ref(questions.value.map(() => -1))

// 点了第 qIndex 题、第 optIndex 个选项：把记录改成 optIndex
function selectAnswer(qIndex, optIndex) {
  // 注意脚本里改 ref 要 .value
  // 用 splice 替换指定下标，Vue 能监听到
  answers.value.splice(qIndex, 1, optIndex)
}
</script>
```

**answers 数组初始值为什么是 `-1`**：选项下标从 0 开始，用 `-1` 当"未选"哨兵——这样 `answers[i] === -1` 一眼判断"这题没答"，`answers[i] >= 0` 就是"答了，选了第几个"。如果用 `null` 或 `undefined`，后面判等和 includes 都麻烦。

**模板里把点击和高亮都绑上去**：

```vue
<template>
  <div v-for="(q, index) in questions" :key="q.id" class="question">
    <h3>{{ index + 1 }}. {{ q.title }}</h3>
    <ul class="options">
      <li
        v-for="(opt, i) in q.options"
        :key="i"
        class="option"
        :class="{ selected: answers[index] === i }"
        @click="selectAnswer(index, i)"
      >
        {{ String.fromCharCode(65 + i) }}. {{ opt }}
      </li>
    </ul>
  </div>
</template>
```

**高亮逻辑怎么读**：`:class="{ selected: answers[index] === i }"`——
- 当前这道题是 `index`，answers 里第 index 项就是用户在这题选的下标。
- 正在渲染的这个选项下标是 `i`。
- 如果 `answers[index] === i`，说明"用户在这题选的就是我"，加 `selected` 类，高亮。
- 否则不加类，普通样式。

> 单选题天然互斥：同一题再点另一个选项，`answers[index]` 被直接覆盖成新下标，旧的高亮自动消失，不用额外做"取消别的选项"。这就是数据驱动的好处——你不用遍历取消，只要改一个数字，Vue 自动重算所有 class。

**常见误解**：
- 误解一：点了新选项要手动把旧选项的 selected 类去掉——不要。数据驱动，改 answers 数组就行，class 自动重算。
- 误解二：`answers.value[qIndex] = optIndex` 直接赋值就行——Vue 3 里其实能触发，但为了稳妥（特别是和老代码混着看），用 splice 或整体替换更明确。

> 💡 后端同学先对个坐标：`answers` 数组 ≈ 你在 Service 里维护的一个 `Map<Integer, Integer> userAnswers`（题目 id → 选中选项下标）。Vue 把这个 Map 直接当成响应式数据，一改视图就变。你写 Java 时改完 Map 还得手动调接口返回新页面，Vue 不用。

### 3. CSS 选中反馈

**是什么**：`.option` 是默认样式，`.option.selected` 是选中态。class 由 `:class` 动态加，CSS 只负责"被加了 selected 这个类时长什么样"。

```css
.option {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  cursor: pointer;          /* 鼠标移上去变手型，提示可点 */
  transition: all 0.15s ease;
}

/* 未选中 hover：浅灰底 */
.option:hover {
  background: #f9fafb;
}

/* 被选中的选项：底色 + 边框 + 文字色一起变 */
.option.selected {
  background: #eef2ff;
  border-color: #4f46e5;
  color: #4f46e5;
}
```

**常见误解**：
- 误解一：选中样式要写在 JS 里——不要。样式全在 CSS，JS 只负责加不加 class。这是关注点分离。
- 误解二：`cursor: pointer` 没用——它告诉用户"这个能点"，没有它用户以为是死文字。

> 💡 后端同学先对个坐标：这就是"状态 → 样式"映射。后端项目里你也会根据 `status` 字段给标签加 `tag-doing` / `tag-done` class，CSS 里写两种颜色。一模一样。

### 4. 已答题数统计

**是什么**：顶部显示"已答 X / 共 N 题"，X 随用户点选实时变化。

**为什么**：用户需要知道自己进度。这个数字也是"派生值"——不用单独维护一个 answeredCount 变量，从 answers 数组算出来就行。

**基础写法**：在 script 里写个函数，模板里调：

```vue
<script setup>
// 数一下已答了几题
function answeredCount() {
  // filter 把不等于 -1 的挑出来，length 就是数量
  return answers.value.filter(a => a !== -1).length
}
</script>

<template>
  <p class="progress">已答 {{ answeredCount() }} / 共 {{ questions.length }} 题</p>
</template>
```

**为什么每次都要调函数**：模板里 `{{ answeredCount() }}` 会在 answers 变化时自动重新执行（因为它依赖 answers.value）。这就是响应式——answers 变了，函数重新跑，页面数字更新。

**进阶写法**：用 `filter` + `length` 是最直观的。后续单元会学 `computed`，写起来更优雅，但原理一样。

```js
// 等价写法：用 reduce 累加
function answeredCount() {
  return answers.value.reduce((count, a) => a !== -1 ? count + 1 : count, 0)
}
```

**常见误解**：
- 误解一：answeredCount 要自己维护一个变量，每次 selectAnswer 时 +1——不要。从 answers 派生就够了，自己维护容易和实际状态不一致。
- 误解二：模板里写 `{{ answers.filter(...) }}` 太长不能接受——可以，但逻辑复杂了就抽到 script 里写函数，模板只调函数名。

> 💡 后端同学先对个坐标：`answeredCount()` ≈ 你在 Service 里 `answers.stream().filter(a -> a != -1).count()`。Vue 会自动在依赖变化时重新跑这个"查询"，不用你手动触发。

### 5. 事件冒泡与 .stop 修饰符

**是什么**：点击选项时，事件会从被点的 li 一层层往外"冒泡"到父级 ul、div、body。如果父级也绑了 click，会一起被触发。

**为什么**：这是浏览器默认行为。本项目暂时遇不到麻烦（选项 li 外层没有别的 click），但要先知道——以后做"选项里嵌个删除按钮"时，点删除按钮会同时触发"选中这道题"，就是冒泡在搞鬼。

```vue
<!-- .stop 修饰符：阻止事件继续冒泡 -->
<li @click.stop="onDelete">删除这题</li>
```

本项目先知道有这回事，遇到了再用。

> 💡 后端同学先对个坐标：事件冒泡 ≈ Spring 里的异常向上抛——子方法抛了异常，外层 try-catch 也会接到。`.stop` ≈ 在子方法里 catch 掉不再往上抛。

### 6. 完整答题页串讲

把本单元所有点拼起来，一个能点选的 `ExamDetail.vue`：

```vue
<script setup>
import { ref } from 'vue'

const questions = ref([
  {
    id: 1,
    type: '单选',
    title: '下列哪个是 JavaScript 声明变量的关键字？',
    options: ['var', 'function', 'include', 'class'],
    answer: 0
  },
  {
    id: 2,
    type: '单选',
    title: 'Vue 组件中模板写在哪个标签里？',
    options: ['<script>', '<template>', '<style>', '<body>'],
    answer: 1
  },
  {
    id: 3,
    type: '判断',
    title: 'Vue 是一个前端框架。',
    options: ['正确', '错误'],
    answer: 0
  }
])

// answers：每题选了哪个下标，-1 表示未答
const answers = ref(questions.value.map(() => -1))

// 点选项：把第 qIndex 题的答案改成 optIndex
function selectAnswer(qIndex, optIndex) {
  answers.value.splice(qIndex, 1, optIndex)
}

// 已答数
function answeredCount() {
  return answers.value.filter(a => a !== -1).length
}

// 下标转字母
function letter(i) {
  return String.fromCharCode(65 + i)
}
</script>

<template>
  <div class="paper">
    <h2>在线考试</h2>
    <p class="progress">
      已答 {{ answeredCount() }} / 共 {{ questions.length }} 题
    </p>

    <div v-for="(q, index) in questions" :key="q.id" class="question">
      <h3 class="q-title">{{ index + 1 }}. {{ q.title }}</h3>
      <ul class="options">
        <li
          v-for="(opt, i) in q.options"
          :key="i"
          class="option"
          :class="{ selected: answers[index] === i }"
          @click="selectAnswer(index, i)"
        >
          {{ letter(i) }}. {{ opt }}
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.paper { padding: 24px; max-width: 720px; margin: 0 auto; }
.progress { color: #666; margin-bottom: 20px; }
.question { margin-bottom: 20px; }
.q-title { font-size: 16px; margin-bottom: 10px; }
.options { list-style: none; padding: 0; }
.option {
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.option:hover { background: #f9fafb; }
.option.selected {
  background: #eef2ff;
  border-color: #4f46e5;
  color: #4f46e5;
}
</style>
```

这段代码是项目一的核心交互——用户点选项，answers 数组更新，高亮自动切换，进度数字自动变。下一个单元加提交判分。

> 💡 后端同学先对个坐标：`selectAnswer(qIndex, optIndex)` ≈ 后端写的 `@PostMapping("/answer")` 接口，把"用户选了哪题哪个选项"存起来。区别是后端要写库，前端直接改内存数组。

### 7. 调试技巧：怎么知道数据对不对

**是什么**：前端没有断点调试环境时，最快的办法是 `console.log` 把数据打出来。再高级一点装 Vue DevTools 浏览器插件，能直接看组件的 ref 值。

**什么时候用**：点了选项页面没反应？先在 selectAnswer 开头打一行 log，看函数到底被调了没、参数是什么。

```js
function selectAnswer(qIndex, optIndex) {
  console.log('选中：题', qIndex, '选项', optIndex)   // 调试用
  answers.value.splice(qIndex, 1, optIndex)
  console.log('answers 现在是', answers.value)
}
```

打开浏览器开发者工具 Console 面板，点选项就能看到打印。调试完记得删掉 console.log（不删也不影响运行，但代码整洁角度该删）。

**F12 面板速查**：

| 面板 | 看什么 |
| --- | --- |
| Elements | DOM 结构，看 class 到底加上没 |
| Console | 报错、console.log 输出 |
| Network | 网络请求（本项目前期没请求，用不上） |

**常见误解**：
- 误解一：console.log 要删干净不然上线出问题——不会，浏览器看到 log 不影响功能。但养成习惯调试完删掉。
- 误解二：页面错了先猜——不要猜，先看 Console 红色报错，90% 的问题报错里写得很明白。

> 💡 后端同学先对个坐标：console.log ≈ Java 里 `System.out.println` 或 slf4j 的 `log.info()`。Vue DevTools ≈ 你在 IDEA 里断点看变量值。

### 8. 事件修饰符速查

除了 `.stop`，Vue 还提供一组事件修饰符，后端同学混个脸熟：

| 修饰符 | 作用 | 场景 |
| --- | --- | --- |
| `@click.stop` | 阻止冒泡 | 子元素按钮不想触发父级点击 |
| `@click.prevent` | 阻止默认行为 | 表单提交不想整页刷新 |
| `@click.once` | 只触发一次 | 防重复提交按钮 |
| `@keyup.enter` | 按回车才触发 | 输入框回车提交 |

```vue
<!-- 实战片段：提交按钮防重复点击 -->
<button @click.once="submit">提交试卷</button>
```

本项目主用 `@click` 裸绑，知道这些修饰符存在即可，后面遇到具体场景再用。

> 💡 后端同学先对个坐标：`.stop` ≈ 异常在子层 catch 掉不再抛；`.prevent` ≈ Controller 里你把表单提交的默认 redirect 拦截下来改成 AJAX。都是"改变默认行为"。

### 9. 数据驱动 vs 命令式 DOM：思维转换

**是什么**：这是 Vue 最核心的思维转换。原生 JS / jQuery 时代，你要做"点选项高亮"，代码长这样：

```js
// ❌ 命令式：手动找到 DOM、手动加 class
document.querySelectorAll('.option').forEach(el => {
  el.addEventListener('click', function() {
    // 先把所有 option 的 selected 去掉
    document.querySelectorAll('.option').forEach(o => o.classList.remove('selected'))
    // 再给当前点的加上
    this.classList.add('selected')
  })
})
```

Vue 的方式是：

```js
// ✅ 声明式：只改数据，DOM 由 Vue 根据数据生成
function selectAnswer(qIndex, optIndex) {
  answers.value.splice(qIndex, 1, optIndex)
}
// 模板里 :class="{ selected: answers[index] === i }" 自动反映状态
```

**为什么这是重点**：后端同学做后端是"声明式"的——你写 SQL `select * from question where id=?`，不用管数据库怎么遍历索引。Vue 的模板也是声明式——你写"这个 div 长什么样当数据是什么样"，不用管 Vue 怎么找 DOM、怎么改 class。

**对照表**：

| 维度 | 命令式（原生 JS / jQuery） | 声明式（Vue） |
| --- | --- | --- |
| 改 UI | 手动 `el.classList.add` | 改数据，Vue 自动算 UI |
| 状态多了 | 到处操作 DOM，容易漏 | 数据是唯一真相源 |
| 心智负担 | 要记 DOM 结构 | 只关心数据 |

本项目规模小，两种写法差距不大；但项目二（模型实验管理平台）一上规模，命令式写法就会让你痛不欲生。现在养成"改数据不碰 DOM"的习惯，后面省大事。

> 💡 后端同学先对个坐标：SQL 是声明式——你说"要什么"，数据库决定"怎么取"。Vue 模板也是声明式——你说"数据长这样时 UI 长这样"，Vue 决定"怎么改 DOM"。你写 Java 时不会手动操作 JDBC ResultSet 逐行拼 HTML，Vue 也不让你手动拼 DOM。

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| 坑 1：@click 传参写法混乱 | 没加括号却想拿 index，拿到的是原生 event 对象 | 要传自定义参数就加括号；要同时拿 event，用 `$event` 占位 |
| 坑 2：单选互斥没实现 | 点了 A 又点 C，A、C 同时高亮 | 用 `splice` 直接覆盖 `answers[index]`，不要写成 push 数组 |
| 坑 3：answers 长度与题目数不一致 | `answers[index]` 报 undefined，或点第 3 题越界 | 初始化 `answers = ref(questions.value.map(() => -1))`，与题目数对齐 |
| 坑 4：v-for 内事件没正确传 index | 点任何选项，高亮都跑到第一题 | v-for 里绑事件要把 (index, i) 两个下标都传进去 |
| 坑 5：点击选项内子元素重复触发 | 点选项里的小图标，同时触发了"选中选项"和"图标自己的事件" | 图标自己的事件加 `.stop` 修饰符阻止冒泡 |
| 坑 6：改了 answers 但高亮没变 | 数据确实变了，页面高亮没动（脚本里改 ref 漏了 `.value`） | 明确触发响应式：`answers.value.splice(qIndex, 1, optIndex)` |
| 坑 7：`:class` 里读 answers 忘了 .value | 模板里写 `answers.value[index]` 报错 | 模板里 ref 自动解包，直接写 `answers[index]` |
| 坑 8：cursor 没设 | 选项看着像死文字，用户不知道能点 | 给 `.option` 加 `cursor: pointer` |
| 坑 9：selectAnswer 里 splice 参数写错 | 只传两个参数，删了没补值，answers 长度变短 | 传三个参数：`splice(qIndex, 1, optIndex)` |
| 坑 10：v-for 里 @click 绑错标签 | 绑在外层 `<ul>` 上，点任何选项都拿不到具体 i | `@click` 绑在 v-for 所在的 `<li>` 标签上 |

### 坑 1：@click 事件传参写法混乱

- **现象**：写了 `@click="selectAnswer"`，函数里却想拿 index，结果拿到的是原生 event 对象。
- **为什么**：不加括号时，Vue 把原生 event 当第一个参数传进去；加了括号 `@click="selectAnswer(index, i)"`，才按你写的传参。
- **正确做法**：要传自定义参数就加括号；要同时拿 event，用 `$event` 占位。

```vue
<!-- ✅ 传自定义参数 -->
<li @click="selectAnswer(index, i)">

<!-- ✅ 同时传自定义参数和原生 event -->
<li @click="selectAnswer(index, i, $event)">
```

### 坑 2：单选互斥没实现

- **现象**：点了 A 又点 C，结果 A 和 C 同时高亮。
- **为什么**：你在 selectAnswer 里可能写成了"把新选项加进一个数组"，而不是"覆盖 answers[index]"。单选题应该是"这题的答案只有一个"，直接覆盖。
- **正确做法**：

```js
// ✅ 直接覆盖：这题答案变成 optIndex，旧值自动失效
function selectAnswer(qIndex, optIndex) {
  answers.value.splice(qIndex, 1, optIndex)
}
```

不要写成 `answers.value[qIndex].push(optIndex)` 这种"多选"逻辑——那是多选题的做法。

### 坑 3：answers 长度与题目数不一致

- **现象**：`answers[index]` 报错 undefined，或者点第 3 题时越界。
- **为什么**：`answers` 初始长度不是题目数。你可能写了 `answers.value = []` 空数组，或者题目数变了（比如动态加题）但 answers 没跟着变。
- **正确做法**：初始化时严格和题目数对齐：

```js
// ✅ questions 有几题，answers 就有几个 -1
const answers = ref(questions.value.map(() => -1))
```

判题时统一用 `-1` 表示未答，`answers.includes(-1)` 就能知道有没有漏答。

### 坑 4：v-for 内事件没正确传 index

- **现象**：点任何选项，高亮都跑到第一题去了。
- **为什么**：`@click="selectAnswer(i)"` 只传了选项下标，没传题目下标，函数里 `qIndex` 写死成 0 或没传。
- **正确做法**：v-for 里绑事件，两个下标都要传：

```vue
<!-- ✅ index 是题目下标，i 是选项下标，都要传 -->
<li @click="selectAnswer(index, i)">...</li>
```

### 坑 5：点击选项内子元素重复触发

- **现象**：选项里嵌了个小图标或按钮，点图标时同时触发了"选中选项"和"图标自己的事件"。
- **为什么**：事件冒泡——点图标，事件先在图标上触发，再冒泡到外层 li 上的 @click。
- **正确做法**：图标自己的事件加 `.stop` 修饰符阻止冒泡：

```vue
<li @click="selectAnswer(index, i)">
  选项文字
  <span @click.stop="onIconClick">图标</span>
</li>
```

本项目选项里暂时不嵌子元素，先知道原因。

### 坑 6：改了 answers 但高亮没变

- **现象**：`selectAnswer` 里改了 answers，控制台打 log 看数据确实变了，但页面高亮没动。
- **为什么**：脚本里改 ref 没加 `.value`；或者改的方式 Vue 监听不到（老 Vue 2 时代的下标赋值坑，Vue 3 已修，但写法不规范）。
- **正确做法**：

```js
// ❌ 可能监听不到
answers[qIndex] = optIndex

// ✅ 明确触发响应式
answers.value.splice(qIndex, 1, optIndex)
```

### 坑 7：`:class` 里读 answers 忘了 .value

- **现象**：模板里写 `answers.value[index] === i`，报错。
- **为什么**：模板里 ref 自动解包，不要写 `.value`。
- **正确做法**：

```vue
<!-- ❌ 模板里不要 .value -->
<li :class="{ selected: answers.value[index] === i }">

<!-- ✅ 模板里直接用 answers -->
<li :class="{ selected: answers[index] === i }">
```

### 坑 8：cursor 没设，用户不知道能点

- **现象**：选项看着像死文字，用户不知道能点。
- **为什么**：li 默认鼠标移上去是箭头，不是手型。
- **正确做法**：给 `.option` 加 `cursor: pointer`。

```css
.option { cursor: pointer; }
```

### 坑 9：selectAnswer 里改了 answers 但 splice 参数写错

- **现象**：`answers.splice(qIndex, 1)` 只传了两个参数，把那一项删了没补新值，answers 长度变短。
- **为什么**：splice 签名是 `splice(开始下标, 删除几个, 插入的新值)`。只传两个参数就是"删掉一项不补"，数组就短了。
- **正确做法**：传三个参数——开始下标、删 1 个、补新值：

```js
// ❌ 删了没补
answers.value.splice(qIndex, 1)

// ✅ 删 1 个，补 optIndex
answers.value.splice(qIndex, 1, optIndex)
```

### 坑 10：v-for 里 @click 绑错了标签

- **现象**：点击事件绑在 `<ul>` 上而不是 `<li>` 上，点任何选项都拿不到具体 i。
- **为什么**：事件要绑在你真正想让用户点的那个元素上。绑在 ul 上，你就拿不到 i（因为 i 是 li 循环里的）。
- **正确做法**：@click 绑在 v-for 所在的那个标签上。

```vue
<!-- ❌ 绑在外层 ul，拿不到 i -->
<ul @click="selectAnswer(index, i)">
  <li v-for="(opt, i) in q.options">...</li>
</ul>

<!-- ✅ 绑在 li 上，i 就在作用域里 -->
<ul>
  <li v-for="(opt, i) in q.options" @click="selectAnswer(index, i)">...</li>
</ul>
```

## 随堂练习

### 基础练习

1. 点某题的 A，再点同一题的 C，确认只有 C 高亮（单选互斥）。
2. 在顶部显示"已答 X / 共 N 题"，每点一下数字跟着变。
3. 给未选中的选项加一个 hover 浅灰底色，和 D2 的卡片 hover 思路一致。
4. 故意点一下选项后，在控制台 `console.log(answers.value)`，确认数据确实改了。

### 进阶练习

5. 给选中的选项加一个小勾 "✓" 在最前面（用 `:class` 控制，或者用 `{{ answers[index] === i ? '✓' : '' }}` 这种插值）。
6. 加一个"重置"按钮，点击后 answers 全部回到 -1，所有高亮消失。
7. 给已答题目在题号旁标个小圆点（答过的点蓝色，未答的灰色），练一下用 `:class` 绑在题号上。
8. 把 `answeredCount` 换成 reduce 写法，确认结果一样。
9. 点选项时在 console.log 里打印当前题目下标和选项下标，确认参数传对。
10. 给每个选项加一个"点击缩放 0.98"的反馈（`:active` 伪类，按下时缩小一点，松开恢复）。

## 挑战题

### 挑战 1：上一题 / 下一题

**题干**：一次只显示一道题（不要所有题都摊在页面上），底部加"上一题 / 下一题"两个按钮，切换查看。

**提示**：维护一个 `current` 数字下标 ref，初始 0。模板里只渲染 `questions[current]` 那道题。按钮点击时 `current--` 或 `current++`。

**参考思路**：
- 数据：`const current = ref(0)`。
- 模板：不要 v-for 所有题，改成直接渲染 `questions[current]`（注意是 `questions[current]`，因为模板里 ref 自动解包，不用 .value；但 script 里读要 `questions.value[current]`）。
- 按钮：
  - 上一题：`@click="current > 0 && current--"`，到第一题就禁用。
  - 下一题：`@click="current < questions.length - 1 && current++"`，到最后一题禁用。
- 选项点击时 `selectAnswer(current, i)`——因为现在只显示当前题，qIndex 就是 current。

### 挑战 2：答完自动跳到下一题

**题干**：用户点选某题答案后，自动跳到下一题。最后一题答完不跳。

**提示**：在 `selectAnswer` 函数末尾加一行——如果不是最后一题，就 `current++`。

**参考思路**：
- `selectAnswer(qIndex, optIndex)` 里，先 splice 改 answers。
- 然后判断：如果 `qIndex < questions.value.length - 1`，就 `current.value = qIndex + 1`。
- 注意：最后一题（qIndex === length-1）答完不跳。

### 挑战 3：题号导航条

**题干**：顶部显示一排小数字按钮（1、2、3、4、5），点哪个数字就跳到哪题。已答的数字显示蓝色，未答的灰色。

**提示**：数字条用 v-for 渲染 `questions.length` 个按钮；每个按钮的 class 根据 `answers[i] !== -1` 判断；点击把 current 设为 i。

**参考思路**：
- 数字条：`<span v-for="(q, i) in questions" :key="q.id" :class="...">{{ i + 1 }}</span>`。
- class：`:class="{ done: answers[i] !== -1, active: i === current }"`。
- 点击：`@click="current = i"`。

### 挑战 4：多选题雏形（思路即可）

**题干**：把某道题改成多选——选项可多选，answers 里这道题存一个数组而不是一个数字。

**提示**：本题先想思路不用真实现。想想：如果 answers 里第 qIndex 项是 `[0, 2]`（选了 A 和 C），selectAnswer 函数要怎么改？

**参考思路**：
- 初始化时多选题那道的 answers[qIndex] 应该是 `[]` 而不是 `-1`。
- selectAnswer 变成 toggle：点了 i，如果已在数组里就删掉，不在就加进去。
- 高亮判断变成 `answers[qIndex].includes(i)`。
- 本项目先做单选，知道多选是"数组存多值"即可。

## 验收点

- [ ] 点选项能选中，选中项高亮（边框 / 底色变化）。
- [ ] 同一题再点其他选项，选中自动切换（单选互斥），不会出现两个高亮。
- [ ] 已答题数统计正确，随点选实时更新。
- [ ] 未答题（`-1`）状态正常，没有任何高亮。
- [ ] `answers` 数组长度和题目数一致，初始全为 -1。
- [ ] 脚本里改 ref 都加了 `.value`，模板里读 ref 都没加 `.value`。
- [ ] v-for 里 @click 正确传了 (index, i) 两个下标。
- [ ] 选项 hover 有反馈，鼠标移上去是手型（cursor: pointer）。
- [ ] 浏览器控制台无报错。
- [ ] 选完答案刷新数据，高亮和进度数字自动跟着变（数据驱动）。

## 本日指令速查

| 写法 | 作用 |
| --- | --- |
| `v-on:click`（`@click`） | 绑定点击事件 |
| `@click="fn"` | 绑函数引用（自动传原生 event） |
| `@click="fn(a, b)"` | 绑函数并传自定义参数 |
| `@click="doSomething($event)"` | 同时拿原生事件对象 |
| `@click.stop` | 阻止事件冒泡 |
| `:class="{ selected: 条件 }"` | 条件成立才加 `selected` 类 |
| `ref([...])` | 声明一个响应式数组数据 |
| `arr.map(() => -1)` | 把题目数组映射成 answers 初始值 |
| `arr.splice(idx, 1, x)` | 替换数组指定位置元素 |
| `arr.filter(a => a !== -1)` | 过滤出已答的题 |
| `arr.includes(-1)` | 判断是否有未答（-1） |
| `function fn() { ... }` | 在 `<script setup>` 里定义函数 |
| `cursor: pointer` | 鼠标移上去变手型 |
| `@click.stop` | 阻止事件冒泡 |
| `@click.prevent` | 阻止默认行为 |
| `@click.once` | 只触发一次 |
| `console.log(x)` | 调试打印 |
| `:active` 伪类 | 鼠标按下时的样式 |
| `console.log(...)` | 调试打印数据 |
| `filter(a => a !== -1).length` | 统计已答数 |
| `splice(idx, 1, val)` | 响应式数组替换 |

## 今日配套检查点工程

- 代码目录：`day4/代码/`
- 启动方式：

```bash
cd day4/代码
npm install
npm run dev
```

- 该工程已实现本日全部教学点：选项点选 + 选中高亮反馈 + 已答题数统计。

> 本单元小结：本单元做的事，相当于给表单加了"单选按钮组"——用户点选、互斥、高亮、显示已选数。关键是理解"改数据不改 DOM"这个思维，后面所有交互（勾选、展开、分页）都是这个套路。
