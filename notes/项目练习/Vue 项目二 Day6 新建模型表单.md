---
title: "Vue 项目二 Day6 新建模型表单"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 6 · 新建模型表单

> 项目二 · AI 模型实验管理平台 · Day6（第 1 单元）
> 配套工程：`day6/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day6/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元换一个新项目、做第一个真实功能：一个可填写、可校验、能拿到数据的新建模型表单，顺带对比"手写输入框 vs Element Plus"。

| 前端 | 后端类比 |
|---|---|
| `v-model` 双向绑定 | 表单框架自动把 `<input>` 的值绑到对象字段，不用在 Controller 里 `request.getParameter("name")` 再 set |
| 复选框组绑数组 | 接收一个 `List<String> optimizers` 参数，前端勾几个、数组里就有几个 |
| 手写 `:value` + `@input` 再赋值 | 每个接口都手写 `String name = request.getParameter("name"); obj.setName(name)`——能跑但没必要 |
| 纯 JS 校验（`if` 分支） | Controller 里的 `if (name == null) return "名称不能为空"`，对应后端 `@NotBlank`、`@Min` |
| 正则校验 `/^\//.test(path)` | `@Pattern(regexp = ...)`，前后端正则语法几乎一样 |
| 校验函数抽成 `utils/validators.js` 复用 | 把 `@NotBlank` / `@Email` 抽成自定义注解 `@MobilePhone`，任何 DTO 字段都能复用 |
| 手写输入框 CSS | 每个 Controller 都手写同一段参数校验代码 |
| `el-input` / `el-button` | 团队封装好的 `@RestControllerAdvice` + 通用注解；组件库 = 前端世界里的公共 starter |
| 原生 `<select>` → `el-select` | 手写 `Map<String, String>` 做下拉选项 → 团队封装的 `EnumDictService.getOptions('framework')` |

---

> 项目二《AI 模型实验管理平台》第 1 单元。从这里开始，我们换一个新项目：一个管理 AI 模型和训练任务的后台系统。本单元做第一个真实功能——**新建模型的表单**。
> 后端同学可以把它类比成：你以前写过的"新增一条数据"的 POST 接口对应的录入页面，只是这次表单跑在浏览器里、数据先经过前端校验再发出去。

---

## 今日目标

- 能用 `input` / `select` / `textarea` 搭出一个模型录入表单，并用 `v-model` 让输入内容和数据实时同步。
- 能用纯 JS 逻辑做表单校验（必填项、格式检查），提交前拦下不合法的数据。
- 第一次接触 UI 组件库 Element Plus：先手写一遍输入框和按钮的样式，再换成 `el-input` / `el-button`，直观感受"组件库到底帮你省了多少 CSS"。
- 理解 `v-model` 在不同控件上的行为差异，以及 `.number` / `.trim` 修饰符解决了哪两类常见坑。
- 能说出"手写表单 vs Element Plus 表单"在样式、交互、校验三方面的工作量对照。

---

## 核心知识点

### 1. HTML 表单控件 + v-model 双向绑定

#### 是什么

一个录入表单通常由三类控件组成：单行输入框 `input`、下拉选择 `select`、多行文本 `textarea`。在 Vue 里，用 `v-model` 把控件和一个响应式变量绑在一起——你改输入框，变量自动变；你改变量，输入框自动变。这就是"双向绑定"。

#### 为什么需要它

如果没有 `v-model`，你得自己监听每个控件的 `input` 事件，再手动把事件里的 `e.target.value` 赋给你的数据对象；反过来，程序里想清空表单或回填数据，还得手动去找 DOM 节点 `.value = ''`。控件一多就是一大坨样板代码。`v-model` 把"DOM 节点 ↔ JS 变量"这根双向数据线自动接好了。

#### 什么时候用

只要是"用户要往里打字、选选项、写多行文本"的地方，就用 `v-model`。它不是某个控件的专属 API，而是 Vue 给所有表单控件准备的统一绑定语法。

#### 常见误解

- 误解一：`v-model` 是"把变量显示在输入框里"。不对，它是**双向**的——你改输入框它变，你改它输入框也跟着变。
- 误解二：`v-model` 只能绑字符串。它绑什么类型取决于控件：`select` 绑的是 `option` 的 `value`，复选框绑的是布尔值或数组，后面会见到。
- 误解三：`v-model` 和 `:value="x"` 是一回事。不对，`:value` 只是单向显示，用户在输入框里打字变量不会变；`v-model` 是 `:value` + `@input` 的语法糖。

> **后端同学先对个坐标**：`v-model` ≈ 你以前用表单框架（如 Django Form / Spring 表单标签）自动把 `<input>` 的值绑定到一个 Java/JS 对象字段上。你不用自己在 Controller 里 `request.getParameter("name")` 再 set 进对象，框架帮你绑好了；`v-model` 就是浏览器版的这层绑定。

**基础写法：三类控件各一个**

```vue
<template>
  <!-- 模型名称：单行输入框 -->
  <label>模型名称</label>
  <input v-model="form.name" placeholder="例如：resnet50-finetune" />

  <!-- 框架：下拉选择 -->
  <label>训练框架</label>
  <select v-model="form.framework">
    <option value="pytorch">PyTorch</option>
    <option value="tensorflow">TensorFlow</option>
    <option value="mxnet">MXNet</option>
  </select>

  <!-- 备注：多行文本 -->
  <label>备注说明</label>
  <textarea v-model="form.remark" rows="3" placeholder="这个模型是干什么用的"></textarea>
</template>

<script setup>
import { reactive } from 'vue'

// 一个响应式对象，装下整张表单的数据
// form.name / form.framework / form.remark 会随输入框实时变化
const form = reactive({
  name: '',
  framework: 'pytorch', // 下拉默认选中 PyTorch
  remark: ''
})
</script>
```

**进阶写法：加上 `type`、修饰符，让类型更准确**

```vue
<template>
  <!-- 参数量：数字输入框，v-model.number 自动把字符串转成数字 -->
  <!-- 不加 .number，拿到的是 "25" 字符串；加了，拿到的是 25 数字 -->
  <label>参数量 (M)</label>
  <input type="number" v-model.number="form.params" />

  <!-- 模型路径：自动 trim 首尾空格，防止用户误敲空格 -->
  <label>数据路径</label>
  <input type="text" v-model.trim="form.dataPath" placeholder="/data/imagenet" />

  <!-- 单选框：是否启用混合精度，v-model 绑布尔值 -->
  <label>
    <input type="checkbox" v-model="form.mixedPrecision" />
    启用混合精度
  </label>
</template>

<script setup>
import { reactive } from 'vue'

const form = reactive({
  name: '',
  framework: 'pytorch',
  remark: '',
  params: 0,            // number 类型
  dataPath: '',         // 已 trim
  mixedPrecision: false // 布尔
})
</script>
```

**实战片段：单选框组 + 复选框组**

```vue
<template>
  <!-- 单选框组：v-model 绑当前选中的 value -->
  <label>模型精度</label>
  <label><input type="radio" v-model="form.precision" value="fp32" /> FP32</label>
  <label><input type="radio" v-model="form.precision" value="fp16" /> FP16</label>
  <label><input type="radio" v-model="form.precision" value="bf16" /> BF16</label>

  <!-- 复选框组：v-model 绑一个数组，勾上哪个就把哪个 value 推进数组 -->
  <label>启用的优化器</label>
  <label><input type="checkbox" v-model="form.optimizers" value="adamw" /> AdamW</label>
  <label><input type="checkbox" v-model="form.optimizers" value="sgd" /> SGD</label>
  <label><input type="checkbox" v-model="form.optimizers" value="lamb" /> LAMB</label>
</template>

<script setup>
import { reactive } from 'vue'

const form = reactive({
  precision: 'fp32',           // 单选：字符串
  optimizers: ['adamw']        // 复选框组：数组，默认勾 AdamW
})
</script>
```

> **后端同学先对个坐标**：复选框组绑数组，就像你后端接收一个 `List<String> optimizers` 参数——前端勾几个，数组里就有几个元素，提交时直接 JSON 序列化发给后端，不用你手动拼。

**实战片段：程序化地清空 / 回填表单**

```vue
<script setup>
import { reactive } from 'vue'

const form = reactive({ name: '', framework: 'pytorch', remark: '' })

// 清空表单：因为是响应式对象，直接改字段，输入框立刻跟着空
function resetForm() {
  form.name = ''
  form.framework = 'pytorch'
  form.remark = ''
}

// 回填表单（比如点"编辑"时，把后端返回的模型数据塞进来）
function fillForm(record) {
  form.name = record.name
  form.framework = record.framework
  form.remark = record.remark || ''
}
</script>
```

**常见错误写法对比**

```vue
<!-- ❌ 错误：只绑了 :value，没有 @input，用户打字变量不会变 -->
<input :value="form.name" />

<!-- ✅ 正确：v-model 是 :value + @input 的合体 -->
<input v-model="form.name" />

<!-- ❌ 错误：手动监听 @input 再赋值，等于重复造 v-model 的轮子 -->
<input :value="form.name" @input="form.name = $event.target.value" />

<!-- ✅ 正确：v-model 一行搞定 -->
<input v-model="form.name" />
```

> **后端同学先对个坐标**：上面那段"手动监听 @input 再赋值"的代码，就相当于你在后端每个接口里都手写一遍 `String name = request.getParameter("name"); obj.setName(name);`——能跑，但没人愿意这么写。`v-model` 就是把这段重复代码抽成了语法糖。

**对照表：原生控件 + v-model 行为**

| 控件 | v-model 绑定的值 | 不加 v-model 时 |
|---|---|---|
| `<input type="text">` | 字符串 | 只读显示，打字不回写 |
| `<input type="number">` | 默认字符串，加 `.number` 才是数字 | 同上 |
| `<select>` | 选中 `<option>` 的 `value` | 选中态不联动 |
| `<textarea>` | 多行字符串 | 同上 |
| `<input type="checkbox">` | 单个布尔值；多个同 name 绑数组 | 勾选状态不联动 |
| `<input type="radio">` | 选中的那个 value | 互斥不联动 |

关键点：
- `reactive({...})` 把一个普通对象变成响应式对象，表单里所有字段放一起管。
- `v-model` 写在原生控件上，不需要你再写 `@input` 事件手动赋值。
- `v-model.number` 让数字输入框的值直接是数字而不是字符串，省掉 `parseFloat`。
- `v-model.trim` 自动去掉首尾空格，省掉每次提交前手动 `trim()`。

---

### 2. 表单校验（必填项 / 格式，纯 JS 逻辑）

#### 是什么

校验不需要任何库：提交前先检查数据，不合法就把错误信息存到一个对象里，模板里用 `v-if` 把红字提示出来。

#### 为什么需要前端校验

后端接口当然会再校验一遍，但前端先拦一道，体验好得多——用户输错了立刻看到红字，不用等点了"保存"、网络转圈、再弹一个"参数错误"。前端校验是"第一道快速反馈"，后端校验是"最后一道防线"，两者都要有，不能互相替代。

#### 什么时候用

只要表单有"必填"或"格式"要求，就要写校验。两类常见时机：
- **提交时整体校验**：点"保存"才一次性检查所有字段。
- **失焦时单项校验**：用户离开某个输入框（blur）就立刻检查那一个字段。

#### 常见误解

- 误解一：校验必须用库。不对，纯 JS 的 `if` 判断就够了，本单元先手写是为了理解校验到底在干什么。
- 误解二：校验写在模板里。不对，校验是逻辑，应该写在 `<script setup>` 里，模板只负责"把错误信息显示出来"。
- 误解三：前端校验过了后端就不用再校验。不对，前端校验能被绕过（直接 curl 接口），后端必须再验一遍。

> **后端同学先对个坐标**：这套写法和后端 Controller 里 `if (name == null) return "名称不能为空"` 是同一个思路，只是搬到了前端、且能实时反馈。你在后端写的参数校验（`@NotBlank`、`@Min`），在前端这里就是手写的 `if` 分支——等后面换成 Element Plus 的 `el-form`，它会变成一份声明式的 `rules` 配置，原理一模一样。

**基础写法：单字段校验 + 红字提示**

```vue
<template>
  <input v-model="form.name" placeholder="模型名称" />
  <!-- 有错误就红字提示，v-if 决定这条提示渲不渲染 -->
  <div v-if="errors.name" class="error">{{ errors.name }}</div>

  <button @click="submit">保存模型</button>
</template>

<script setup>
import { reactive } from 'vue'

const form = reactive({ name: '', framework: 'pytorch', remark: '' })
// 错误信息对象：字段名 -> 错误文案；为空字符串表示"没错误"
const errors = reactive({ name: '' })

function validate() {
  // 先清空旧错误
  errors.name = ''
  // 必填项检查
  if (!form.name.trim()) {
    errors.name = '模型名称不能为空'
    return false
  }
  // 格式检查：名称至少 3 个字符
  if (form.name.trim().length < 3) {
    errors.name = '模型名称至少 3 个字符'
    return false
  }
  return true // 校验通过
}

function submit() {
  if (!validate()) return // 校验不过，直接拦下
  console.log('提交的数据：', form) // 本单元先打印，后续联调单元再换成真接口
}
</script>

<style scoped>
.error { color: #f56c6c; font-size: 12px; margin-top: 4px; }
</style>
```

**进阶写法：多字段校验 + 校验时机分开**

```vue
<script setup>
import { reactive } from 'vue'

const form = reactive({
  name: '',
  framework: '',   // 不设默认值，强制用户选
  params: 0
})
const errors = reactive({ name: '', framework: '', params: '' })

// 只校验单个字段（用于 blur 失焦时实时提示）
function validateField(field) {
  if (field === 'name') {
    errors.name = ''
    if (!form.name.trim()) errors.name = '模型名称不能为空'
    else if (form.name.trim().length < 3) errors.name = '至少 3 个字符'
  }
  if (field === 'framework') {
    errors.framework = form.framework ? '' : '请选择训练框架'
  }
  if (field === 'params') {
    errors.params = (form.params > 0) ? '' : '参数量必须大于 0'
  }
}

// 提交时把所有字段都校验一遍
function validateAll() {
  validateField('name')
  validateField('framework')
  validateField('params')
  // 只要有任何一个字段有错，就返回 false
  return !errors.name && !errors.framework && !errors.params
}

function submit() {
  if (!validateAll()) return
  console.log('提交：', form)
}
</script>
```

模板里把 `validateField('name')` 绑到输入框的 `@blur` 上，就能做到"一离开输入框就立刻红字提示"。

**实战片段：正则校验路径格式**

```js
// 校验数据路径必须以 /data/ 开头
function validateDataPath() {
  errors.dataPath = ''
  const path = form.dataPath.trim()
  if (!path) {
    errors.dataPath = '数据路径不能为空'
    return
  }
  // 用正则判断是不是 / 开头的绝对路径
  if (!/^\//.test(path)) {
    errors.dataPath = '数据路径必须以 / 开头（绝对路径）'
  }
}
```

> **后端同学先对个坐标**：正则校验这一段和后端 `@Pattern(regexp=...)` 是完全对应的——你在 Java 里写正则，在前端 JS 里也写正则，语法几乎一样。

**实战片段：把校验规则抽成纯函数库**

```js
// src/utils/validators.js —— 本项目通用校验函数，任何表单都能复用
export function isRequired(v, label) {
  return !String(v ?? '').trim() ? `${label}不能为空` : ''
}
export function minLen(v, n, label) {
  return String(v).trim().length < n ? `${label}至少 ${n} 个字符` : ''
}
export function maxLen(v, n, label) {
  return String(v).trim().length > n ? `${label}不能超过 ${n} 个字符` : ''
}
export function isNumber(v, label) {
  return isNaN(Number(v)) ? `${label}必须是数字` : ''
}
```

```js
// 组件里这样用：把一串校验函数串起来，遇到第一个错误就停
import { isRequired, minLen } from '../utils/validators'

function validateName() {
  errors.name = ''
  let err = isRequired(form.name, '模型名称')
  if (!err) err = minLen(form.name, 3, '模型名称')
  errors.name = err || ''
  return !err
}
```

> **后端同学先对个坐标**：把校验函数抽成工具库，就像你后端把 `@NotBlank` / `@Email` 抽成自定义注解 `@MobilePhone`——任何 DTO 字段都能复用，不用每个接口重写一遍正则。

**常见错误写法对比**

```js
// ❌ 错误：用 == 判空，用户敲三个空格 "   " 会被判成"非空"
if (form.name == '') { errors.name = '不能为空' }

// ✅ 正确：先 trim 再判空
if (!form.name.trim()) { errors.name = '不能为空' }
```

```js
// ❌ 错误：提交时才校验，用户输错了不知道，点了按钮才一堆红字
function submit() { validate(); console.log(form) }

// ✅ 正确：blur 时单项即时校验 + submit 时整体兜底
<input @blur="validateField('name')" v-model="form.name" />
```

关键点：
- `trim()` 去掉首尾空格，防止用户只敲空格蒙混过关。
- 校验函数返回 `true / false`，提交时根据它决定要不要继续。
- 错误信息和表单数据一样是响应式的，一改，红字提示立刻出现/消失。
- "提交时整体校验"和"blur 时单项校验"可以共存：blur 给即时反馈，submit 做最终兜底。

---

### 3. 提前接触 Element Plus：手写一遍，再换组件库对比

#### 是什么

这是本课程"UI 组件库专题"的第一阶段——**提前接触**。先不着急问"为什么要用组件库"，我们做个对比实验：先手写一个带样式的输入框 + 按钮，数一数写了多少 CSS；然后换成 Element Plus 的 `el-input` / `el-button`，看看 CSS 少了多少。

#### 为什么要先手写再用库

直接用组件库，你只会觉得"它很好看"，但说不清它到底帮你省了什么。先手写一遍，你会踩一遍"focus 高亮怎么做、hover 变色怎么做、禁用态灰掉怎么做、错误态边框变红怎么做"的坑——然后再用 `el-input`，你才能真正理解"这一行标签背后封装了多少东西"。

#### 什么时候用组件库

从这个单元开始，整个项目都用 Element Plus。手写样式只在"对比实验"和"库没有的特殊控件"时才需要。

#### 常见误解

- 误解一：组件库就是一套 CSS 样式表。不对，它是带交互逻辑的组件——输入框不仅有样式，还有 clear 按钮、禁用态、错误态、字数统计等行为。
- 误解二：全量引入 Element Plus 会很慢。这是后话，本单元先跑起来，后面会讲按需引入。
- 误解三：用了组件库就不能再写 CSS 了。不对，组件库允许你通过 `class` / 内联样式覆盖局部样式，只是不用从零写。

> **后端同学先对个坐标**：手写 CSS ≈ 你在项目里每个 Controller 都手写一段相同的参数校验代码；`el-input` ≈ 团队封装好的一个 `@RestControllerAdvice` + 通用注解，别人调一行就搞定。组件库本质就是"前端世界里的公共 starter"。

**第一步：先手写（体会一下工作量）**

```vue
<template>
  <input v-model="form.name" class="my-input" placeholder="模型名称" />
  <button class="my-btn" @click="submit">保存</button>
</template>

<style scoped>
/* 一个"能看"的输入框要写这么多：边框、圆角、内边距、focus 高亮、字号…… */
.my-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-size: 14px;
  outline: none;
}
.my-input:focus { border-color: #409eff; } /* 聚焦时高亮边框 */
/* 再来个错误态：边框变红 */
.my-input.is-error { border-color: #f56c6c; }
/* 再来个禁用态：灰掉 */
.my-input:disabled { background: #f5f7fa; cursor: not-allowed; }

.my-btn {
  padding: 8px 16px;
  background: #409eff;
  color: #fff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
.my-btn:hover { background: #66b1ff; }       /* hover 变色 */
.my-btn:active { background: #337ecc; }       /* 按下变色 */
.my-btn:disabled { background: #a0cfff; cursor: not-allowed; } /* 禁用 */
</style>
```

**第二步：换成 Element Plus（CSS 几乎不用写了）**

先按官方文档装好 Element Plus（`npm install element-plus`，在入口 `main.js` 里 `app.use(ElementPlus)`），然后模板直接写：

```vue
<template>
  <!-- el-input：边框、圆角、focus 高亮、禁用态、错误态……全是库做好的 -->
  <el-input v-model="form.name" placeholder="模型名称" />
  <!-- el-button：primary 蓝色主题、hover 效果、loading 态，全是库做好的 -->
  <el-button type="primary" :loading="submitting" @click="submit">保存</el-button>
</template>

<script setup>
import { reactive, ref } from 'vue'

const form = reactive({ name: '' })
const submitting = ref(false) // 提交中：按钮自动进入 loading 转圈态

function submit() {
  submitting.value = true
  // 模拟一次保存
  setTimeout(() => { submitting.value = false }, 1500)
}
</script>
```

**第三步：el-input 的常用 props（实战片段）**

```vue
<template>
  <!-- 带图标前缀 -->
  <el-input v-model="form.name" placeholder="模型名称" prefix-icon="Search" />
  <!-- 可清空：右边多一个 × 按钮 -->
  <el-input v-model="form.name" clearable />
  <!-- 禁用态 -->
  <el-input v-model="form.name" disabled />
  <!-- 密码框：内容打码 -->
  <el-input v-model="form.password" type="password" show-password />
  <!-- 多行文本：type="textarea" + rows -->
  <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="备注" />
</template>
```

**第四步：el-button 的常用 type（实战片段）**

```vue
<template>
  <el-button type="primary">主要按钮</el-button>   <!-- 蓝色 -->
  <el-button type="success">成功按钮</el-button>  <!-- 绿色 -->
  <el-button type="warning">警告按钮</el-button>  <!-- 橙色 -->
  <el-button type="danger">危险按钮</el-button>   <!-- 红色 -->
  <el-button type="info">灰色按钮</el-button>     <!-- 灰色 -->
  <el-button plain>朴素按钮</el-button>           <!-- 淡背景 -->
  <el-button round>圆角按钮</el-button>           <!-- 大圆角 -->
  <el-button circle>圆形按钮</el-button>           <!-- 圆形图标钮 -->
</template>
```

**对照表：手写表单 vs Element Plus 表单**

| 维度 | 手写版本 | Element Plus 版本 |
|---|---|---|
| 输入框 CSS 行数 | ~15 行（边框/圆角/focus/禁用/错误态） | 0 行 |
| 按钮 hover / active / 禁用 | 手写 3 个伪类选择器 | 自动 |
| 错误态红字提示 | 自己写 `<div v-if>` + CSS | 表单内置（后续单元讲） |
| 按钮 loading 转圈 | 自己写 spinner | `:loading="bool"` 一行 |
| 可清空 × 按钮 | 自己加图标 + 点击事件 | `clearable` 一个属性 |
| 无障碍（键盘 tab / 读屏） | 自己考虑 | 库已做 |

**补充：el-select 替换原生下拉框**

```vue
<template>
  <!-- Element Plus 下拉：搜索、清空、禁用态全内置 -->
  <el-select v-model="form.framework" placeholder="请选择训练框架">
    <el-option label="PyTorch" value="pytorch" />
    <el-option label="TensorFlow" value="tensorflow" />
    <el-option label="MXNet" value="mxnet" />
  </el-select>
</template>
```

> **后端同学先对个坐标**：原生 `<select>` 和 `el-select` 的关系，就像你手写 `Map<String, String>` 做下拉选项 vs 后端团队封装的 `EnumDictService.getOptions('framework')`——数据结构一样，但 UI 体验、搜索、清空、禁用态都被库封装好了。

对比结论（本单元先记住这一句话）：
- 手写一个"能用、好看、状态齐全"的输入框，要写十几行 CSS，还要考虑 hover、focus、禁用、错误态。
- `el-input` 一行标签搞定，样式、交互、无障碍都封装在里面。
- 组件库 = 别人帮你写好、测好、维护好的一堆组件。后续单元我们会从原理上搞清楚它到底是什么。

---

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| reactive 对象后加新字段 | `form.xxx = '新字段'` 后界面没反应 | 一开始就把所有字段声明齐全，初始值给空字符串 / 0 / false |
| 数字输入框拿到字符串 | `typeof form.params` 是 `string`，`form.params > 100` 比较结果奇怪 | 加 `.number` 修饰符：`v-model.number="form.params"` |
| select 未选中时绑定值是 undefined | 没设默认值，`if (!form.framework)` 拦不住 | 给默认值（如 `'pytorch'`），或放一个 disabled 的"请选择"占位选项 |
| 校验时机不对 | 一上来给必填项绑 `@input`，用户刚敲一个字母就红字乱飞 | 必填项用 `trigger: 'blur'`，格式类用 `trigger: 'change'`，提交时再整体兜底 |
| form 里的 button 触发页面刷新 | 点按钮页面整个刷新，console 打印一闪而过 | 显式写 `type="button"`，或用 `@submit.prevent` |
| Element Plus 全量引入 | 首屏加载变慢，打包 JS 几 MB | 开发阶段先全量引入跑通，Day10 再切 `unplugin-vue-components` 按需引入 |
| `.trim` 提交时还有空格 | 后端反馈名称字段仍有前导空格 | 程序化赋值不走 `.trim`，提交前再统一 `trim()` 兜底 |
| 复选框绑了字符串 | 初始值 `'false'`（字符串）时勾选框一上来就是勾选 | 复选框必须绑真正的布尔值 `true / false` |
| option value 是数字时绑成字符串 | 选中后 `form.size` 是字符串 `"1"` 而不是数字 `1` | 数字 / 对象的 option value 前面必须加冒号 `:`（`<option :value="1">`） |

### 坑 1：reactive 对象后加新字段，界面不更新

**现象**：后端同学习惯先写 `const form = reactive({})`，然后在某个函数里 `form.xxx = '新字段'`，以为界面会自动出现这个字段。结果——界面没反应。

**为什么**：Vue 3 的 `reactive` 用 Proxy 实现，对"初始化时就存在的字段"是响应式的；虽然 Vue 3 比 Vue 2 改进很多（新增属性也能响应），但**一开始就把所有字段声明齐全**是最稳妥、最不易踩坑的写法。

**正确做法**：一开始就把表单所有字段都列出来，哪怕初始值是空字符串 / 0 / false。

```js
// ✅ 正确：一开始就声明全字段
const form = reactive({
  name: '',
  framework: 'pytorch',
  params: 0,
  dataPath: '',
  mixedPrecision: false
})

// ❌ 容易出问题：后面才补字段
// const form = reactive({})
// function init() { form.name = 'xxx' }
```

### 坑 2：数字输入框拿到的是字符串而不是数字

**现象**：用户输入 `25`，你打印 `typeof form.params` 发现是 `string`，后面做 `form.params > 100` 比较时出现奇怪结果。

**为什么**：原生 `<input>` 哪怕写了 `type="number"`，`v-model` 默认绑的仍然是字符串。

**正确做法**：加 `.number` 修饰符。

```vue
<input type="number" v-model.number="form.params" />
<!-- 之后 form.params 就是 number 类型，form.params > 100 正常工作 -->
```

### 坑 3：select 没选任何选项时，绑定值是 undefined

**现象**：你写了 `<select v-model="form.framework">`，校验时 `if (!form.framework)` 却没拦住，因为默认值是 `'pytorch'` 就没事；但如果没设默认值，用户一进来看到的是空选项，提交时 `form.framework` 是 `undefined`。

**为什么**：下拉框的"未选中态"对应 `undefined`，空字符串 `''` 是另一种值。

**正确做法**：要么给一个默认值（如 `framework: 'pytorch'`），要么在最前面放一个 disabled 的占位选项"请选择"。

```vue
<select v-model="form.framework">
  <option value="" disabled>-- 请选择 --</option>
  <option value="pytorch">PyTorch</option>
</select>
```

### 坑 4：校验时机——提交时才校验 vs 实时 blur 校验

**现象**：后端同学一上来就给每个字段绑 `@input="validateField"`，结果用户刚敲一个字母就红字乱飞，体验很差。

**为什么**：实时校验适合"格式类"（邮箱、手机号），但不适合"必填项"——用户还没输完就报错。

**正确做法**：必填项用 `trigger: 'blur'`（离开输入框才校验），格式类用 `trigger: 'change'`；提交时再整体兜底一次。

```vue
<input v-model="form.name" @blur="validateField('name')" />
```

### 坑 5：form 里的 button 不点也会触发页面刷新

**现象**：你在 `<form>` 标签里放了个 `<button @click="submit">`，点下去表单确实提交了，但页面整个刷新了一下，控制台打印的东西一闪而过。

**为什么**：HTML 原生 `<button>` 在 `<form>` 里默认 `type="submit"`，会触发表单的原生提交行为（页面跳转）。Vue 拦不住这种浏览器默认行为。

**正确做法**：显式写 `type="button"`，或者在 submit 函数里 `event.preventDefault()`。

```vue
<form @submit.prevent="submit">
  <input v-model="form.name" />
  <button type="button" @click="submit">保存</button>
</form>
```

### 坑 6：Element Plus 全量引入导致打包体积暴涨

**现象**：`npm install element-plus` 之后，项目一启动首屏加载明显变慢，后面打包时看到 JS 文件几 MB。

**为什么**：默认 `app.use(ElementPlus)` 是把所有组件都注册上——哪怕你只用了 `el-input` 和 `el-button`，库的几百个组件代码全被打进了 bundle。

**正确做法**：开发阶段先全量引入跑通没问题；到了打包部署单元（Day10）再切按需引入（`unplugin-vue-components` 自动按需注册），本单元先知道有这回事即可。

```js
// 本单元：全量引入，先跑通
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
app.use(ElementPlus)
```

### 坑 7：v-model 加了 `.trim` 但提交时还是有空格

**现象**：你写了 `v-model.trim="form.name"`，但后端反馈说名称字段里还是有前导空格。

**为什么**：`.trim` 只在用户**输入时**去除首尾空格；如果这个字段是通过 JS 代码 `form.name = '  abc  '` 程序化赋值的，`.trim` 不会生效。

**正确做法**：提交前再统一 `trim()` 一遍作为兜底，不要只依赖修饰符。

```js
function submit() {
  const payload = { ...form, name: form.name.trim() }
  console.log('提交：', payload)
}
```

### 坑 8：复选框 v-model 绑了字符串而不是布尔值

**现象**：你写了 `<input type="checkbox" v-model="form.enabled" />`，初始值给了 `'false'`（字符串），结果勾选框一上来就是勾选状态。

**为什么**：复选框的 v-model 认布尔值。字符串 `'false'` 在 JS 里是 truthy，所以被当成"勾选"。

**正确做法**：复选框必须绑真正的布尔值 `true / false`，不要绑字符串。

```js
// ✅ 正确
const form = reactive({ enabled: false })
// ❌ 错误：'false' 是字符串，被当成 true
// const form = reactive({ enabled: 'false' })
```

### 坑 9：select 的 option value 是数字时，v-model 绑的是字符串

**现象**：下拉框里写 `<option :value="1">小</option>`，结果选中后 `form.size` 是字符串 `"1"` 而不是数字 `1`。

**为什么**：`<option value="1">`（不带冒号）传的是字符串；只有 `<option :value="1">`（带冒号）才是数字。

**正确做法**：option 的 value 如果是数字 / 对象，前面必须加冒号 `:` 绑数据。

```vue
<!-- ✅ 正确：:value 是数字 -->
<option :value="1">小</option>
<option :value="2">中</option>
<option :value="3">大</option>

<!-- ❌ 错误：value 是字符串 "1" -->
<!-- <option value="1">小</option> -->
```

---

## 随堂练习

### 基础练习

1. 在表单里再加一个"参数量"输入框（`type="number"`），并用 `v-model.number` 绑成数字类型。
2. 给"训练框架"下拉框加一个必填校验：没选时提示"请选择训练框架"。
3. 把上面"手写输入框"和"el-input"两个版本都跑一遍，数一数手写版写了多少行 CSS、组件库版写了多少行。
4. 加一个"数据路径"文本框，用 `v-model.trim` 绑定，提交前 `console.log` 看首尾空格是不是被自动去掉了。
5. 加一个"是否启用混合精度"复选框，v-model 绑布尔值 `form.mixedPrecision`。

### 进阶练习

6. 给"模型名称"加一个"长度计数"：实时显示"已输入 N / 建议 2–30 字符"，长度超限时输入框下方红字提示。
7. 把校验函数 `validate()` 改造成"返回一个错误对象"的形式，而不是直接改 `errors`——这样调用方可以决定怎么用这份错误（红字提示 / 滚动定位 / 提交后端再校验）。
8. 做一个"重置"按钮，点一下把表单所有字段恢复成初始值（提示：初始值存成一个常量对象，重置时遍历赋值）。
9. 加一个"训练 epoch"数字输入框，限制最小值 1、最大值 100，用户输入超出范围时红字提示"epoch 必须在 1–100 之间"。
10. 把"手写按钮"和"el-button"做一个对照切换开关：一个 checkbox 勾选后表单从手写版切到 Element Plus 版，体验两种写法。

---

## 挑战题

### 挑战 1：必填项红色提示 + 提交失败定位首错字段

**题干**：不只名称，把表单里所有必填字段都加上错误提示，并且提交失败时自动滚动/高亮到第一个出错的字段。

**提示**：
- 给每个表单项包一个 `<div ref="xxxItem">`，保存这些 ref 到一个数组里。
- 校验失败时，遍历 `errors` 找到第一个非空的字段名，通过 `$el.scrollIntoView()` 把它滚到可视区。
- 同时给那个字段的输入框加一个红色边框 class。

**参考思路**：维护一个 `firstErrorField` 变量，`validateAll()` 时一旦发现某个字段有错就把它记下来并 break；提交失败后用 `document.querySelector` 或模板 ref 找到对应 DOM 节点，调 `scrollIntoView({ behavior: 'smooth', block: 'center' })`。高亮样式可以在错误信息元素旁边加个 `class="error"`，配合 CSS 的 `outline` 或 `border`。

### 挑战 2：校验规则抽成可复用数组

**题干**：现在的校验逻辑是硬编码在 `if` 里的。把它改造成"字段 → 规则列表"的配置数组形式，方便以后新增字段时只加配置、不改逻辑。

**提示**：
- 设计一个规则对象结构，比如 `{ field: 'name', required: true, min: 3, message: '...' }`。
- 写一个通用的 `runRules(form, rules)` 函数，遍历规则列表，对每个字段跑校验，返回错误对象。
- 这样以后加字段，只要在 `rules` 数组里多推一条配置即可。

**参考思路**：规则数组形如 `const rules = [{ field: 'name', label: '模型名称', required: true, min: 3, max: 30 }, { field: 'framework', label: '训练框架', required: true }]`。`runRules` 内部对每条规则取 `form[rule.field]`，按 required / min / max 依次判断，命中就往 errors 里塞 `rule.label + ' xxx'`。这其实就是 Element Plus `el-form` 的 `rules` 属性背后的设计思路——你手写一遍，以后用库时会秒懂。

### 挑战 3：表单"脏检查"——未保存离开提示

**题干**：用户填了一半表单，不小心点了侧边菜单切走，内容全丢。做一个脏检查：表单数据和初始值不一样时，切换路由前弹确认框"有未保存的修改，确定离开吗？"。

**提示**：
- 用一个 `initialForm` 常量保存表单初始值。
- 写一个 `isDirty` computed：逐字段比较 `form` 和 `initialForm`，任一不同就返回 true。
- 真正的路由守卫在后续路由单元会讲，本单元先用一个"离开页面按钮"模拟：点击离开时如果 `isDirty.value` 就 `confirm()` 一下。

**参考思路**：`JSON.stringify(form) !== JSON.stringify(initialForm)` 是最省事的浅比较；严谨一点就逐字段比。`window.confirm('有未保存的修改，确定离开吗？')` 返回 true 才继续跳转。

---

## 验收点

- [ ] 表单包含 `input`（模型名称）、`select`（训练框架）、`textarea`（备注）三类控件，且都用 `v-model` 与数据双向绑定。
- [ ] 必填校验生效：名称为空或少于 3 个字符时，点保存会被拦下，并显示红色错误提示。
- [ ] 校验通过后，`console.log` 能打印出完整的表单数据（名称/框架/备注都在里面）。
- [ ] 跑通过"手写输入框"和"el-input"两个版本，能说清两者的样式差异。
- [ ] 数字参数量输入框使用了 `v-model.number`，`typeof` 打印确认是数字类型。
- [ ] 表单里的按钮显式声明了 `type="button"`（或用了 `@submit.prevent`），点击不再触发整页刷新。
- [ ] 至少实现了一个"blur 失焦即时校验"的字段，离开输入框立刻看到红字。
- [ ] 复选框"混合精度"绑定的是真正的布尔值，勾选状态和数据同步正确。
- [ ] 能口头讲清：手写表单 vs Element Plus 表单在 CSS 行数、交互状态、无障碍三方面的差异。
- [ ] 项目能 `npm run dev` 启动，表单页面在浏览器里正常打开。

---

## 本日指令 / API 速查

| 写法 | 作用 |
|---|---|
| `<input v-model="x" />` | 单行输入框与变量双向绑定 |
| `<select v-model="x"><option value="a">A</option></select>` | 下拉选择，绑定的是 option 的 value |
| `<textarea v-model="x" rows="3"></textarea>` | 多行文本输入 |
| `<input type="checkbox" v-model="flag" />` | 复选框，绑布尔值 |
| `<input type="radio" v-model="x" value="a" />` | 单选框组，绑选中项的 value |
| `v-model.number` | 自动把输入转成数字 |
| `v-model.trim` | 自动去掉首尾空格 |
| `reactive({...})` | 把普通对象变成响应式对象（装表单数据很顺手） |
| `<el-input v-model="x" />` | Element Plus 输入框（样式/交互库已封装） |
| `<el-input v-model="x" clearable />` | 带清空按钮的输入框 |
| `<el-input v-model="x" type="textarea" :rows="3" />` | 多行文本输入 |
| `<el-button type="primary" :loading="bool" @click="fn">` | Element Plus 主色按钮，带 loading 态 |
| `<el-button type="success/warning/danger/info">` | 其他主题色按钮 |
| `v-if="errors.name"` | 条件渲染错误提示（有错才显示） |
| `@blur="validateField('name')"` | 失焦时触发单项校验 |
| `@submit.prevent="submit"` | 阻止表单原生提交，改用 Vue 函数 |
| `<button type="button">` | 显式声明按钮类型，避免在 form 里默认 submit |
| `form.name.trim()` | 去掉首尾空格后再判空 |
| `/^\//.test(path)` | 正则判断是否以 / 开头 |
| `el.scrollIntoView()` | 把某个 DOM 节点平滑滚动到可视区 |
| `JSON.stringify(a) !== JSON.stringify(b)` | 浅比较两个对象是否相等（脏检查） |
| `window.confirm('...')` | 浏览器原生确认弹窗 |

---

## 今日配套检查点工程

- 代码目录：`day6/代码/`
- 启动方式：进入该目录后执行 `npm install && npm run dev`
- 该工程实现了本单元全部教学点：一个可填写、可校验、能拿到数据的新建模型表单，并内含"手写样式 vs Element Plus"的对比演示。
- 验证步骤：启动后浏览器打开表单页，依次测试"空名称提交（应拦）"、"少于 3 字符提交（应拦）"、"正常填写提交（应 console.log 出完整数据）"。
