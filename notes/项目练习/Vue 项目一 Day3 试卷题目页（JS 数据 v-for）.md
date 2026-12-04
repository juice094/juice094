---
title: "Vue 项目一 Day3 试卷题目页（JS 数据 v-for）"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 3 · 试卷题目页（JS 数据 + v-for）

> 项目一 · 在线考试系统 · Day3（第 3 单元）
> 配套工程：`day3/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day3/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元进入试卷页，把题目数据用 JS 数组 + 对象组织好，再用 `v-for` 自动把题目、选项和自动题号字母渲染出来。

| 前端 | 后端类比 |
|---|---|
| `questions` 数组 + 对象 | DTO / 实体类（一张表的行） |
| `v-for="q in questions"` | 后端模板里的 `for` 循环（JSP 的 `<c:forEach>`） |
| `questions` 数组 | `questionMapper.selectList(null)` 查出来的 `List<QuestionDO>` |
| `:key="q.id"` | MyBatis `<foreach>` 时每条记录带的主键 id（列表更新靠主键定位哪行变了） |
| 嵌套 v-for（题目套选项） | 双层 for 循环：外层 `for (Question q : questions)`，内层 `for (String opt : q.getOptions())` |
| `ref([...])` 响应式数组 | 被监听的 `List<Question>`——任何增删改视图自动刷新（Java 里改 List 前端不会知道，得重发接口） |
| 插值 `{{ q.title }}` | Thymeleaf 的 `[[${q.title}]]` / JSP 的 `${item.title}` |
| `String.fromCharCode(65 + i)` | 后端 Excel 导出时把列号转 A/B/C 列头的工具方法 |
| JS 数组方法 `filter` / `map` / `reduce` | Java Stream API 的 `stream().filter()` / `map()` / `reduce()` |
| 完整的 `ExamDetail.vue` | `ExamDetailController` + `examDetail.html` |

---

> 项目一《在线考试系统》第 3 个教学单元：本单元进入试卷页，用 JS 把题目数据组织好，再用 `v-for` 自动渲染出来。
> 后端类比（帮你快速对上）：题目数据 ≈ 后端的 DTO / 实体类（一张表的行）；`v-for` ≈ 后端模板里的 `for` 循环遍历列表。

---

## 今日目标

1. 用 JS 数组 + 对象组织一套试卷数据。
2. 用 `v-for` 把题目和选项渲染到页面。
3. 自动生成题号和 A / B / C / D 选项字母。
4. 搞懂 `:key` 为什么必须用唯一 id，而不是数组下标。

## 核心知识点

### 1. JS 数组 + 对象：题目数据结构

**是什么**：每道题是一个 JS 对象，字段统一约定；所有题放进一个数组。本单元只负责渲染，判分留到后续单元。

**为什么**：后端同学天天写实体类——一张考试表有 id、科目、时长，一张题目表有 id、题干、选项、答案。前端没有数据库，就用 JS 数组 + 对象把这张表"内存里模拟出来"。后面接真实后端接口时，把这个数组换成接口返回值就行，模板一行不用改。

**什么时候用**：任何"列表/表格/重复块"的数据，都该先想清楚对象字段，再用数组装起来。不要把 5 道题写死成 5 段 HTML——那样加第 6 题要复制粘贴一大段。

每道题对象字段约定：`{ id, type, title, options, answer }`。

```js
import { ref } from 'vue'

// 后端视角：这就是一张"题目表"，每行一道题
const questions = ref([
  {
    id: 1,
    type: '单选',
    title: '下列哪个是 JavaScript 声明变量的关键字？',
    options: ['var', 'function', 'include', 'class'],
    answer: 0        // 正确选项在 options 里的下标（0 对应 A）
  },
  {
    id: 2,
    type: '判断',
    title: 'Vue 是一个前端框架。',
    options: ['正确', '错误'],
    answer: 0
  }
])
```

**字段含义对照表**：

| 字段 | 类型 | 说明 | 后端类比 |
| --- | --- | --- | --- |
| `id` | number | 题目唯一 id，v-for 的 key | 主键 id |
| `type` | string | '单选' / '判断' | 题型枚举 |
| `title` | string | 题干文字 | 题目内容 |
| `options` | string[] | 选项数组 | 选项表 |
| `answer` | number | 正确选项在 options 里的下标 | 正确答案编号 |

**进阶写法**：再加几道题凑够一整套，注意判断题只有两个选项：

```js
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
  },
  {
    id: 4,
    type: '判断',
    title: 'v-for 可以不加 :key。',
    options: ['正确', '错误'],
    answer: 1
  },
  {
    id: 5,
    type: '单选',
    title: 'npm run dev 启动的是什么？',
    options: ['生产服务器', '开发服务器', '数据库', '编译器'],
    answer: 1
  }
])
```

**常见误解**：
- 误解一：`answer: 0` 是选 A 的意思——是，但它是"下标 0"，不是"字母 A"。字母 A 是渲染时算出来的，数据里只存下标。
- 误解二：对象字段名随便取——一旦定了 `title` / `options` / `answer` 这几个名字，模板里就按这个名字读，前后必须一致。改字段名要同步改模板。

> 💡 后端同学先对个坐标：这个 `questions` 数组 ≈ 你从 `questionMapper.selectList(null)` 查出来的 `List<QuestionDO>`。每个对象 ≈ 一行数据库记录。区别只是后端从数据库查，前端这里先写死在代码里模拟。

### 2. v-for 渲染列表 + :key

**是什么**：`v-for="(item, index) in 数组"` 把数组每一项循环渲染成一段 DOM。`index` 从 0 开始。**每段循环都要加 `:key`**，且用唯一 id。

**为什么**：后端同学在 JSP 里写 `<c:forEach items="${list}" var="item">` 也是这个套路。Vue 的 v-for 本质一样，但多了一个 `:key` 要求——key 是 Vue 高效、正确更新列表的依据。当数组增删排序时，Vue 靠 key 认出"哪个 DOM 是哪道题"，只更新变化的部分，而不是整个列表重建。

**什么时候用**：只要 DOM 结构是"重复 N 份、每份差一点"，就用 v-for。考试列表、题目列表、选项列表、用户评论列表，全是 v-for 的活。

```vue
<template>
  <div v-for="(q, index) in questions" :key="q.id" class="question">
    <h3 class="q-title">{{ index + 1 }}. [{{ q.type }}] {{ q.title }}</h3>
    <ul class="options">
      <!-- 选项也要循环：i 是选项在 options 里的下标 -->
      <li v-for="(opt, i) in q.options" :key="i" class="option">
        {{ letter(i) }}. {{ opt }}
      </li>
    </ul>
  </div>
</template>
```

**v-for 写法对照表**：

| 写法 | 含义 |
| --- | --- |
| `v-for="q in questions"` | 只要 item，不要 index |
| `v-for="(q, index) in questions"` | item + 下标，最常用 |
| `v-for="(value, key) in 对象"` | 遍历对象属性（本项目不用） |
| `v-for="n in 10"` | 直接循环数字 1~10（少用） |

**:key 为什么重要**：

| key 写法 | 后果 |
| --- | --- |
| `:key="q.id"`（唯一 id） | ✅ 增删题时 Vue 能精准复用 DOM，性能好、状态不串 |
| `:key="index"`（数组下标） | ⚠️ 列表中间插入/删除时，Vue 会就地复用 DOM，可能导致输入框内容串题、选中状态错乱 |
| 不写 key | ⚠️ 控制台报警告，Vue 会用 index 兜底，行为同上但有警告 |

**常见错误写法对比**：

```vue
<!-- ❌ 忘了 :key，控制台报 warning -->
<div v-for="q in questions">...</div>

<!-- ❌ 用 index 当 key，中间插题时状态错乱 -->
<div v-for="(q, index) in questions" :key="index">...</div>

<!-- ✅ 用业务唯一 id 当 key -->
<div v-for="q in questions" :key="q.id">...</div>
```

> 💡 后端同学先对个坐标：`:key="q.id"` ≈ 你在 MyBatis 里 `<foreach>` 循环时，每条记录带的主键 id。后端列表更新时也要靠主键定位哪行变了，前端一模一样——只不过后端是 SQL where id=?，前端是虚拟 DOM diff 时靠 key 配对。

### 3. 嵌套 v-for：题目里套选项

**是什么**：一道题里有 4 个选项，题目本身用 v-for 渲染，选项还要再套一层 v-for。两层循环，各自有自己的 index 和 key。

**为什么**：数据结构是"数组里每个对象又有一个 options 数组"，渲染结构就得"外层 div 循环题目，内层 li 循环选项"。嵌套 v-for 是表达嵌套数据的自然方式。

**完整模板**：

```vue
<template>
  <div class="paper">
    <h2>在线考试</h2>

    <!-- 外层：循环每道题 -->
    <div v-for="(q, index) in questions" :key="q.id" class="question">
      <h3 class="q-title">
        {{ index + 1 }}. [{{ q.type }}] {{ q.title }}
      </h3>

      <!-- 内层：循环这道题的选项 -->
      <ul class="options">
        <li
          v-for="(opt, i) in q.options"
          :key="i"
          class="option"
        >
          {{ letter(i) }}. {{ opt }}
        </li>
      </ul>
    </div>
  </div>
</template>
```

**注意 key 不要冲突**：外层用 `q.id`，内层用 `i`（选项下标）。两层 key 作用域是各自循环内部，不会冲突。但别在外层用 `q.id`、内层也想用 `q.id`——内层没有 q.id 这个唯一值，用选项下标 `i` 即可（选项列表一般不增删，用 index 当 key 可接受）。

> 💡 后端同学先对个坐标：这就是双层 for 循环——外层 `for (Question q : questions)`，内层 `for (String opt : q.getOptions())`。翻译成 Vue 模板就是两层 v-for。

### 4. 题号与选项字母

**是什么**：
- 题号：`index` 从 0 开始，`index + 1` 就是 1、2、3…
- 字母：`String.fromCharCode(65)` 是 `'A'`，`66` 是 `'B'`，所以 `String.fromCharCode(65 + i)` 自动出 A / B / C / D。

**为什么**：后端同学别自己存"题号 1、题号 2"——题号是渲染时算出来的派生值，存数据库里反而是冗余。字母同理，选项下标 i=0 就是 A，i=1 就是 B，不用存。

**ASCII 码表对照**（只需要这几行）：

| 数字 | 字符 |
| --- | --- |
| 65 | A |
| 66 | B |
| 67 | C |
| 68 | D |
| 90 | Z |

所以 `65 + i`：i=0 → A，i=1 → B，i=2 → C，i=3 → D。

完整 `<script setup>`：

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
    type: '判断',
    title: 'Vue 是一个前端框架。',
    options: ['正确', '错误'],
    answer: 0
  }
])

// 把选项下标 i 变成 A / B / C / D
function letter(i) {
  return String.fromCharCode(65 + i)
}
</script>
```

**进阶写法**：如果选项超过 26 个（本项目不会），可以扩展成 AA、AB……但考试场景最多 4~6 个选项，`65 + i` 完全够用。

**常见误解**：
- 误解一：题号应该存进数据里——不要。题号是"在列表里排第几"，删一道题后面的题号自动前移，存进去反而要手动维护。
- 误解二：`{{ index }}` 直接显示也行——显示会从 0 开始，用户看着别扭，必须 `+1`。

> 💡 后端同学先对个坐标：`String.fromCharCode(65 + i)` ≈ 你在后端 Excel 导出时，把列号 0/1/2 转成 A/B/C 列头那段工具方法。都是"下标 → 字母"的映射，工具方法写一次到处用。

### 5. 插值 {{ }}：把数据显示到模板

**是什么**：双大括号 `{{ 表达式 }}` 是 Vue 的插值语法，把 JS 表达式的结果显示到页面上。

**为什么**：后端同学在 JSP 里写 `${item.title}`，在 Thymeleaf 里写 `[[${item.title}]]`，都是一回事——把变量值插进 HTML 文本节点。

```vue
<template>
  <!-- 显示变量 -->
  <h2>{{ examName }}</h2>

  <!-- 可以写简单表达式 -->
  <p>题号：{{ index + 1 }}</p>

  <!-- 调用函数 -->
  <p>选项：{{ letter(i) }}</p>

  <!-- 三目运算 -->
  <p>{{ q.type === '判断' ? '判断题' : '单选题' }}</p>
</template>
```

**常见误解**：
- 误解一：`{{ }}` 里能写任意复杂 JS——能写表达式，但不能写语句（`if`、`for`、`var` 不行）。要复杂逻辑放到 `<script>` 里写个函数，模板里调函数。
- 误解二：`{{ }}` 里可以写 HTML 标签——不能，默认是转义输出（防止 XSS）。要输出真 HTML 用 `v-html`（本项目不用，安全风险高）。

> 💡 后端同学先对个坐标：`{{ q.title }}` ≈ Thymeleaf 的 `[[${q.title}]]`。区别是 Thymeleaf 服务端渲染时替换好，Vue 是前端响应式——数据变了，插值自动重算。

### 6. 响应式数组：改了数组页面才会变

**是什么**：`ref([...])` 包的数组是响应式的。但后端同学最容易踩的坑是——直接用下标改数组元素，Vue 监听不到。

**为什么**：Vue 3 的响应式是靠"拦截对象属性访问"实现的。数组下标赋值 `arr[0] = x` 在现代 Vue 3 里其实是能触发更新的（Vue 3 用 Proxy 重写了），但有几个老习惯要纠正——别用 `arr.length = 0` 清空、别直接改嵌套对象属性忘了触发。最稳的做法：要么用数组原生方法（`push` / `splice` / `filter`），要么整体替换 `questions.value = [...]`。

```js
const questions = ref([
  { id: 1, title: '题一', options: ['A', 'B'], answer: 0 }
])

// ✅ 推荐：用数组方法，Vue 能监听到
function addQuestion(q) {
  questions.value.push(q)
}

// ✅ 也可以：整体替换引用，Vue 也能监听到
function resetQuestions(newList) {
  questions.value = newList
}
```

**常见误解**：
- 误解一：`questions.value[0].title = '新题'` 改了对象属性页面会变——Vue 3 里其实能变（Proxy 深层拦截），但本项目先养成好习惯：要改就整体替换或用方法。
- 误解二：数组.sort() 直接调用页面会更新——会，sort 是原地修改，Vue 3 能拦截。但稳妥起见，复杂操作先 `const next = [...arr].sort(...)` 再 `questions.value = next`。

> 💡 后端同学先对个坐标：响应式数组 ≈ 你在 Service 里维护的一个 `List<Question>`，但 Vue 这个 List 是"被监听的"——任何增删改，视图自动刷新。你自己在 Java 里改 List，前端不会知道，得重新发接口。

### 7. JS 数组常用方法速查

后端同学如果 Java 熟，这节就是把 Stream API 对照成 JS 原生方法。后面项目里高频用的就这几个：

```js
const arr = [1, 2, 3, 4, 5]

// push：末尾追加（≈ list.add）
arr.push(6)              // [1,2,3,4,5,6]

// filter：过滤，返回新数组（≈ stream().filter()）
arr.filter(x => x % 2 === 0)   // [2, 4]

// map：每个元素变换，返回新数组（≈ stream().map()）
arr.map(x => x * 10)      // [10, 20, 30, 40, 50]

// find：找第一个满足的元素（≈ stream().findFirst()）
arr.find(x => x > 3)       // 4

// includes：是否包含某值（≈ list.contains()）
arr.includes(3)            // true

// length：长度（≈ list.size()）
arr.length                 // 6

// reduce：累加（≈ stream().reduce()）
arr.reduce((sum, x) => sum + x, 0)   // 21
```

**箭头函数 `=>` 是什么**：后端同学写 Java 也用过 lambda `(x) -> x * 2`，JS 的箭头函数一模一样：

```js
// 普通函数写法
function double(x) { return x * 2 }

// 箭头函数简写（等价）
const double = (x) => x * 2
```

本项目后面会大量看到 `q.options.map(...)`、`answers.filter(...)`，看到 `=>` 就反应过来是 lambda。

> 💡 后端同学先对个坐标：JS 数组方法 ≈ Java Stream API。filter/map/reduce/find 一一对应，只是 JS 不需要你 `stream()` 开头，数组自己就有这些方法。

### 8. 完整试卷页代码串讲

把本单元所有点拼起来，一个能跑的 `ExamDetail.vue` 长这样，后端同学照着对坐标：

```vue
<script setup>
import { ref } from 'vue'

// 题目数据：内存里的"试卷表"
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
  },
  {
    id: 4,
    type: '判断',
    title: 'v-for 可以不加 :key。',
    options: ['正确', '错误'],
    answer: 1
  },
  {
    id: 5,
    type: '单选',
    title: 'npm run dev 启动的是什么？',
    options: ['生产服务器', '开发服务器', '数据库', '编译器'],
    answer: 1
  }
])

// 下标转字母：0→A, 1→B, 2→C...
function letter(i) {
  return String.fromCharCode(65 + i)
}
</script>

<template>
  <div class="paper">
    <h2>在线考试</h2>
    <p class="meta">共 {{ questions.length }} 题</p>

    <!-- 外层循环每道题 -->
    <div v-for="(q, index) in questions" :key="q.id" class="question">
      <h3 class="q-title">
        {{ index + 1 }}.
        <span class="type-tag">[{{ q.type }}]</span>
        {{ q.title }}
      </h3>

      <!-- 内层循环选项 -->
      <ul class="options">
        <li
          v-for="(opt, i) in q.options"
          :key="i"
          class="option"
        >
          {{ letter(i) }}. {{ opt }}
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.paper { padding: 24px; max-width: 720px; margin: 0 auto; }
.meta { color: #999; margin-bottom: 16px; }
.question { margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px dashed #eee; }
.q-title { font-size: 16px; margin-bottom: 12px; }
.type-tag {
  display: inline-block;
  font-size: 12px;
  padding: 1px 6px;
  border-radius: 4px;
  background: #eef2ff;
  color: #4f46e5;
  margin-right: 6px;
}
.options { list-style: none; padding: 0; }
.option {
  padding: 8px 12px;
  border: 1px solid #e2e2e2;
  border-radius: 6px;
  margin-bottom: 8px;
}
</style>
```

这段代码是后续单元的底子——下一单元会给 `.option` 加 `@click` 和选中高亮，再后面加提交判分。本单元先保证"题目能按数据渲染出来、题号字母自动出"。

> 💡 后端同学先对个坐标：这一整个文件 ≈ `ExamDetailController` + `examDetail.html`。`questions` 数组 ≈ controller 里 `model.addAttribute("questions", questionService.findAll())` 塞给视图的那个 List。

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
| --- | --- | --- |
| 坑 1 · v-for 忘写 `:key` 或用 index 当 key | 控制台黄色 warning；列表中间插一题，选中状态串到别的题上 | 业务数据都有唯一 id，直接用 `:key="q.id"` |
| 坑 2 · 直接 `answers[0] = x` 改数组不触发更新 | 点了选项，数据改了但页面高亮没动 | 用 `splice` 替换指定下标，或整体 `map` 替换 |
| 坑 3 · v-for 嵌套的 key 冲突 | 内外两层都用 `q.id`，控制台报 duplicate key warning | 内层用选项下标 `i` 当 key |
| 坑 4 · 数据缺字段导致渲染报错 | 某题忘写 `options`，控制台报 `Cannot read properties of undefined (reading 'length')` | 数据约定要严格；模板可加兜底 `q.options \|\| []` |
| 坑 5 · `index + 1` 编号与 id 混淆 | 用 `q.id` 当题号，id 不连续（如 1、3、5）编号就乱 | 题号永远用 `{{ index + 1 }}`，id 只做 key 用、不显示 |
| 坑 6 · 模板里写了多余的花括号 | 页面直接显示 `{{ index + 1 }}` 这串字符，没被解析 | `{{ }}` 只能写在 `<template>`；先看控制台编译报错与标签闭合 |
| 坑 7 · 函数 `letter(i)` 忘了在 script 里定义 | 模板里调 `{{ letter(i) }}` 报 `letter is not defined` | 在 `<script setup>` 里补全 `function letter(i) {...}` |
| 坑 8 · v-for 和 v-if 写在同一个标签上 | 控制台报 warning，行为也不对 | v-if 挪到外层包一层 `<template>`，或先用 computed 过滤列表 |
| 坑 9 · 模板里访问 questions 多写了 `.value` | 模板里写 `questions.value.length` 报错 undefined | 模板里 ref 自动解包，直接写 `questions.length` |
| 坑 10 · 改了 questions 数组但页面不更新 | `questions.value[0] = newQuestion`，页面没反应 | 整体替换 `questions.value = [...questions.value, newQuestion]`，或用 `splice` |

### 坑 1：v-for 忘写 :key 或用 index 当 key

- **现象**：控制台黄色 warning `Extraneous non-props attributes` 或 `Missing required key`；或者列表中间插一题，选中状态串到别的题上。
- **为什么**：Vue diff 算法靠 key 配对新旧 DOM。没 key 时默认用下标，中间插入会导致"原本第 2 题的 DOM 被复用到第 3 题位置"，如果那道题有选中状态/输入内容，就串了。
- **正确做法**：业务数据都有唯一 id，直接用 `:key="q.id"`。

```vue
<!-- ❌ -->
<div v-for="(q, i) in questions" :key="i">

<!-- ✅ -->
<div v-for="q in questions" :key="q.id">
```

### 坑 2：直接 `answers[0] = x` 改数组不触发更新

- **现象**：点了选项，数据改了但页面高亮没动。
- **为什么**：这是 Vue 2 时代的经典坑。Vue 3 用 Proxy 后下标赋值其实能触发，但写法不直观、容易和嵌套对象混淆。更稳的是用 `splice` 或整体替换。
- **正确做法**：

```js
// ✅ 用 splice 替换指定下标的元素
answers.value.splice(qIndex, 1, optIndex)

// ✅ 或者整体 map 替换
answers.value = answers.value.map((a, i) => i === qIndex ? optIndex : a)
```

### 坑 3：v-for 嵌套的 key 冲突

- **现象**：两层 v-for，外层 key 用 q.id，内层 key 也写了 q.id，控制台报 duplicate key warning。
- **为什么**：内层 li 是平级兄弟节点，它们的 key 必须在兄弟间唯一。内层用 q.id 会导致同一道题下 4 个 li 都拿同一个 id。
- **正确做法**：内层用选项下标 `i` 当 key（选项列表一般不增删，下标稳定）。

```vue
<!-- ✅ 外层 q.id 唯一，内层 i 在本题选项里唯一 -->
<div v-for="q in questions" :key="q.id">
  <li v-for="(opt, i) in q.options" :key="i">...</li>
</div>
```

### 坑 4：数据缺字段导致渲染报错

- **现象**：某道题忘了写 `options`，页面崩了，控制台报 `Cannot read properties of undefined (reading 'length')`。
- **为什么**：`v-for="opt in q.options"`，如果某道题 `options` 是 undefined，Vue 遍历时直接抛错。
- **正确做法**：数据约定要严格，每道题都得有 options；写模板时也可以加兜底 `q.options || []`。本项目数据自己写，先保证字段齐全。

```vue
<!-- 兜底写法（可选链）：options 缺了就当空数组 -->
<li v-for="(opt, i) in (q.options || [])" :key="i">...</li>
```

### 坑 5：index + 1 编号与 id 混淆

- **现象**：想显示"这是第 3 题"，结果显示了 `id: 3`——但如果 id 不是连续的（比如删过题 id 变成 1、3、5），编号就乱了。
- **为什么**：`id` 是数据库主键，可能不连续；`index + 1` 是当前渲染顺序，永远从 1 开始连续。题号要用 index+1，不要用 id。
- **正确做法**：题号永远用 `{{ index + 1 }}`，id 只做 key 用，不显示。

```vue
<!-- ✅ 题号用 index+1 -->
<h3>{{ index + 1 }}. {{ q.title }}</h3>

<!-- ❌ 不要用 q.id 当题号（id 可能不连续） -->
<h3>{{ q.id }}. {{ q.title }}</h3>
```

### 坑 6：模板里写了多余的花括号

- **现象**：页面上直接显示 `{{ index + 1 }}` 这串字符，没被解析。
- **为什么**：你把这段写到了 `<script>` 里，或者 `<template>` 里有语法错误（比如少闭合一个标签），Vue 编译失败就把原文输出了。
- **正确做法**：`{{ }}` 只能写在 `<template>` 里；先看控制台有没有编译报错；检查标签是否闭合。

### 坑 7：函数 letter(i) 忘了在 script 里定义

- **现象**：模板里调 `{{ letter(i) }}`，控制台报 `letter is not defined`。
- **为什么**：模板里能用的函数必须在 `<script setup>` 里定义过。忘了写 `function letter(i) {...}` 这一段。
- **正确做法**：在 `<script setup>` 里补全函数定义。

```js
function letter(i) {
  return String.fromCharCode(65 + i)
}
```

### 坑 8：v-for 和 v-if 写在同一个标签上

- **现象**：写了 `<div v-for="q in questions" v-if="q.show">`，控制台报 warning，行为也不对。
- **为什么**：Vue 官方不推荐 v-for 和 v-if 同元素使用——两者优先级在 Vue 3 里 v-if 更高，导致 v-if 里访问不到 v-for 的 item（作用域问题）。
- **正确做法**：把 v-if 挪到外层包一层 `<template>`，或者先用 computed 过滤列表（computed 后续单元讲，本单元先知道别这么写）。

```vue
<!-- ❌ 别这么写 -->
<div v-for="q in questions" v-if="q.show">{{ q.title }}</div>

<!-- ✅ 用 template 包一层（本单元先看懂即可） -->
<template v-for="q in questions" :key="q.id">
  <div v-if="q.show">{{ q.title }}</div>
</template>
```

### 坑 9：模板里访问 questions 时多写了 .value

- **现象**：模板里写 `questions.value.length`，报错 undefined。
- **为什么**：模板里 ref 自动解包，直接写 `questions.length`。
- **正确做法**：

```vue
<!-- ❌ -->
<p>共 {{ questions.value.length }} 题</p>

<!-- ✅ -->
<p>共 {{ questions.length }} 题</p>
```

### 坑 10：改了 questions 数组但页面不更新

- **现象**：在 script 里 `questions.value[0] = newQuestion`，页面没反应。
- **为什么**：Vue 3 用 Proxy 其实能拦截下标赋值，但最稳妥的写法是整体替换或用 splice。
- **正确做法**：

```js
// ✅ 整体替换
questions.value = [...questions.value, newQuestion]

// ✅ 或 splice
questions.value.splice(0, 1, newQuestion)
```

## 随堂练习

### 基础练习

1. 往 `questions` 里再加两道自己的题（一道单选、一道判断），刷新页面看是否自动渲染、自动编号。
2. 故意把题目那行的 `:key="q.id"` 删掉或改成 `:key="index"`，观察控制台警告，体会为什么要用唯一 id。
3. 把 `letter` 函数改成下标对应中文数字（1→"一"、2→"二"），看页面选项字母变化。
4. 故意把某道题的 `options` 字段删掉，看页面报什么错，体会数据约定的重要性，然后加回来。

### 进阶练习

5. 给每道题的 `[{{ q.type }}]` 标签加个 class，判断题和单选题显示不同颜色（用 `:class` 根据 q.type 判断——回顾上一单元的动态 class）。
6. 在题目顶部加一行"共 {{ questions.length }} 题"，数据驱动：加一题它自动变。
7. 写一个 `letterToIndex(letter)` 反函数：输入 'C' 返回 2（提示：`charCodeAt(0) - 65`）。先不用在模板里用，写在 script 里备着。
8. 把判断题的选项字母 A/B 隐藏，直接显示"正确 / 错误"两个选项文字（用 v-if 判断 q.type === '判断'）。

## 挑战题

### 挑战 1：自动编号 + 判断题型只渲染两项

**题干**：题目自动编号已用 `index + 1` 实现；进阶一步：判断题（type 为 '判断'）不显示 A/B 字母前缀，直接显示"正确 / 错误"两个选项文字；单选题照常显示 A/B/C/D。

**提示**：在选项 `<li>` 里用 `v-if="q.type === '判断'"` 和 `v-else` 分两种渲染——判断题直接 `{{ opt }}`，单选题 `{{ letter(i) }}. {{ opt }}`。

**参考思路**：
- 内层 li 内部分两支：
  - 判断题：`<span>{{ opt }}</span>`（不要字母）。
  - 单选题：`<span>{{ letter(i) }}. {{ opt }}</span>`。
- 用 `q.type === '判断'` 做判断条件。
- 注意：还是要在外层 li 上保留 v-for 和 :key，只是 li 内部内容分两支。

### 挑战 2：按题型分组渲染

**题干**：把所有单选题归到"一、单选题"大标题下，判断题归到"二、判断题"大标题下，两组之间空一行。

**提示**：可以先在 script 里手动分两个数组 `singles` 和 `judges`（用 `questions.value.filter(q => q.type === '单选')`），然后模板里渲染两次 v-for。

**参考思路**：
- 不必现在学 computed，本单元直接在 script 里写两个常量：
  - `const singles = questions.value.filter(q => q.type === '单选')`
  - `const judges = questions.value.filter(q => q.type === '判断')`
- 模板里两个区块，分别 v-for 这两个数组。
- 题号要连续吗？先想想——如果分组后题号从 1 重新数，用户会看着奇怪。可以先按组内编号，后续再优化。

### 挑战 3：选项字母溢出处理

**题干**：如果某道题有 5 个或 6 个选项，字母要能自动出 E、F。现在的 `letter(i)` 用 `String.fromCharCode(65 + i)` 已经天然支持，验证一下。

**提示**：给某道题加 5 个选项，看是不是自动显示 A/B/C/D/E。

**参考思路**：
- 不用改 letter 函数，它本来就支持。
- 重点是体会"派生值不用存"——只要 options 数组长度变了，字母自动跟着出。

### 挑战 4：空试卷兜底

**题干**：把 questions 数组清空成 `[]`，页面现在啥也不显示，用户懵。加一个"暂无试卷"提示。

**提示**：用 v-if 判断 `questions.length === 0`，显示提示；否则渲染题目列表。

**参考思路**：
- 外层包：`<div v-if="questions.length === 0">暂无试卷</div>` + `<div v-else>...题目列表...</div>`。
- 注意 questions 是 ref，模板里直接写 `questions.length` 即可（模板自动解包 .value）。

## 验收点

- [ ] 试卷页能按 `questions` 数据逐题渲染，有几道题就显示几道。
- [ ] 每题标题前有自动题号（1、2、3…）。
- [ ] 每个选项前有 A / B / C / D 字母。
- [ ] 所有 `v-for` 都带了正确的 `:key`（题目用 `q.id`）。
- [ ] 改数据里任意一道题的文字，页面不用动模板就能跟着变（数据驱动）。
- [ ] 嵌套 v-for：题目外层循环、选项内层循环，两层 key 不冲突。
- [ ] `letter(i)` 函数定义正确，下标 0/1/2/3 对应 A/B/C/D。
- [ ] 顶部显示"共 N 题"，改数据 N 自动变。
- [ ] 控制台无 warning（特别是 :key 警告）。
- [ ] 所有题目字段（id/type/title/options/answer）齐全，无 undefined 报错。

## 本日指令速查

| 写法 | 作用 |
| --- | --- |
| `ref([...])` | 声明响应式数组数据 |
| `v-for="(item, i) in arr"` | 循环渲染列表 |
| `v-for="item in arr"` | 只要 item 不要 index |
| `:key="item.id"` | 列表项唯一标识（更新性能与正确性的关键） |
| `{{ 表达式 }}` | 插值，把数据显示到页面上 |
| `{{ index + 1 }}` | 下标从 0 开始，+1 变成 1、2、3… |
| `String.fromCharCode(65 + i)` | 下标转 A / B / C / D 字母 |
| `arr.push(x)` | 响应式数组追加元素 |
| `arr.splice(idx, 1, x)` | 响应式数组替换指定位置 |
| `arr.filter(x => ...)` | 过滤数组（返回新数组） |
| `arr.length` | 数组长度 |
| `q.options || []` | 可选兜底：options 缺了当空数组 |
| `q.type === '判断'` | 模板里做题型判断 |

## 今日配套检查点工程

- 代码目录：`day3/代码/`
- 启动方式：

```bash
cd day3/代码
npm install
npm run dev
```

- 该工程已实现本日全部教学点：题目数据结构 + `v-for` 渲染题目与选项 + 自动题号和字母。

> 本单元小结：本单元做的事，相当于把 JSP 里写死的 5 道题改成从 `questionService.list()` 查出来再 `<c:forEach>` 渲染。数据和模板分离之后，后面接真实后端接口只要换数据来源，模板一行不用动。
