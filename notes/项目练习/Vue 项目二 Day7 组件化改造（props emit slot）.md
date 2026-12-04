---
title: "Vue 项目二 Day7 组件化改造（props / emit / slot）"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 7 · 组件化改造（props / emit / slot + 组件库原理）

> 项目二 · AI 模型实验管理平台 · Day7（第 2 单元）
> 配套工程：`day7/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day7/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元把列表页里重复出现的卡片抽成可复用组件，并从原理上说清"组件库到底是什么"。

| 前端 | 后端类比 |
|---|---|
| 重复的卡片 HTML/CSS | 复制粘贴三份一模一样的 Service |
| 抽成 `ModelCard.vue` | 抽成一个可复用的类 / 模块 |
| `defineProps({ model: Object })` | 构造函数签名 `ModelCard(Model model)` |
| `:model="m"` 传数据 | 调用方法时传实参 |
| `emit('remove-item', id)` | `applicationEventPublisher.publishEvent(new OrderPaidEvent(id))` |
| `<slot>` / `<slot name="x">` | Jinja2 的 `{% block content %}` / Thymeleaf 的 `th:replace` 占位符 |
| `<slot>默认内容</slot>` | `@RequestParam(required = false, defaultValue = "default")` |
| 组件库（Element Plus） | `spring-boot-starter-web`——引一个依赖拿到一堆配好、测好、文档齐全的 Bean |
| `defineExpose({ reset })` | 类里 `public` 一个 `reset()` 方法给外部调 |

---

> 项目二第 2 单元。之前我们做出了新建模型表单，现在回头看列表页：模型卡片在页面里重复出现，每多一个模型就要抄一遍同样的 HTML 和 CSS。
> 后端同学对这种感觉不陌生——这就是"复制粘贴三份一模一样的 Service"。解决办法也一样：把重复的东西抽成一个可复用的"模块 / 类"，在前端它叫**组件**。本单元还要从原理上讲清楚：你自己写的卡片组件，和 Element Plus 的 `el-card` 到底是不是一回事。

---

## 今日目标

- 会用 `props` 把父组件的数据传给子组件（父传子）。
- 会用 `emit` 让子组件触发事件通知父组件（子传父）。
- 会用 `slot` 插槽往组件里塞自定义内容。
- 理解组件库的本质：组件库 = 一堆封装好的可复用组件；你写的 `ModelCard` 和 `el-card` 是同一件事，只是库帮你把样式、交互、无障碍、主题都做好了，并知道该怎么选组件库。
- 理解"单向数据流"为什么是 Vue 的核心规则，以及 `defineExpose` 什么时候用。

---

## 核心知识点

### 1. props：父传子

#### 是什么

组件要复用，就得允许外部"喂"不同的数据进来。父组件在使用子组件时，用 `:属性名="数据"` 传进去；子组件内部用 `defineProps` 声明自己接收哪些属性。

#### 为什么需要它

如果组件不能接外部参数，它就是一个写死的模板——每次用都长一样，没法复用。props 让组件变成"参数化的函数"：同一个组件，传不同数据，渲染出不同结果。

#### 什么时候用

只要子组件要展示父组件的数据（列表项、详情卡片、表格行），就用 props。父组件持有数据，子组件负责"按这个数据长什么样"。

#### 常见误解

- 误解一：props 和普通变量一样可以在子组件里改。不对，props 是**只读**的——子组件改了，父组件不会跟着变，而且 Vue 会报警告。
- 误解二：props 必须传对象。不对，字符串、数字、布尔、数组、对象都能传。
- 误解三：props 一定要声明类型。不声明也能跑，但声明了能获得类型检查和默认值能力，工程上推荐声明。

> **后端同学先对个坐标**：`props` ≈ 构造函数 / 方法的**入参**——同一个类实例化多次，传入不同参数，得到不同行为。`defineProps({ model: Object })` 就相当于 Java 里 `public ModelCard(Model model)` 这个构造函数签名。

**基础写法：传一个对象**

```vue
<!-- ModelCard.vue（子组件） -->
<template>
  <div class="card">
    <!-- 直接用 props 里的 model，像用普通变量一样 -->
    <h3>{{ model.name }}</h3>
    <p>框架：{{ model.framework }}</p>
    <p>参数量：{{ model.params }}M</p>
  </div>
</template>

<script setup>
// 声明这个组件接收一个叫 model 的 prop，类型是对象
const props = defineProps({
  model: { type: Object, required: true }
})
// 注意：props 是只读的，子组件不要去改它，要改就通知父组件（见 emit）
</script>
```

```vue
<!-- ModelList.vue（父组件） -->
<template>
  <!-- v-for 循环出多个卡片，每个卡片传入不同的 model 对象 -->
  <ModelCard
    v-for="m in models"
    :key="m.id"
    :model="m"   <!-- ← 父传子：把每个 model 喂给卡片 -->
  />
</template>

<script setup>
import { ref } from 'vue'
import ModelCard from './ModelCard.vue'

const models = ref([
  { id: 1, name: 'resnet50', framework: 'pytorch', params: 25 },
  { id: 2, name: 'bert-base', framework: 'tensorflow', params: 110 }
])
</script>
```

**进阶写法：带默认值 + 多 props**

```vue
<!-- ModelCard.vue -->
<script setup>
defineProps({
  // 必填：不传会警告
  model: { type: Object, required: true },
  // 可选：不传时用默认值
  showParams: { type: Boolean, default: true },
  // 数字默认值
  index: { type: Number, default: 0 },
  // 字符串默认值
  theme: { type: String, default: 'default' }
})
</script>

<template>
  <div class="card" :class="`theme-${theme}`">
    <h3>{{ index + 1 }}. {{ model.name }}</h3>
    <p v-if="showParams">参数量：{{ model.params }}M</p>
  </div>
</template>
```

```vue
<!-- 父组件使用：只传 model，其他用默认值 -->
<ModelCard :model="m" />
<!-- 或者覆盖默认值 -->
<ModelCard :model="m" :show-params="false" theme="dark" />
```

**实战片段：props 自定义校验**

```vue
<script setup>
defineProps({
  model: {
    type: Object,
    required: true,
    // 还可以自定义校验函数
    validator(value) {
      return value && typeof value.name === 'string'
    }
  }
})
</script>
```

> **后端同学先对个坐标**：`validator` 函数就像你后端 `@Valid` + 自定义 `@Pattern`——父组件传错了数据形状，开发控制台立刻报警，不用等线上出问题。

**常见错误写法对比**

```vue
<!-- ❌ 错误：在子组件里直接改 props -->
<script setup>
const props = defineProps({ model: Object })
function rename() {
  props.model.name = '新名字'  // Vue 会警告：不要直接改 props
}
</script>

<!-- ✅ 正确：通过 emit 通知父组件，让父组件自己改 -->
<script setup>
const props = defineProps({ model: Object })
const emit = defineEmits(['rename'])
function rename() {
  emit('rename', { id: props.model.id, newName: '新名字' })
}
</script>
```

**对照表：props 写法速查**

| 写法 | 含义 |
|---|---|
| `:model="m"` | 传变量（带冒号，绑数据） |
| `model="resnet50"` | 传字符串字面量（不带冒号） |
| `:show-params="true"` | 传布尔值 |
| `:index="0"` | 传数字 |
| `theme="dark"` | 传字符串 "dark" |
| `:theme="'dark'"` | 同上，等价写法 |

关键点：
- `:model="m"` 前面的冒号 `:` 表示"绑数据"，不加冒号传的就是字符串 `"m"`。
- 子组件里 `props.model` 是只读的，不要在子组件里 `props.model.name = 'x'` 去改。
- 带默认值的 props 父组件可以不传，组件内部照样能跑。

---

### 2. emit：子传父

#### 是什么

子组件不能直接改父组件的数据，但它可以"喊一声"：用户在卡片上点了按钮，请父组件来处理。这就是 `emit`——子组件触发一个自定义事件，父组件用 `@事件名` 监听。

#### 为什么需要它

这是"单向数据流"规则的必然结果：父 → 子只能靠 props 往下流；子 → 父不能直接改，只能通过事件"通知"。这样数据流向永远是单向的，出问题时好排查——数据是谁改的，一眼能看到。

#### 什么时候用

只要子组件上发生了一个用户交互（点按钮、选选项、拖滑块），而这个交互需要影响父组件持有的数据，就用 emit。子组件本身不存业务数据，它只负责"把用户动作报上去"。

#### 常见误解

- 误解一：emit 的事件名必须全小写。实际上 Vue 推荐用 kebab-case（`remove-item`），camelCase（`removeItem`）在 JS 里定义时也能工作，模板里监听时要写 kebab-case。
- 误解二：emit 可以返回值。不对，emit 是"通知"，没有返回值；父组件处理完数据后，会通过 props 再传回来，形成闭环。
- 误解三：一个组件只能 emit 一个事件。不对，可以声明多个，每个对应不同动作。

> **后端同学先对个坐标**：`emit` ≈ 你调用的库函数在特定时机抛出的**回调 / 事件**（比如消息队列消费失败时发一个错误事件），由上层决定怎么处理。你后端写的 `applicationEventPublisher.publishEvent(new OrderPaidEvent(id))`，在前端就是 `emit('order-paid', id)`。

**基础写法：子组件 emit，父组件监听**

```vue
<!-- ModelCard.vue（子组件） -->
<template>
  <div class="card">
    <h3>{{ model.name }}</h3>
    <!-- 点删除按钮时，触发一个名为 remove 的事件，把 model.id 带出去 -->
    <el-button type="danger" size="small" @click="onRemove">删除</el-button>
  </div>
</template>

<script setup>
defineProps({ model: { type: Object, required: true } })
// 声明这个组件会触发哪些事件
const emit = defineEmits(['remove'])

function onRemove() {
  // 第二个参数是要传给父组件的数据（这里传被删模型的 id）
  emit('remove', model.id)
}
</script>
```

```vue
<!-- ModelList.vue（父组件） -->
<template>
  <!-- @remove 监听子组件发出的事件，拿到 id 后自己改数据 -->
  <ModelCard
    v-for="m in models"
    :key="m.id"
    :model="m"
    @remove="handleRemove"   <!-- ← 子传父 -->
  />
</template>

<script setup>
import { ref } from 'vue'
import ModelCard from './ModelCard.vue'

const models = ref([/* ...同上... */])

// id 来自子组件 emit 时带的参数
function handleRemove(id) {
  models.value = models.value.filter(m => m.id !== id)
}
</script>
```

**进阶写法：一个组件 emit 多个事件**

```vue
<!-- ModelCard.vue -->
<template>
  <div class="card">
    <h3>{{ model.name }}</h3>
    <el-button size="small" @click="onEdit">编辑</el-button>
    <el-button size="small" @click="onToggleFav">收藏</el-button>
    <el-button type="danger" size="small" @click="onRemove">删除</el-button>
  </div>
</template>

<script setup>
defineProps({ model: Object })
// 一次声明三个事件
const emit = defineEmits(['edit', 'toggle-fav', 'remove'])

function onEdit()      { emit('edit', model.id) }
function onToggleFav() { emit('toggle-fav', model.id) }
function onRemove()    { emit('remove', model.id) }
</script>
```

```vue
<!-- 父组件：分别监听三个事件 -->
<ModelCard
  :model="m"
  @edit="handleEdit"
  @toggle-fav="handleToggleFav"
  @remove="handleRemove"
/>
```

**实战片段：emit 带复杂数据（不只是 id）**

```vue
<script setup>
defineProps({ model: Object })
const emit = defineEmits(['submit'])

function onSubmit() {
  // 提交时把整个表单数据抛给父组件，父组件决定怎么发请求
  emit('submit', {
    id: props.model.id,
    name: props.model.name,
    framework: props.model.framework,
    submittedAt: new Date().toISOString()
  })
}
</script>
```

> **后端同学先对个坐标**：emit 第二个参数可以是任意 JS 值——对象、数组、字符串都行。这就像你后端发事件时 `new OrderPaidEvent(orderId, userId, amount)`，事件体想带多少字段就带多少。

**常见错误写法对比**

```vue
<!-- ❌ 错误：子组件里直接改父组件传下来的 props -->
<script setup>
defineProps({ model: Object })
function toggleFav() {
  model.fav = !model.fav  // Vue 警告：不要改 props
}
</script>

<!-- ✅ 正确：emit 通知父组件，父组件改自己的数据 -->
<script setup>
defineProps({ model: Object })
const emit = defineEmits(['toggle-fav'])
function toggleFav() { emit('toggle-fav', model.id) }
</script>
```

**对照表：单向数据流走向**

| 方向 | 手段 | 例子 |
|---|---|---|
| 父 → 子 | props（带 `:` 传值） | `<ModelCard :model="m" />` |
| 子 → 父 | emit 事件（父用 `@xxx` 监听） | `emit('remove', id)` → `@remove="fn"` |
| 子改父数据 | 不能直接改，必须走 emit | 父组件在监听函数里改自己的 ref |

关键点：
- 数据"单向流动"：父传子靠 props，子想改父的数据只能 emit 事件、让父自己改。这是 Vue 的核心规则，别绕开它。
- `emit('remove', id)` 第二个参数会原样交到父组件 `@remove="handleRemove"` 的函数第一个参数上。

---

### 3. slot 插槽：往组件里塞内容

#### 是什么

props 传的是"数据"，slot 传的是"一段 HTML / 别的组件"。你做了一个卡片组件，但希望父组件自己决定卡片里面除了标题之外还放什么——这就是插槽。

#### 为什么需要它

如果没有 slot，组件的内部结构就被写死了——你做了一个卡片，里面只能放 `<h3>` 和 `<p>`，父组件想加个按钮都加不进去。slot 让组件变成"壳子固定、内容可定制"的模板。

#### 什么时候用

只要你做的组件是一个"容器"（卡片、弹窗、面板、布局块），内部内容每次使用都不一样，就用 slot。常见的：`el-card` 的 body、`el-dialog` 的内容区、`el-table` 的操作列。

#### 常见误解

- 误解一：slot 只能放一段文字。不对，可以放任何东西：文字、按钮、表单、甚至另一个组件。
- 误解二：一个组件只能有一个 slot。不对，可以有"默认插槽"和多个"具名插槽"。
- 误解三：slot 里的内容不能访问子组件的数据。实际上 slot 内容是在父组件作用域编译的，能访问父组件的数据；如果要让子组件往 slot 里传数据，那叫"作用域插槽"（进阶，本单元先了解）。

> **后端同学先对个坐标**：slot ≈ 模板引擎里的**占位符 / 模板片段**（Jinja2 的 `{% block content %}`），壳子是固定的，内容由调用方填。你后端写 Thymeleaf 时 `<div th:replace="layout :: header"></div>`，那就是 slot 的思想——壳子复用，内容替换。

**基础写法：默认插槽**

```vue
<!-- MyCard.vue（带插槽的卡片壳） -->
<template>
  <div class="card">
    <div class="card-header">{{ title }}</div>
    <!-- <slot> 就是一个"坑位"：父组件塞进来什么，这里就显示什么 -->
    <div class="card-body">
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
defineProps({ title: { type: String, required: true } })
</script>
```

```vue
<!-- 父组件使用：标签中间夹的内容，就是塞进 slot 的内容 -->
<MyCard title="模型 A">
  <p>这段文字会出现在卡片 body 里</p>
  <el-button>自定义按钮</el-button>
</MyCard>
```

**进阶写法：具名插槽（多个坑位）**

```vue
<!-- MyCard.vue：有 header / default / footer 三个坑位 -->
<template>
  <div class="card">
    <div class="card-header">
      <!-- 标题：默认插槽放标题文字 -->
      <slot name="title">默认标题</slot>
      <!-- 右上角操作区 -->
      <span class="extra">
        <slot name="actions"></slot>
      </span>
    </div>
    <div class="card-body">
      <slot></slot>  <!-- 没名字的就是默认插槽 -->
    </div>
    <div class="card-footer">
      <slot name="footer"></slot>
    </div>
  </div>
</template>

<script setup>
defineProps({ title: String })
</script>
```

```vue
<!-- 父组件：用 <template #名称> 往指定坑位塞内容 -->
<MyCard>
  <template #title>
    <strong>resnet50</strong>
  </template>
  <template #actions>
    <el-button size="small">编辑</el-button>
  </template>

  <!-- 默认插槽：不用 template 包，直接写在标签里 -->
  <p>这是卡片 body 里的内容</p>

  <template #footer>
    <small>更新于 2026-10-01</small>
  </template>
</MyCard>
```

**实战片段：插槽默认内容（父组件不传时显示兜底）**

```vue
<!-- 子组件：<slot> 标签中间写的就是"默认内容" -->
<div class="card-body">
  <slot>
    <p style="color:#999">暂无内容</p>  <!-- 父组件不传 slot 时显示这个 -->
  </slot>
</div>
```

> **后端同学先对个坐标**：插槽默认内容 ≈ 你后端 `@RequestParam(required = false, defaultValue = "default") String name`——调用方不传参数时用默认值，传了就用调用方的。

**常见错误写法对比**

```vue
<!-- ❌ 错误：往具名插槽塞内容时，忘了用 <template #name> 包 -->
<MyCard>
  <el-button>编辑</el-button>  <!-- 这会被当成默认插槽内容 -->
</MyCard>

<!-- ✅ 正确：具名插槽必须用 <template #name> 包起来 -->
<MyCard>
  <template #actions>
    <el-button>编辑</el-button>
  </template>
</MyCard>
```

关键点：组件结构（卡片壳、标题栏）固定不变，内部内容每次都能不一样——这就是"复用壳子、定制内容"。

---

### 4. 组件库原理与选型

#### 是什么

之前我们对比了"手写输入框 vs `el-input`"，本单元从原理上把它讲透：组件库到底是什么？你写的 `ModelCard` 和 `el-card` 有什么区别？为什么选 Element Plus？

#### 为什么要懂原理

只会用 `el-input` 是"调库"，懂了"组件 = props + emit + slot"的原理，你就能：
- 看懂组件库文档（每个 props 是什么意思、每个 emit 什么时候触发）
- 自己写业务组件（把项目里重复出现的 UI 块抽出来）
- 出问题时知道往哪查（是 props 传错了？还是 emit 没监听？）

#### 什么时候自己写组件 vs 用组件库

- 项目里重复出现 2 次以上的 UI 块 → 抽成自己的业务组件（`ModelCard`、`TaskItem`）。
- 通用基础控件（输入框、按钮、表格、弹窗）→ 用组件库，不要自己写。

#### 常见误解

- 误解一：组件库是一个 JS 框架。不对，它就是一堆 `.vue` 文件，和你写的 `ModelCard.vue` 没本质区别。
- 误解二：用了组件库就不能写自己的组件。不对，业务组件和组件库是互补的——`el-card` 是壳，你在里面填 `ModelCard` 的内容。
- 误解三：换个组件库（Ant Design Vue / Naive UI）就要重学一遍。不对，props/emit/slot 三件套是所有 Vue 组件库的通用约定。

> **后端同学先对个坐标**：组件库 ≈ 后端的 `spring-boot-starter-web`——你引入一个依赖，就拿到一堆配置好、测好、文档齐全的 Bean。你自己写的 `@Service` 和 starter 里的 `@Service` 在 Spring 眼里没区别，只是 starter 的那个更通用、被更多人验证过。

**你写的 ModelCard vs el-card 对照表**

| 维度 | 你写的 ModelCard | Element Plus 的 el-card |
|---|---|---|
| 文件本质 | 一个 `.vue` 文件 | 也是一个 `.vue` 文件（库封装好） |
| 接数据 | `defineProps({ model: Object })` | `defineProps({ header: String, shadow: String })` |
| 通知事件 | `emit('remove', id)` | `emit('click')` |
| 留坑位 | `<slot>` | `<slot>`（默认 + header） |
| 样式 | 自己写 CSS | 库写好，带主题变量 |
| 交互状态 | 自己加 hover / loading | 库封装好 |
| 无障碍 | 自己考虑 | 库做了 |
| 验证范围 | 你这一个项目 | 成千上万个项目用过 |

**选型口径（一句话记住）**：生态成熟、文档好、国内常用，选 **Element Plus**。学会它之后，Ant Design Vue、Naive UI 等其他库思路完全通用——都是 props / emit / slot 这三件套。

**实战片段：用 el-card 重做 ModelCard 的壳**

```vue
<!-- 用 el-card 当壳，内容还是你自己的业务数据 -->
<el-card shadow="hover">
  <template #header>
    <div class="card-header">
      <span>{{ model.name }}</span>
      <el-button size="small" @click="emit('remove', model.id)">删除</el-button>
    </div>
  </template>
  <p>框架：{{ model.framework }}</p>
  <p>参数量：{{ model.params }}M</p>
</el-card>
```

看到没？`el-card` 就是一个带 header 具名插槽的卡片壳，和你自己写的 `MyCard` 一模一样——只是它的阴影、圆角、padding、hover 效果都调好了。

---

### 5. defineExpose：子组件暴露方法给父组件（补充）

#### 是什么

绝大多数父子通信靠 props + emit 就够了。但偶尔有这种场景：父组件想主动调子组件的方法（比如"表单组件，父组件点保存时调用子组件的 `validate()`"）。这时候用 `defineExpose` 把子组件的方法暴露出去，父组件通过模板 ref 调用。

#### 为什么需要它

props 是"父传子数据"，emit 是"子通知父事件"——都是"被动"的。父组件想"主动"让子组件做一件事（如聚焦输入框、清空表单、触发校验），就得用 expose。

#### 常见误解

- 误解一：这会破坏单向数据流。不会——expose 的是**方法**，父组件调方法时，子组件内部自己决定怎么改自己的状态，父组件不直接碰子组件的数据。

> **后端同学先对个坐标**：`defineExpose` ≈ Java 里 public 方法——类的私有字段别人不能直接改，但你可以 public 一个 `reset()` 方法让外部调。内部怎么 reset 是类自己的事。

```vue
<!-- ModelForm.vue（子组件） -->
<script setup>
import { ref } from 'vue'
const formRef = ref(null)

function validate() {
  // ... 校验逻辑 ...
  return true
}
function reset() {
  // ... 清空表单 ...
}

// 把这两个方法暴露给父组件
defineExpose({ validate, reset })
</script>
```

```vue
<!-- 父组件 -->
<template>
  <ModelForm ref="formCompRef" @submit="onSubmit" />
  <el-button @click="save">保存</el-button>
  <el-button @click="formCompRef.reset()">重置</el-button>
</template>

<script setup>
import { ref } from 'vue'
const formCompRef = ref(null)

function save() {
  // 父组件主动调子组件的校验方法
  if (formCompRef.value.validate()) {
    console.log('校验通过，准备提交')
  }
}
</script>
```

---

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| 子组件直接改 props | 界面偶尔能变，但控制台刷 `Avoid mutating a prop directly` | 走 `emit('rename', { id, newName })`，父组件改自己的数据 |
| emit 事件名大小写不匹配 | 事件触发了，父组件监听函数没执行 | 两边统一 kebab-case（`emit('remove-item')` ↔ `@remove-item`） |
| 组件通信"断链" | props 漏传得 `undefined`、emit 没人监听被静默丢弃，控制台不报错 | props 声明 `required: true`；`defineEmits` 与父端 `@xxx` 逐字符对照 |
| 自定义组件 `v-model` 不会写 | 加了 `v-model` 却没反应 | 子组件收 `modelValue` prop + `emit('update:modelValue', 新值)` |
| 具名插槽没传内容 | 卡片底部留一块空白 | 给 `<slot name="footer">` 写默认内容，或 `v-if="$slots.footer"` 包容器 |
| `v-for` 没加 `:key` | 删除中间一项后卡片内容与 DOM 错位 | `:key` 用数据唯一 id，不用 index |
| `defineExpose` 后父端 ref 是 `undefined` | `Cannot read property 'validate' of undefined` | 在 `onMounted` 之后（或 `nextTick`）再调 |
| props 传对象、父改子没反应 | 子组件卡片上的名字没变 | 确认父端列表是 `ref` / `reactive`；改对象属性直接改即可（Vue 3 Proxy 能检测） |

### 坑 1：子组件直接改 props，控制台报警告

**现象**：子组件里写 `props.model.name = '新名字'`，界面偶尔能变，但 Vue 控制台一片警告："Avoid mutating a prop directly"。

**为什么**：Vue 强制单向数据流——props 是父组件传下来的快照，子组件改了，父组件不知道，下次父组件重新渲染时又会覆盖回去，导致状态不一致。

**正确做法**：子组件不改 props，而是 `emit('rename', newName)` 通知父组件，父组件改自己的数据，再通过 props 传回来。

```vue
// ❌ 错误
props.model.name = '新名字'

// ✅ 正确
emit('rename', { id: props.model.id, newName: '新名字' })
```

### 坑 2：emit 事件名大小写不匹配，父组件监听不到

**现象**：子组件 `emit('removeItem', id)`，父组件写 `@removeItem="fn"`，结果事件触发了但 fn 没执行。

**为什么**：HTML 模板里的事件名不区分大小写，Vue 推荐子组件 emit 用 camelCase，但父组件在模板里监听时要用 kebab-case。

**正确做法**：统一用 kebab-case 写事件名，避免大小写问题。

```js
// 子组件：用 kebab-case
emit('remove-item', id)

<!-- 父组件：同样 kebab-case -->
<ModelCard @remove-item="handleRemove" />
```

### 坑 3：组件通信"断链"——忘传 props 或没监听 emit，数据静默丢

**现象**：父组件传了 `:model="m"`，但子组件里 `{{ model.name }}` 是空；或者子组件 `emit('remove', id)` 了，父组件没反应。控制台没报错，但数据就是不通。

**为什么**：Vue 不会强制校验"父组件有没有监听 emit"——你 emit 了但没人监听，它就静默丢弃。props 没传时子组件拿到 `undefined`，如果没声明 `required` 也不报警。

**正确做法**：
- props 声明 `required: true`，漏传时控制台立刻警告。
- emit 的事件名两边对照检查：子组件 `defineEmits` 里写的字符串，必须和父组件 `@xxx` 完全一致。

```js
// 子组件：required 漏传立刻警告
defineProps({ model: { type: Object, required: true } })
// 子组件：声明所有 emit 事件
defineEmits(['remove-item', 'toggle-fav'])
```

### 坑 4：自定义组件 v-model 原理

**现象**：你想给 `ModelCard` 加一个"展开/收起"的 v-model 双向绑定，不知道怎么写。

**为什么**：原生 `v-model` 在组件上不是魔法——它本质是 `:model-value="x" @update:model-value="x = $event"` 的语法糖。子组件要支持 v-model，就得接收 `modelValue` prop，并 emit `update:modelValue` 事件。

**正确做法**：

```vue
<!-- 子组件：支持 v-model -->
<script setup>
defineProps({ modelValue: Boolean })
const emit = defineEmits(['update:modelValue'])
function toggle() { emit('update:modelValue', !props.modelValue) }
</script>
```

```vue
<!-- 父组件：就像用原生 input 一样用 -->
<ModelCard v-model="expanded" />
<!-- 等价于 -->
<!-- <ModelCard :model-value="expanded" @update:model-value="expanded = $event" /> -->
```

### 坑 5：slot 没传内容时，组件看起来"空了一块"

**现象**：你写了个带 `<slot name="footer"></slot>` 的卡片，父组件没传 footer，结果卡片底部留了一块空白。

**为什么**：具名插槽如果父组件不传，默认就是空——但子组件如果给 footer 包了一层 `<div class="footer">`，那个 div 还在，只是里面空的。

**正确做法**：给 slot 写默认内容，或者用 `$slots.footer` 判断一下再渲染外层 div。

```vue
<!-- 子组件：slot 里写默认内容 -->
<div class="card-footer">
  <slot name="footer">暂无操作</slot>
</div>

<!-- 或者：用 $slots 判断要不要渲染 footer 容器 -->
<div class="card-footer" v-if="$slots.footer">
  <slot name="footer"></slot>
</div>
```

### 坑 6：v-for 里没加 :key，列表更新时错乱

**现象**：v-for 渲染卡片列表，删除中间一个卡片后，后面卡片的内容和 DOM 对不上。

**为什么**：Vue 用 `:key` 来识别列表项是"同一个"还是"新的"。没有 key，Vue 会按位置复用 DOM，导致内容错位。

**正确做法**：v-for 必须加 `:key`，且 key 用数据里的唯一 id，不要用 index。

```vue
<!-- ✅ 正确：用 id 做 key -->
<ModelCard v-for="m in models" :key="m.id" :model="m" />

<!-- ❌ 错误：用 index 做 key，删除中间项会错位 -->
<!-- <ModelCard v-for="(m, i) in models" :key="i" :model="m" /> -->
```

### 坑 7：defineExpose 暴露了方法，但父组件 ref 是 undefined

**现象**：父组件写 `formCompRef.value.validate()`，报错"Cannot read property 'validate' of undefined"。

**为什么**：模板 ref 在组件还没挂载完时是 `undefined`。如果你在 `onMounted` 之前调它，就会炸。

**正确做法**：在 `onMounted` 之后调用，或者等 nextTick。

```vue
<script setup>
import { ref, onMounted } from 'vue'
const formCompRef = ref(null)

onMounted(() => {
  // 这时子组件已经挂载，ref 才有值
  formCompRef.value.validate()
})
</script>
```

### 坑 8：props 传对象时，父组件改了子组件没反应

**现象**：父组件 `models.value[0].name = '新名字'`，子组件卡片上的名字没变。

**为什么**：`ref([...])` 包的是数组，改数组里对象的属性，Vue 3 的 Proxy 能检测到——但如果你是整体替换数组元素引用，或者用了 `reactive` 包裹的对象嵌套不深，要确认是响应式的。

**正确做法**：确保父组件的列表是 `ref` 或 `reactive`；改对象属性时直接改（Vue 3 能检测），不要整个重新赋值一个普通对象。

```js
// ✅ 正确：直接改响应式对象的属性
models.value[0].name = '新名字'

// ✅ 正确：整体替换数组（ref 的 .value 重新赋值也能触发更新）
models.value = models.value.map(m => m.id === 1 ? { ...m, name: '新名字' } : m)
```

---

## 随堂练习

### 基础练习

1. 把之前新建的表单也抽成一个 `ModelForm.vue` 组件，父组件通过 `props` 传入初始值，提交时通过 `emit('submit', formData)` 把数据抛出去。
2. 给 `ModelCard` 加一个"收藏"按钮，点击后 emit 一个 `toggle-fav` 事件，父组件根据 id 切换该模型的收藏状态。
3. 用之前写的 `MyCard` 插槽组件，分别包一个模型卡片、一段说明文字、一个表单，体会"同一个壳子装不同内容"。
4. 给 `ModelCard` 加一个 `show-params` 布尔 prop，默认 `true`，父组件传 `false` 时隐藏参数量那一行。

### 进阶练习

5. 做一个 `TaskItem.vue` 组件，props 接收任务对象（id/name/status），emit `select` 事件通知父组件"选中了这个任务"。
6. 给 `MyCard` 加两个具名插槽：`title` 和 `actions`，父组件分别塞标题文字和操作按钮。
7. 用 `defineExpose` 让 `ModelForm` 暴露一个 `reset()` 方法，父组件点"重置"按钮时调用它清空表单。
8. 做一个 `StatusTag.vue` 组件：props 接收 `status`（pending/running/done/failed），根据状态显示不同颜色的标签；emit 一个 `click` 事件。
9. 写一个 `SearchBar.vue` 组件：props 接收 `placeholder`，v-model 绑搜索关键字（提示：用 `modelValue` + `update:modelValue`），父组件可以 `v-model="keyword"`。

---

## 挑战题

### 挑战 1：slot 做带标题卡片 + 具名插槽

**题干**：用 slot 做一个"带标题的卡片"组件：标题栏内容（比如右上角放一个操作按钮）也允许父组件自定义——试试"具名插槽"，给 `<slot name="extra">` 起个名字，父组件用 `<template #extra>` 往这个坑位里塞内容。

**提示**：
- 子组件 `MyCard.vue` 里写 `<slot name="extra"></slot>` 放在标题栏右侧。
- 父组件用 `<template #extra><el-button>设置</el-button></template>` 塞内容。
- 给 `extra` 插槽加默认内容（一个"更多"按钮），父组件不传时也有兜底。

**参考思路**：子组件标题栏 flex 布局，左边标题文字，右边 `<slot name="extra">`；父组件不传时显示默认的"···"按钮。这就是 `el-card` 的 `header` 插槽背后的设计。

### 挑战 2：具名插槽 title/actions + defineExpose

**题干**：扩展 `MyCard`，让它支持三个具名插槽：`title`（标题）、`actions`（右上角操作区）、默认（body）。同时用 `defineExpose` 暴露一个 `collapse()` 方法，让父组件能主动收起卡片 body。

**提示**：
- 子组件内部维护一个 `collapsed` ref，body 用 `v-show="!collapsed"` 控制显隐。
- `defineExpose({ collapse: () => collapsed.value = true })`。
- 父组件通过模板 ref 调 `cardRef.collapse()`。

**参考思路**：collapsed 是子组件内部状态，父组件不直接改——通过 expose 一个方法来"请求"子组件收起。这是"命令式"通信，和 props/emit 的"声明式"互补。

### 挑战 3：组件通信全链路——ModelForm 提交父组件

**题干**：把"新建模型表单"抽成 `ModelForm.vue`：
- props 接收 `initialValues`（编辑时回填用）
- 内部维护自己的 form 数据
- 点提交时做校验，校验通过 `emit('submit', formData)`
- 用 `defineExpose` 暴露 `reset()` 和 `validate()`

**提示**：
- 子组件 `onMounted` 时把 `props.initialValues` 拷一份到本地 ref，避免直接改 props。
- 父组件 `<ModelForm ref="formRef" :initial-values="record" @submit="onSubmit" />`。
- 父组件保存按钮点下去先 `formRef.value.validate()`，通过了再等子组件 emit submit。

**参考思路**：这是实际项目里"弹窗表单"的标准模式——表单组件自己管状态和校验，父组件只负责"什么时候弹、提交后做什么"。props 进、emit 出、expose 主动调方法，三件套全用上。

---

## 验收点

- [ ] 列表页的模型卡片已抽成独立的 `ModelCard.vue` 组件，父组件用 `v-for` + `:model="m"` 渲染多个卡片。
- [ ] 子组件删除按钮通过 `emit('remove-item', id)` 通知父组件，父组件能正确从列表里删掉对应模型。
- [ ] 做过一个带 `<slot>` 的组件，并在父组件里往插槽里塞了自定义内容。
- [ ] 至少做过一个具名插槽（`<slot name="xxx">` + `<template #xxx>`）。
- [ ] 用 `defineExpose` 暴露过至少一个方法（如 `reset()`），父组件通过模板 ref 调用成功。
- [ ] v-for 渲染列表时加了 `:key`，且 key 用的是数据 id 而不是 index。
- [ ] 能口头讲清：`ModelCard` 和 `el-card` 在原理上是同一种东西，组件库帮你额外做了样式、交互状态、无障碍、主题。
- [ ] 能说清为什么本项目选 Element Plus（生态成熟、文档好、国内常用）。
- [ ] 能讲清"单向数据流"：父传子靠 props，子改父数据靠 emit，不能直接改 props。
- [ ] 项目能 `npm run dev` 启动，列表页复用组件后显示正常。

---

## 本日指令 / API 速查

| 写法 | 作用 |
|---|---|
| `defineProps({ model: Object })` | 子组件声明接收的 props（父传子） |
| `defineProps({ model: { type: Object, required: true } })` | 带类型 + 必填声明 |
| `defineProps({ size: { type: String, default: 'default' } })` | 带默认值的 prop |
| `:model="m"`（父组件里） | 向子组件传入数据，注意带冒号 |
| `model="default"`（父组件里） | 传字符串字面量，不带冒号 |
| `defineEmits(['remove-item'])` | 子组件声明会触发的事件 |
| `emit('remove-item', id)` | 子组件触发事件并带数据（子传父） |
| `@remove-item="handleRemove"`（父组件里） | 监听子组件发出的事件 |
| `<slot></slot>` | 默认插槽坑位 |
| `<slot name="actions"></slot>` | 具名插槽 |
| `<template #actions>...</template>` | 父组件往具名插槽塞内容 |
| `<slot>默认内容</slot>` | 插槽默认兜底内容 |
| `$slots.actions` | 判断父组件是否传了某个具名插槽 |
| `defineExpose({ fn })` | 暴露子组件方法给父组件通过 ref 调 |
| `<ModelForm ref="formRef" />` | 父组件拿子组件实例 |
| `formRef.value.validate()` | 调用子组件暴露的方法 |
| `v-model="x"`（组件上） | 等价 `:model-value="x" @update:model-value="x = $event"` |
| `:key="m.id"` | v-for 列表项的唯一标识 |
| 单向数据流 | props 只读，子改父数据只能靠 emit |

---

## 今日配套检查点工程

- 代码目录：`day7/代码/`
- 启动方式：进入该目录后执行 `npm install && npm run dev`
- 该工程实现了本单元全部教学点：列表页已用 props/emit 拆出 `ModelCard` 等可复用组件，并含一个带插槽的卡片示例。
