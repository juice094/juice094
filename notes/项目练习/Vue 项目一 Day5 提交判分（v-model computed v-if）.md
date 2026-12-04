---
title: "Vue 项目一 Day5 提交判分（v-model / computed / v-if / v-else）"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 5 · 提交判分（v-model / computed / v-if / v-else）

> 项目一《在线考试系统》第 5 个教学单元，项目一收官：交卷、自动判分、出成绩。
> 配套工程：`day5/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day5/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元是项目一的收官一步——交卷、自动判分、出成绩；后端同学对"提交前校验、提交后算分"这套流程不会陌生，下表把 Vue 的几个概念对回后端。

| 前端 | 后端类比 |
|---|---|
| `v-model="name"` 双向绑定 | Spring MVC 里 `@ModelAttribute` 把表单字段绑到对象属性（区别：Vue 边打边绑，Spring 提交时一次性绑） |
| `computed` 派生得分 / 正确率 | Service 里 `getScore()` 这种实时算出来的派生字段，不是存储字段 |
| `computed` 的缓存 | Java 里 `@Lazy` 缓存的 getter——第一次算好存着，依赖变了才重算 |
| `submitted` 布尔 + `v-if / v-else` 切视图 | 后端存的"考试状态"字段，按 status 返回不同页面模板（前端不刷新页面） |
| 提交前的未答检查 | 接口里的 `@Valid` 校验——提交前先跑一遍规则，不通过就返回错误 |
| 一个 `.vue` 文件（script / template / style） | `ExamController` + `ExamService` + `exam.html` + `result.html` 全在一处，分工依然清晰 |
| 普通方法 `function fn() { ... }` | 普通 getter，每次调用都算一遍 |
| 项目一《在线考试系统》 | 学 Spring 时做的"用户管理 CRUD" demo——建表 / Controller / Service / 页面模板全走了一遍 |

---

## 今日目标

1. 用 `computed` 自动算得分和正确率。
2. 用 `v-model` 做考生姓名输入，用 `v-if / v-else` 在答题页和结果页之间切换。
3. 完成提交判分流程，逐题展示对错。
4. 提交前检查未答题，挡住提交并提示。
5. 理解 computed 的缓存机制和"模板里裸奔、脚本里 .value"这个口诀。

## 核心知识点

### 1. v-model：表单双向绑定

**是什么**：`v-model` 让"界面输入"和"数据"实时同步：用户打字 → 数据变；改数据 → 界面也变。本单元用它做一个考生姓名输入框。

**为什么**：后端同学写传统表单，要写 `<input id="name">` 再写 `document.getElementById('name').value` 读值。Vue 的 v-model 把这步省了——输入框背后直接绑一个 ref，用户打了什么 ref 就是什么。

**什么时候用**：input、textarea、select、checkbox 这类表单控件。本项目只在"考生姓名"这一个 input 上用。

```vue
<script setup>
import { ref } from 'vue'
const name = ref('')   // 初始空字符串
</script>

<template>
  <!-- 输入框内容和 name 自动双向同步 -->
  <input v-model="name" placeholder="输入你的名字" />
  <p>你好，{{ name }}</p>
</template>
```

**v-model 拆开看是什么**：v-model 是语法糖，本质 = `:value="name"` + `@input="name = $event.target.value"`。理解这层，就知道它没什么魔法：

```vue
<!-- 这两种写法完全等价 -->
<input v-model="name" />

<input :value="name" @input="name = $event.target.value" />
```

**常见误解**：
- 误解一：v-model 用在 ref 上还要写 `.value`——不要。模板里 v-model 直接写变量名，Vue 自动处理。
- 误解二：选项点选也该用 v-model——选项点选用 `@click` + answers 数组（上一单元做法）；v-model 是给 input/select 这类原生表单控件用的。
- 误解三：v-model 只能绑字符串——checkbox 绑布尔，select 绑字符串/数字，都可以。

**v-model 修饰符对照表**（本项目用不到，但要认识）：

| 修饰符 | 作用 |
| --- | --- |
| `v-model.trim` | 自动去掉首尾空格 |
| `v-model.number` | 自动转数字（不然 input 拿到的是字符串） |
| `v-model.lazy` | 等 input 失焦才同步（默认是边打边同步） |

```vue
<!-- 实战片段：姓名自动去空格 -->
<input v-model.trim="name" placeholder="输入你的名字" />
```

> 💡 后端同学先对个坐标：`v-model="name"` ≈ 你在 Spring MVC 里 `@ModelAttribute` 自动把表单字段绑定到对象属性。区别是 Spring 是提交时一次性绑，Vue 是边打边绑，实时同步。

### 2. computed：依赖一变，自动重算

**是什么**：`computed` 是一个"派生值"——它依赖的响应式数据一变，它自动重新计算，不用手动调用。得分、正确率都该用它。

**为什么**：上一单元我们写了 `answeredCount()` 函数，模板里 `{{ answeredCount() }}`。其实 computed 和函数效果差不多，但 computed 有缓存——依赖没变时，多次访问不会重复计算；函数每次渲染都跑一遍。更重要的是，computed 更像"属性"而不是"方法"，模板里写 `{{ score }}` 而不是 `{{ score() }}`，读起来更顺。

**什么时候用**：任何"从已有数据算出来的值"——总分、正确率、过滤后的列表、格式化后的日期。不要手动维护一个 `score` 变量在 selectAnswer 里 +1，那是反模式。

```vue
<script setup>
import { ref, computed } from 'vue'

const questions = ref([
  { id: 1, title: '下列哪个是 JS 关键字？', options: ['var', 'function', 'include', 'class'], answer: 0 },
  { id: 2, title: 'Vue 是前端框架吗？', options: ['正确', '错误'], answer: 0 }
])
const answers = ref(questions.value.map(() => -1))

// 得分：遍历题目，每题所选 == 正确答案就 +1
// 注意：computed 里读 ref 必须加 .value！
const score = computed(() =>
  questions.value.reduce((sum, q, i) =>
    answers.value[i] === q.answer ? sum + 1 : sum, 0)
)

// 正确率：得分 / 总题数，四舍五入成整数百分比
const accuracy = computed(() => {
  // 边界：题目数为 0 时别除零
  if (questions.value.length === 0) return 0
  return Math.round((score.value / questions.value.length) * 100)
})
</script>
```

**computed vs 方法 对照表**：

| 维度 | `computed(() => ...)` | `function fn() { ... }` |
| --- | --- | --- |
| 模板里怎么写 | `{{ score }}`（像属性） | `{{ score() }}`（像方法） |
| 缓存 | 依赖不变不重算 | 每次渲染都重跑 |
| 适用 | 派生值（得分、过滤列表） | 有副作用、或每次都要算的动作 |
| 依赖追踪 | 自动追踪用到的 ref | 自动追踪 |

**本项目修过的坑（强调）**：computed 的回调里读 ref **必须加 `.value`**。这是后端同学最容易写错的地方——模板里不用 `.value`，就以为 script 里也不用。错了：

```js
// ❌ 错：computed 里没加 .value，questions 是个 ref 对象不是数组，reduce 会报错
const score = computed(() =>
  questions.reduce((sum, q, i) => ...)   // questions 是 ref，不是数组！
)

// ✅ 对：computed 回调里读 ref 要 .value
const score = computed(() =>
  questions.value.reduce((sum, q, i) => ...)
)
```

记住这个口诀：**模板里裸奔（不加 .value），脚本里加 .value**。computed 回调是在 script 环境执行的，必须加 .value。

**常见误解**：
- 误解一：computed 里能改数据——不要。computed 应该是纯计算，不要在里面改 answers 或 questions，会导致循环更新。
- 误解二：computed 要手动调一次才会算——不用。首次渲染自动算，之后依赖变了自动重算。

> 💡 后端同学先对个坐标：`score` computed ≈ 你在 Service 里写的 `public int getScore() { return answers.stream().mapToInt(...).sum(); }`——它不是一个存储字段，而是每次调都算出来的派生值。Vue 的 computed 比 Java getter 多一步缓存，依赖没变就不算。

### 3. 提交判分流程 + v-if / v-else

**是什么**：用一个 `submitted` 标记：`false` 显示答题页，`true` 显示结果页。点"提交试卷"按钮 → submitted 变 true → v-else 区块显示。

**为什么**：答题页和结果页是两个完全不同的视图。后端同学做过"提交前表单 / 提交后结果"两个页面，这里用 v-if/v-else 在同一个组件里切换，不用跳路由。

```vue
<script setup>
import { ref } from 'vue'
const submitted = ref(false)

function submit() {
  // 本单元挑战题里会在这里加"未答题检查"
  submitted.value = true
}
</script>

<template>
  <!-- 未提交：答题界面（题目列表 + 选项） -->
  <div v-if="!submitted">
    <!-- ...题目列表与选项（沿用 Day3 / Day4）... -->
    <button @click="submit">提交试卷</button>
  </div>

  <!-- 已提交：结果页 -->
  <div v-else class="result">
    <h2>{{ name }}，你的成绩是 {{ score }} / {{ questions.length }}</h2>
    <p>正确率 {{ accuracy }}%</p>
    <p v-if="accuracy >= 60">及格了！</p>
    <p v-else>继续加油，下次及格～</p>
  </div>
</template>
```

**v-if/v-else 切换时的状态残留问题**：从结果页"返回再考一次"切回答题页时，如果你只是把 submitted 设回 false，answers 数组还保留着上次的选择——这是对的（用户回看修改）。但如果你想让答题页完全重置，就要清空 answers。本项目先不做返回，知道这个现象即可。

结果页里再逐题列一遍对错：

```vue
<template>
  <div v-for="(q, i) in questions" :key="q.id" class="review">
    <p>
      {{ i + 1 }}. {{ q.title }}
      <span :class="answers[i] === q.answer ? 'right' : 'wrong'">
        {{ answers[i] === q.answer ? '✓' : '✗' }}
      </span>
    </p>
    <p>你的答案：{{ answers[i] === -1 ? '未答' : letter(answers[i]) }}</p>
    <p>正确答案：{{ letter(q.answer) }}</p>
  </div>
</template>

<style scoped>
.right { color: #16a34a; }
.wrong { color: #dc2626; }
.review { margin-bottom: 16px; }
</style>
```

**常见误解**：
- 误解一：v-if/v-else 切换时组件状态会保留——v-if 为假时组件被销毁，切回来是全新组件。如果想保留状态，用 v-show。本项目答题/结果切换用 v-if 是对的。
- 误解二：submitted 要写成对象——不用，一个布尔 ref 就够了。

> 💡 后端同学先对个坐标：`submitted` 这个布尔 ≈ 你在后端存的"考试状态"字段（未交/已交）。v-if/v-else 根据这个字段渲染不同视图，和后端根据 status 字段返回不同 jsp 是一个思路，只是前端不刷新页面。

### 4. 未答检查

**是什么**：点提交时，先看 answers 里还有没有 -1。如果有，弹窗提示"还有题没答"，挡住提交。

**为什么**：用户可能漏答。直接提交判分，未答算错，体验差。提交前挡一下、告诉用户哪题没答，是基本产品素养。

```vue
<script setup>
function submit() {
  // 检查：answers 里还有没有 -1
  if (answers.value.includes(-1)) {
    alert('还有题没答完，检查一下再交～')
    return   // 挡住，不继续提交
  }
  submitted.value = true
}
</script>
```

**进阶写法**：不仅知道"有没有未答"，还要告诉用户"第几题没答"：

```js
function submit() {
  // 找出所有未答题的下标（+1 转成题号）
  const unanswered = answers.value
    .map((a, i) => a === -1 ? i + 1 : -1)
    .filter(n => n !== -1)

  if (unanswered.length > 0) {
    alert('还有这些题没答：第 ' + unanswered.join('、') + ' 题')
    return
  }
  submitted.value = true
}
```

**边界：正确率分母为 0**：

```js
// 如果没有题，别除零
const accuracy = computed(() => {
  if (questions.value.length === 0) return 0
  return Math.round((score.value / questions.value.length) * 100)
})
```

> 💡 后端同学先对个坐标：未答检查 ≈ 后端接口里的 `@Valid` 校验——提交前先跑一遍规则，不通过就返回错误。前端在 submit 函数里先做这个校验，等价。

### 5. 完整考试页串讲

把项目一最后一块拼起来，`ExamDetail.vue` 完整版：

```vue
<script setup>
import { ref, computed } from 'vue'

const questions = ref([
  { id: 1, title: '下列哪个是 JS 关键字？', options: ['var', 'function', 'include', 'class'], answer: 0 },
  { id: 2, title: 'Vue 组件中模板写在哪个标签里？', options: ['<script>', '<template>', '<style>', '<body>'], answer: 1 },
  { id: 3, title: 'Vue 是一个前端框架。', options: ['正确', '错误'], answer: 0 },
  { id: 4, title: 'v-for 必须加 :key 吗？', options: ['必须', '随便'], answer: 0 },
  { id: 5, title: 'npm run dev 起的是？', options: ['生产服务器', '开发服务器', '数据库'], answer: 1 }
])

const answers = ref(questions.value.map(() => -1))
const name = ref('')
const submitted = ref(false)

function selectAnswer(qIndex, optIndex) {
  answers.value.splice(qIndex, 1, optIndex)
}

// 得分：注意 computed 里读 ref 要 .value
const score = computed(() =>
  questions.value.reduce((sum, q, i) =>
    answers.value[i] === q.answer ? sum + 1 : sum, 0)
)

// 正确率
const accuracy = computed(() => {
  if (questions.value.length === 0) return 0
  return Math.round((score.value / questions.value.length) * 100)
})

function letter(i) {
  return String.fromCharCode(65 + i)
}

function submit() {
  if (answers.value.includes(-1)) {
    alert('还有题没答完，检查一下再交～')
    return
  }
  submitted.value = true
}
</script>

<template>
  <!-- 答题页 -->
  <div v-if="!submitted" class="paper">
    <h2>在线考试</h2>

    <!-- 考生姓名输入 -->
    <div class="name-input">
      <label>姓名：</label>
      <input v-model.trim="name" placeholder="输入你的名字" />
    </div>

    <!-- 题目列表 -->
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
          {{ letter(i) }}. {{ opt }}
        </li>
      </ul>
    </div>

    <button class="submit-btn" @click="submit">提交试卷</button>
  </div>

  <!-- 结果页 -->
  <div v-else class="result">
    <h2>{{ name || '同学' }}，你的成绩</h2>
    <p class="score">{{ score }} / {{ questions.length }}</p>
    <p>正确率 {{ accuracy }}%</p>
    <p v-if="accuracy >= 60">🎉 及格了！</p>
    <p v-else>继续加油，下次及格～</p>

    <div class="review-list">
      <div v-for="(q, i) in questions" :key="q.id" class="review">
        <p>
          {{ i + 1 }}. {{ q.title }}
          <span :class="answers[i] === q.answer ? 'right' : 'wrong'">
            {{ answers[i] === q.answer ? '✓' : '✗' }}
          </span>
        </p>
        <p>你的答案：{{ answers[i] === -1 ? '未答' : letter(answers[i]) }}</p>
        <p>正确答案：{{ letter(q.answer) }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.paper { padding: 24px; max-width: 720px; margin: 0 auto; }
.name-input { margin-bottom: 20px; }
.name-input input { padding: 6px 10px; border: 1px solid #ddd; border-radius: 4px; }
.question { margin-bottom: 20px; }
.options { list-style: none; padding: 0; }
.option { padding: 10px 14px; border: 1px solid #ddd; border-radius: 6px; margin-bottom: 8px; cursor: pointer; }
.option.selected { background: #eef2ff; border-color: #4f46e5; color: #4f46e5; }
.submit-btn { padding: 10px 24px; background: #4f46e5; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
.result { padding: 24px; max-width: 720px; margin: 0 auto; text-align: center; }
.score { font-size: 32px; color: #4f46e5; font-weight: bold; }
.right { color: #16a34a; margin-left: 8px; }
.wrong { color: #dc2626; margin-left: 8px; }
.review { text-align: left; margin-bottom: 12px; padding: 8px; border-bottom: 1px dashed #eee; }
</style>
```

这就是项目一《在线考试系统》的完整形态：输入姓名 → 答题 → 提交判分 → 出成绩 + 逐题对错。后续项目二会把这些基础能力用到更复杂的后台场景。

> 💡 后端同学先对个坐标：这个 `.vue` 一文件 ≈ `ExamController`（提交接口）+ `ExamService`（判分逻辑）+ `exam.html`（答题）+ `result.html`（成绩）。所有层都在一个文件里，但分工依然清晰——数据在 script，结构在 template，样式在 style。

### 6. v-model 与 v-bind/v-on 的关系

**是什么**：再强调一次——v-model 不是黑魔法，它就是 `:value` + `@input` 的语法糖。理解这层，以后遇到自定义组件要"双向绑定"时不会懵。

**拆开看**：

```vue
<!-- 表面写法 -->
<input v-model="name" />

<!-- 等价于 -->
<input :value="name" @input="name = $event.target.value" />
```

**为什么要拆**：以后你用 UI 组件库（比如 Element Plus 的 `el-input`），它内部也是用 v-model 协议——组件上写 `v-model="xxx"`，组件内部相当于 `:modelValue` + `@update:modelValue`。现在先建立"v-model = 绑值 + 监听输入"的直觉。

**input 事件到底是什么**：用户每敲一个键，input 元素就触发一次 `input` 事件。Vue 在这个事件回调里把新值写回 name ref，于是界面和数据实时同步。

> 💡 后端同学先对个坐标：v-model ≈ 你在 Spring MVC 里 `@ModelAttribute` 绑定表单，但 Spring 是提交时一次性绑，Vue 是每次敲键都绑。

### 7. computed 与方法的本质区别

**是什么**：再补一刀——computed 有缓存，方法没有。这个差别在"列表很长、派生计算很重"时才明显。

**对照表**：

| 场景 | 用 computed | 用方法 |
| --- | --- | --- |
| 模板里多次用到同一个派生值 | ✅ 只算一次，后续读缓存 | 每次渲染都重算 |
| 依赖没变 | ✅ 不重算 | 仍重算 |
| 需要传参数 | ❌ computed 不能传参 | ✅ 方法能传参 |
| 需要执行副作用（发请求、打 log） | ❌ 不该 | ✅ |

本项目 score/accuracy 都是无参派生值，用 computed 正合适。

**常见误解**：
- 误解一：computed 一定比方法快——小数据量下肉眼无差别，别过早优化。用哪个看语义：派生值用 computed，动作/有参函数用方法。
- 误解二：computed 能传参——不能。要传参就写成方法，或者返回一个函数。

> 💡 后端同学先对个坐标：computed ≈ Java 里 `@Lazy` 缓存的 getter，第一次访问算好存着，依赖变了才重算。方法 ≈ 普通 getter，每次都算。

### 8. 项目一回顾：五个单元串起来

**是什么**：项目一到这里完整跑通了。回头看五个单元各干了什么，帮你建立全局图：

| 单元 | 干了什么 | 核心知识点 |
| --- | --- | --- |
| D1 | 工程骨架 + 列表 | Vite、路由、router-link/router-view、挂载点 |
| D2 | 列表美化 | CSS、flex、scoped、:class、v-if/v-show、ref |
| D3 | 题目渲染 | JS 数组/对象、v-for、:key、字母编号 |
| D4 | 答题交互 | @click、answers 数据驱动、选中高亮 |
| D5 | 提交判分 | v-model、computed、v-if/v-else、未答检查 |

**技术主线回顾**：从"写死 HTML"（D1）→"用 CSS 美化"（D2）→"用 v-for 把写死的列表变成数据驱动"（D3）→"用 @click 让数据可交互"（D4）→"用 computed 从数据派生成绩"（D5）。整条线就是 Vue 响应式的核心：**数据是真相源，UI 是数据的映射**。

**接下来项目二会用这些基础能力做什么**：做一个 AI 模型实验管理后台，要新建模型表单（v-model 深入）、拆组件（props/emit）、接后端接口（异步请求）。基础能力都在项目一练熟了，项目二就是换个业务场景重复用。

> 💡 后端同学先对个坐标：项目一 ≈ 你学 Spring 时做的那个"用户管理 CRUD"demo——它本身不是最终产品，但把建表、Controller、Service、页面模板全走了一遍。项目二就是拿这套本事去做更复杂的业务。

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| 坑 1 · v-model 用在 ref 上又写 `.value` | 模板里写 `<input v-model="name.value">`，直接报错 | 模板里 ref 自动解包，写 `<input v-model="name" />` |
| 坑 2 · computed 里没给 ref 加 `.value` | 控制台报 `questions.reduce is not a function` | computed 回调（script 环境）里读 ref 一律加 `.value` |
| 坑 3 · 未答检查的 -1 判定写错 | 都答完了点提交仍提示"有未答题" | 未答哨兵统一用 `-1`，判定用 `answers.value.includes(-1)` |
| 坑 4 · v-if/v-else 切换时表单残留 | 切回答题页后输入框空、选中状态也丢了 | 把 answers/name 放组件顶层 ref；必要时给区块加 `key` 或改用 `v-show` |
| 坑 5 · 正确率分母为 0 | 空题目数时页面显示"正确率 NaN%" | computed 里先判 `questions.value.length === 0`，直接 return 0 |
| 坑 6 · alert 太丑但能用 | 浏览器原生弹窗不好看 | 本阶段先保留 alert，接 UI 组件库后换 toast |
| 坑 7 · computed 里改了别的 ref | 页面死循环更新，控制台报"Maximum recursive updates exceeded" | computed 保持纯计算，只读不写 |
| 坑 8 · v-model 绑的是普通变量 | 输入框打了字，下面 `{{ name }}` 不变 | 用 `const name = ref('')`，不要 `let name = ''` |
| 坑 9 · 结果页 `questions.length` 读错 | 结果页显示"undefined / undefined" | 模板里 ref 自动解包，写 `{{ questions.length }}` 而非 `.value` |
| 坑 10 · 提交按钮重复点击 | 手快连点两次，submit 函数跑了两遍 | 本阶段同步切换问题不大；需要时用 `@click.once` |

### 坑 1：v-model 用在 ref 上又写了 .value

- **现象**：模板里写 `<input v-model="name.value">`，报错。
- **为什么**：模板里 ref 自动解包，v-model 直接绑变量名。你加了 .value，Vue 把它当成字符串 `name.value` 处理了。
- **正确做法**：

```vue
<!-- ❌ -->
<input v-model="name.value" />

<!-- ✅ -->
<input v-model="name" />
```

### 坑 2：computed 里把普通数组写成 questions.value（本项目修过的坑）

- **现象**：computed 里写 `questions.reduce(...)`，控制台报 `questions.reduce is not a function`。
- **为什么**：questions 是 ref，不是数组。在 script 环境（computed 回调里）必须 `.value` 才能拿到真正的数组。
- **正确做法**：

```js
// ❌
const score = computed(() => questions.reduce(...))

// ✅
const score = computed(() => questions.value.reduce(...))
```

记住口诀：**模板里裸奔，脚本里 .value**。

### 坑 3：未答检查的 -1 判定写错

- **现象**：用户都答完了，点提交还是提示"有未答题"。
- **为什么**：你的判定条件写错了。比如写了 `answers.value.includes(0)`（把"选了 A"误判成"未答"），或者判等用了 `==` 而 answers 里是数字。
- **正确做法**：未答哨兵统一用 `-1`，判定就用 `includes(-1)` 或 `filter(a => a === -1).length > 0`。

```js
// ✅ 标准写法
if (answers.value.includes(-1)) {
  alert('还有题没答')
  return
}
```

### 坑 4：v-if/v-else 双区块切换时表单残留

- **现象**：提交后切到结果页，再想"返回修改"切回答题页，姓名输入框是空的、选项选中状态也没了。
- **为什么**：v-if 为假时整个答题组件被销毁，ref 数据虽然还在（在 script 里），但如果你的表单是绑在 v-if 内部的，销毁重建后可能状态重置。
- **正确做法**：本项目 answers 和 name 都是组件顶层 ref，不会丢。真遇到残留问题，可以给 v-if 区块加 `key` 强制重建，或者改用 v-show。本项目先知道原因。

### 坑 5：正确率分母为 0

- **现象**：questions 空数组时，`score / 0` 出 Infinity 或 NaN，页面显示"正确率 NaN%"。
- **为什么**：除零错误。
- **正确做法**：computed 里先判长度：

```js
const accuracy = computed(() => {
  if (questions.value.length === 0) return 0
  return Math.round((score.value / questions.value.length) * 100)
})
```

### 坑 6：alert 太丑但能用就行

- **现象**：用了 `alert('还有题没答')`，浏览器原生弹窗很丑。
- **为什么**：alert 是浏览器 API，不是 Vue 的。本项目先用它验证逻辑，后面接 UI 组件库会换成 toast。
- **正确做法**：本阶段保留 alert，知道这是临时方案即可。

### 坑 7：computed 里改了别的 ref

- **现象**：页面死循环更新，控制台报警告"Maximum recursive updates exceeded"。
- **为什么**：computed 回调里你改了它依赖的那个 ref，导致依赖变 → computed 重算 → 又改依赖 → 又重算……死循环。
- **正确做法**：computed 必须是纯计算，只读不写。要写数据用普通函数 + @click 触发。

### 坑 8：v-model 绑的不是 ref 而是普通变量

- **现象**：`<input v-model="name">`，但 name 是 `let name = ''` 而不是 `ref('')`，输入框打了字但下面 `{{ name }}` 不变。
- **为什么**：普通变量不是响应式，Vue 监听不到。
- **正确做法**：

```js
// ❌
let name = ''

// ✅
const name = ref('')
```

### 坑 9：result 页里 questions.length 读错

- **现象**：结果页显示"undefined / undefined"。
- **为什么**：模板里写了 `questions.value.length`——模板里 ref 自动解包，不用 .value。
- **正确做法**：

```vue
<!-- ❌ -->
<p>{{ score }} / {{ questions.value.length }}</p>

<!-- ✅ -->
<p>{{ score }} / {{ questions.length }}</p>
```

口诀再背一遍：**模板里裸奔，脚本里 .value**。

### 坑 10：提交按钮重复点击

- **现象**：用户手快连点两次提交，submit 函数跑了两遍。
- **为什么**：第一次 submitted=true 后页面切走了，按钮其实已经消失；但如果是慢网络/异步场景，重复点击会重复提交。
- **正确做法**：本项目同步切换，问题不大。学过事件修饰符后，可以给按钮加 `.once`：

```vue
<button @click.once="submit">提交试卷</button>
```

## 随堂练习

### 基础练习

1. 做完所有题点提交，核对 `score` 和 `accuracy` 是否正确。
2. 故意留一题不答再提交，看未答检查是否挡住。
3. 用 `v-if / v-else` 显示"及格（≥60%）/ 未及格"。
4. 在结果页把"你的答案"那一行补全——未答时显示"未答"，已答时显示字母。

### 进阶练习

5. 加一个"再考一次"按钮：点了之后 `submitted = false` 且 `answers` 全部重置为 -1，姓名保留。
6. 用 `v-model.trim` 给姓名去首尾空格，测试输入"  张三  "时结果页显示"张三"。
7. 在结果页顶部加一个进度条：正确率多少，进度条宽度就是百分之多少（用 `:style="{ width: accuracy + '%' }"`）。
8. 把未答检查升级成"列出具体题号"：alert 里写"第 2、4 题未答"。
9. 结果页里把错题单独标红、对题标绿，加个"答对 X 题 / 答错 Y 题"小结。
10. 姓名为空时提交，alert 提示"请先输入姓名"，挡住提交。

## 挑战题

### 挑战 1：未答提醒

**题干**：提交前检查未答题，挡住提交并提示具体题号。

**提示**：`answers.value.filter((a, i) => a === -1).map(...)` 或遍历找出未答下标。

**参考思路**：
- 遍历 answers，收集 `a === -1` 的那些下标 i。
- 下标 +1 转成题号。
- 如果数组非空，alert 提示，return 不提交。
- 本单元正文已给了参考写法，自己再写一遍。

### 挑战 2：watch 实时统计已答进度

**题干**：不用函数、不用 computed，改用 `watch` 监听 answers 变化，每次变化时打印一下"已答 X 题"。

**提示**：`watch(answers, (newVal) => { console.log(...) }, { deep: true })`。本项目正式做法还是 computed，这里只是体验 watch。

**参考思路**：
- `watch(answers, (newVal) => { ... })`。
- newVal 就是新的 answers 数组，`newVal.filter(a => a !== -1).length` 就是已答数。
- watch 和 computed 的区别：computed 是"算出一个值给模板用"，watch 是"数据变了执行一段副作用"（打日志、发请求、存 localStorage）。本项目不需要 watch，computed 够了。

### 挑战 3：成绩分级

**题干**：正确率 ≥ 90 显示"优秀 🎖️"，≥ 60 显示"及格"，否则显示"需努力"。用 v-if / v-else-if / v-else 三档。

**提示**：在结果页 accuracy 下面加三档提示。

**参考思路**：
- 顺序：先判 `>= 90`，再 `>= 60`，最后 else。
- 注意 v-if/v-else-if/v-else 要紧贴。

### 挑战 4：及格线可配置

**题干**：把及格线 60 抽成一个常量 `passLine = 60`，以后想改 70 只改一处。

**提示**：在 script 顶部 `const passLine = ref(60)`，模板里 `v-if="accuracy >= passLine"`。

**参考思路**：
- 抽常量是为了不硬编码。本项目小，但养成习惯。
- passLine 用 ref 还是普通 const？因为它不变，普通 const 就行（不用响应式）。但模板里用普通 const 也能访问。

## 验收点

- [ ] 点"提交试卷"后切换到结果页。
- [ ] 判分正确：每题选对才算分，与 `answer` 字段比对无误。
- [ ] 正确率自动计算并显示百分比。
- [ ] 结果页逐题展示对错（✓ / ✗）和正确答案。
- [ ] `v-if / v-else` 正确：未提交看不到结果页，提交后看不到答题页。
- [ ] 姓名输入框用 v-model 双向绑定，结果页显示姓名。
- [ ] 未答检查生效：有未答题时挡住提交并 alert 提示。
- [ ] computed 里读 ref 都加了 `.value`，无 `reduce is not a function` 报错。
- [ ] 除零边界处理：空题目数时正确率不出现 NaN。
- [ ] 浏览器控制台无报错、无警告。

## 本日指令速查

| 写法 | 作用 |
| --- | --- |
| `v-model="name"` | 表单双向绑定（输入框 ↔ 数据实时同步） |
| `v-model.trim="name"` | 自动去首尾空格 |
| `v-model.number="age"` | 自动转数字 |
| `computed(() => 公式)` | 依赖变化时自动重算的派生值 |
| `computed(() => { ... })` | 多行 computed 写法（带花括号要 return） |
| `questions.value.reduce((sum, q, i) => ..., 0)` | 遍历题目累加得分 |
| `answers.value.includes(-1)` | 判断是否有未答 |
| `arr.map((a, i) => ...)` | 遍历并变换数组 |
| `v-if` / `v-else` | 条件切换两个区块的显示 |
| `v-else-if` | 链式多分支（及格/良好/优秀） |
| `@click="submit"` | 提交按钮事件 |
| `alert('...')` | 浏览器原生弹窗（临时提示） |
| `Math.round(x)` | 四舍五入取整 |
| `watch(数据, (新值) => { ... })` | 监听数据变化执行副作用 |
| `Math.round(x)` | 四舍五入取整 |
| `alert('...')` | 浏览器原生弹窗（临时提示） |
| `:style="{ width: accuracy + '%' }"` | 动态绑宽度做进度条 |
| `v-if="accuracy >= 60"` | 按分数段显示不同提示 |
| `v-else-if` 三档 | 优秀/及格/不及格分级 |
| `questions.value.reduce(...)` | 遍历算总分 |
| `answers.value.includes(-1)` | 未答检查 |
| `Math.round(x * 100)` | 百分比取整 |
| `v-if="accuracy >= 60"` | 按分数段显示提示 |
| `submitted.value = true` | 切到结果页 |
| `@click.once` | 按钮只响应一次（防重复提交） |

## 今日配套检查点工程

- 代码目录：`day5/代码/`
- 启动方式：

```bash
cd day5/代码
npm install
npm run dev
```

- 该工程已实现本日全部教学点：`v-model` 姓名输入 + `computed` 得分 / 正确率 + 提交判分与结果页。

> 本单元小结：本单元做的事，相当于考试系统最后一步——交卷、阅卷、出成绩。`computed` 是后端同学最容易有亲切感的点：它就是 Service 里那个根据 answers 算分的方法，只不过 Vue 帮你做了缓存和自动触发。项目一到这里完整跑通，项目二会把这些能力用到更复杂的业务后台上。
