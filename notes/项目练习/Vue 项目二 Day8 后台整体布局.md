---
title: "Vue 项目二 Day8 后台整体布局"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 8 · 后台整体布局（嵌套路由 + Element Plus 容器 / 菜单）

> 项目二 · AI 模型实验管理平台 · Day8（第 3 单元）
> 配套工程：`day8/代码` · `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day8/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元把散落在单页上的卡片和表单，装进一个能点菜单切页面的真实管理后台：左边侧边菜单常驻，右边顶栏 + 内容区跟着菜单切换，并从原理上说清嵌套路由与 Element Plus 布局组件。

| 前端 | 后端类比 |
|---|---|
| 整体后台框架（侧边菜单 + 顶栏 + 内容区） | 用 Admin 模板（如 ruoyi-vue）搭出来的那种管理系统框架 |
| 嵌套路由（父路由里套子路由） | 分组路由 + 中间件布局：`@RequestMapping("/admin")` 类下面挂一堆 `@GetMapping("/models")`，类级别的拦截器 / 布局 / 权限共用 |
| `el-menu` 加 `router` 属性 | Thymeleaf 的 `<a th:href="@{/admin/models}">`——点哪个跳哪个，只是自带当前项高亮 |
| `el-container` / `el-aside` / `el-main` | Thymeleaf 布局 `<div class="container"><aside/><main/></div>`——壳子固定，库帮你把 flex、padding、高度调好 |
| `el-sub-menu` 菜单分组 | ruoyi 那种后台菜单树：一级菜单点开二级菜单 |
| `el-table` 的 `scope.row` | JSP 里 `<c:forEach items="${list}" var="item">` 的 `item`——每行数据都能拿到 |
| `el-form` 的 `rules` 配置 | DTO 字段上写 `@NotBlank @Size(min=3)`——声明式约束，框架自动跑校验并返回错误 |
| 前端分页切片 | SQL 的 `LIMIT ? OFFSET ?`——后端是数据库切好一页，前端是一次拿全量、浏览器自己切 |
| `el-dialog` 的 `v-model` | `if (showModal) { ... }`——把"显示 / 隐藏"从手写判断做成了声明式 |

---

> 项目二第 3 单元。之前我们都是在单页上做卡片和表单，本单元要把它们装进一个真正的"管理后台"里：左边一条常驻的侧边菜单，右边顶栏 + 内容区，点菜单切换不同页面，但侧边栏不动。
> 这就是本课程"UI 组件库专题"的第三阶段——**系统应用**：前面两个单元我们先手写、再讲原理，本单元正式用 Element Plus 把一个真实后台搭出来。后端同学可以把它类比成：以前用 Admin 模板（如 ruoyi-vue）搭出来的那种管理系统框架。

---

## 今日目标

- 会用**嵌套路由**实现"侧边栏常驻、内容区切换"：父路由里再嵌子路由，内容区放一个 `<router-view>`。
- 会用 Element Plus 的 `el-container` / `el-aside` / `el-header` / `el-main` 搭出后台整体布局。
- 会用 `el-menu` 做侧边导航、`el-table` 展示模型列表、`el-form` 做录入表单。
- 理解默认路由 `redirect` 的写法，以及菜单高亮和路由联动的原理。

---

## 核心知识点

### 1. 嵌套路由：侧边栏常驻，内容区切换

#### 是什么

普通路由是"一个地址对应一整页"。但后台布局里，侧边栏和顶栏是所有页面共用的，只有中间内容区在换。解决办法：定义一个**父路由**，它的组件就是"侧边栏 + 顶栏 + 一个空的 `<router-view>`"；再给它配几个**子路由**，每个子路由对应一个内容页，自动渲染进父路由的 `<router-view>` 里。

#### 为什么需要它

如果不用嵌套路由，每个页面都得自己复制一遍"侧边栏 + 顶栏"的 HTML——10 个页面就复制 10 遍，改一处样式要改 10 个文件。嵌套路由把"公共壳"抽成一个父组件，子路由只填中间那块。

#### 什么时候用

只要是"多页面共享同一个布局壳"的场景，就用嵌套路由。后台管理系统、带 Tab 的 App、带侧边导航的文档站，都是这个模式。

#### 常见误解

- 误解一：子路由的 `path` 要以 `/` 开头。不对，子路由 path 是相对路径，不能以 `/` 开头，否则会变成根路径。
- 误解二：父路由里要有多个 `<router-view>`。不对，普通嵌套路由只要一个 `<router-view>`；命名视图才需要多个。
- 误解三：进父路由但没匹配到子路由时白屏。不对，要给父路由配一个 `redirect` 或一个默认子路由。

> **后端同学先对个坐标**：嵌套路由 ≈ 后端的"分组路由 + 中间件布局"——一组 URL 共用同一个 layout 壳，每个 URL 只换中间那部分。就像你 Spring Boot 里 `@RequestMapping("/admin")` 类下面挂一堆 `@GetMapping("/models")`，类级别的拦截器、布局、权限校验共用，方法级别只处理具体业务。

**基础写法：父路由 + 子路由**

```js
// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import AdminLayout from '../views/AdminLayout.vue'   // 父级布局（侧边栏+顶栏）
import ModelList from '../views/ModelList.vue'       // 子页：模型列表
import ModelCreate from '../views/ModelCreate.vue'   // 子页：新建模型
import TaskList from '../views/TaskList.vue'         // 子页：任务列表

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/admin',
      component: AdminLayout,        // 父路由：只渲染一次布局壳
      children: [                     // 子路由：path 会拼成 /admin/models
        { path: 'models', component: ModelList },
        { path: 'create', component: ModelCreate },
        { path: 'tasks', component: TaskList }
      ]
    }
  ]
})
```

```vue
<!-- AdminLayout.vue（父布局组件） -->
<template>
  <el-container style="height: 100vh">
    <el-aside width="200px">
      <!-- 侧边菜单：这里是常驻的，切内容页它不动 -->
      <el-menu>
        <el-menu-item index="/admin/models">模型管理</el-menu-item>
        <el-menu-item index="/admin/create">新建模型</el-menu-item>
        <el-menu-item index="/admin/tasks">训练任务</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header>顶栏（平台名称 / 当前用户）</el-header>
      <!-- 关键：子路由的内容渲染到这个坑位里 -->
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>
```

**进阶写法：默认子路由 + redirect**

```js
const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/admin',
      component: AdminLayout,
      // 访问 /admin 时，自动重定向到 /admin/models
      redirect: '/admin/models',
      children: [
        { path: 'models', component: ModelList },
        { path: 'create', component: ModelCreate },
        { path: 'tasks', component: TaskList }
      ]
    },
    // 根路径也重定向到后台首页
    { path: '/', redirect: '/admin/models' }
  ]
})
```

**实战片段：菜单点击跳转（router 模式）**

```vue
<!-- el-menu 开启 router 模式：点菜单项自动跳转 index 对应的路径 -->
<el-menu router :default-active="$route.path">
  <el-menu-item index="/admin/models">模型管理</el-menu-item>
  <el-menu-item index="/admin/create">新建模型</el-menu-item>
  <el-menu-item index="/admin/tasks">训练任务</el-menu-item>
</el-menu>
```

> **后端同学先对个坐标**：`el-menu` 加 `router` 属性后，就变成一个"带高亮的路由链接列表"——点哪个就跳哪个，和你后端写 `<a th:href="@{/admin/models}">` 一样，只是自带高亮当前项。

**常见错误写法对比**

```js
// ❌ 错误：子路由 path 前面加了 /，会变成根路径 /models 而不是 /admin/models
children: [
  { path: '/models', component: ModelList }
]

// ✅ 正确：子路由 path 是相对路径，不带 /
children: [
  { path: 'models', component: ModelList }
]
```

```js
// ❌ 错误：父路由没配 redirect，访问 /admin 时内容区空白
{ path: '/admin', component: AdminLayout, children: [...] }

// ✅ 正确：加 redirect，访问 /admin 自动跳到 /admin/models
{ path: '/admin', component: AdminLayout, redirect: '/admin/models', children: [...] }
```

**对照表：嵌套路由 path 写法**

| 写法 | 实际访问路径 | 说明 |
|---|---|---|
| 父 `path: '/admin'` + 子 `path: 'models'` | `/admin/models` | ✅ 正确（推荐） |
| 父 `path: '/admin'` + 子 `path: '/models'` | `/models` | ❌ 错，变成根路径 |
| 父 `redirect: '/admin/models'` | 访问 `/admin` 自动跳 | ✅ 默认页 |
| 父 `path: '/admin/'`（带尾斜杠） | 容易和子路径拼错 | ❌ 不推荐 |

关键点：
- 子路由的 `path` 前面**不要写 `/`**（写成 `'models'` 而不是 `'/models'`），它会自动拼到父路由后面。
- 父组件里只要有一个 `<router-view>`，当前匹配到哪个子路由，那里就显示哪个子页面，侧边栏不重渲染。
- `redirect` 让用户访问父路径时自动落到第一个子页面，避免内容区空白。

---

### 2. Element Plus 常用组件：布局 / 菜单 / 表格 / 表单

后台最常用的四个组件，本单元一次过一遍。

#### 布局容器

**是什么**：`el-container`（整体）、`el-aside`（侧边）、`el-header`（顶栏）、`el-main`（主内容区）。这四个是后台布局的"四块板"。

**为什么用它**：自己写 flex 布局也能拼出后台，但 `el-container` 自带方向判断——里面有 `el-aside` 就横向排，没有就纵向排，省掉手写 flex-direction。

> **后端同学先对个坐标**：这就像你后端用 Thymeleaf 布局 `<div class="container"><aside/><main/></div>`——壳子是固定的，Element Plus 帮你把 flex、padding、高度都调好了。

```vue
<template>
  <!-- 整体高度占满一屏 -->
  <el-container style="height: 100vh">
    <!-- 左侧边栏，固定宽 200px -->
    <el-aside width="200px" style="background:#545c64">
      侧边菜单放这里
    </el-aside>
    <el-container>
      <!-- 顶栏 -->
      <el-header style="background:#fff; border-bottom:1px solid #eee">
        顶栏
      </el-header>
      <!-- 主内容区：滚动条在这里 -->
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>
```

#### el-menu 侧边菜单

**是什么**：侧边导航菜单，`index` 标识每个菜单项，配合路由跳转即可。

**什么时候用 router 模式**：菜单就是导航，直接 `router` 属性让菜单项变成路由链接，不用手写 `@click` 跳转。

```vue
<template>
  <!-- router 模式：点菜单自动跳 index 对应的路径 -->
  <!-- :default-active 高亮当前路由对应的菜单项 -->
  <el-menu
    router
    :default-active="$route.path"
    background-color="#545c64"
    text-color="#fff"
    active-text-color="#ffd04b"
  >
    <el-menu-item index="/admin/models">
      <el-icon><Box /></el-icon>
      <span>模型管理</span>
    </el-menu-item>
    <el-menu-item index="/admin/create">
      <el-icon><Plus /></el-icon>
      <span>新建模型</span>
    </el-menu-item>
    <el-menu-item index="/admin/tasks">
      <el-icon><List /></el-icon>
      <span>训练任务</span>
    </el-menu-item>
  </el-menu>
</template>
```

**进阶写法：分组子菜单（手风琴）**

```vue
<el-menu router :default-active="$route.path">
  <!-- el-sub-menu：可展开的分组 -->
  <el-sub-menu index="/model-group">
    <template #title>
      <el-icon><Box /></el-icon>
      <span>模型管理</span>
    </template>
    <el-menu-item index="/admin/models">模型列表</el-menu-item>
    <el-menu-item index="/admin/create">新建模型</el-menu-item>
  </el-sub-menu>

  <el-sub-menu index="/task-group">
    <template #title>
      <el-icon><List /></el-icon>
      <span>训练任务</span>
    </template>
    <el-menu-item index="/admin/tasks">任务列表</el-menu-item>
    <el-menu-item index="/admin/tasks/running">进行中</el-menu-item>
  </el-sub-menu>
</el-menu>
```

> **后端同学先对个坐标**：`el-sub-menu` 分组就像你后台菜单里的"一级菜单 / 二级菜单"——点一级展开二级，和 ruoyi 那种后台菜单树一模一样。

#### el-table 表格

**是什么**：把模型列表用表格展示出来，`data` 传数组，`el-table-column` 定义每一列显示哪个字段。

```vue
<template>
  <el-table :data="models" border stripe>
    <!-- prop 对应数据对象里的字段名，label 是表头文字 -->
    <el-table-column prop="name" label="模型名称" />
    <el-table-column prop="framework" label="训练框架" />
    <el-table-column prop="params" label="参数量(M)" />
    <el-table-column label="操作">
      <!-- 自定义列：这一格想放按钮，就直接在列里写 -->
      <template #default="scope">
        <el-button size="small" @click="edit(scope.row)">编辑</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { ref } from 'vue'

const models = ref([
  { id: 1, name: 'resnet50', framework: 'pytorch', params: 25 },
  { id: 2, name: 'bert-base', framework: 'tensorflow', params: 110 }
])

function edit(row) {
  console.log('编辑：', row) // row 就是当前行的完整数据对象
}
</script>
```

**进阶写法：带排序 / 固定列 / 空状态**

```vue
<el-table
  :data="models"
  border
  stripe
  empty-text="暂无模型数据，请先新建"
>
  <!-- 可排序列 -->
  <el-table-column prop="name" label="模型名称" sortable />
  <!-- 数字列右对齐 -->
  <el-table-column prop="params" label="参数量(M)" sortable align="right" />
  <!-- 固定在右侧的操作列 -->
  <el-table-column label="操作" fixed="right" width="150">
    <template #default="scope">
      <el-button size="small" @click="edit(scope.row)">编辑</el-button>
      <el-button size="small" type="danger" @click="remove(scope.row)">删除</el-button>
    </template>
  </el-table-column>
</el-table>
```

**实战片段：状态列用 el-tag 着色**

```vue
<el-table-column label="状态">
  <template #default="scope">
    <el-tag :type="statusTagType(scope.row.status)">
      {{ scope.row.status }}
    </el-tag>
  </template>
</el-table-column>

<script setup>
// 根据状态返回 Element Plus 的 tag 类型
function statusTagType(status) {
  const map = { pending: 'info', running: 'primary', done: 'success', failed: 'danger' }
  return map[status] || 'info'
}
</script>
```

> **后端同学先对个坐标**：`el-table` 的 `scope.row` 就像你后端 JSP 里 `<c:forEach items="${list}" var="item">` 的 `item`——每行数据都能拿到，你想在这一格放按钮、放标签、放进度条都行。

**常见错误写法对比**

```vue
<!-- ❌ 错误：自定义列里忘了写 <template #default="scope"> -->
<el-table-column label="操作">
  <el-button @click="edit(scope.row)">编辑</el-button>
  <!-- scope.row 拿不到，因为没包在模板里 -->
</el-table-column>

<!-- ✅ 正确：用插槽包起来，scope.row 才可用 -->
<el-table-column label="操作">
  <template #default="scope">
    <el-button @click="edit(scope.row)">编辑</el-button>
  </template>
</el-table-column>
```

#### el-form 表单

**是什么**：之前我们用原生 input + JS 校验搭过表单，现在换成组件库版本，校验规则可以声明式地写在 `rules` 里。

```vue
<template>
  <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
    <el-form-item label="模型名称" prop="name">
      <el-input v-model="form.name" />
    </el-form-item>
    <el-form-item label="训练框架" prop="framework">
      <el-select v-model="form.framework">
        <el-option label="PyTorch" value="pytorch" />
        <el-option label="TensorFlow" value="tensorflow" />
      </el-select>
    </el-form-item>
    <el-form-item>
      <el-button type="primary" @click="submit">保存</el-button>
    </el-form-item>
  </el-form>
</template>

<script setup>
import { reactive, ref } from 'vue'

const formRef = ref(null)
const form = reactive({ name: '', framework: 'pytorch' })

// 声明式校验规则：必填、最少 3 个字符，出错时自动在表单项下方红字提示
const rules = {
  name: [
    { required: true, message: '模型名称不能为空', trigger: 'blur' },
    { min: 3, message: '至少 3 个字符', trigger: 'blur' }
  ]
}

function submit() {
  // 调用组件内置的校验方法，校验通过才继续
  formRef.value.validate((valid) => {
    if (valid) console.log('提交：', form)
  })
}
</script>
```

**实战片段：el-form 重置 + 部分校验**

```js
function resetForm() {
  // 一行搞定：重置表单数据 + 清除校验红字
  formRef.value.resetFields()
}

function validateNameOnly() {
  // 只校验 name 这一个字段
  formRef.value.validateField('name', (errMsg) => {
    if (errMsg) console.log('名称有错：', errMsg)
  })
}
```

**进阶写法：el-form 行内布局 + 禁用态**

```vue
<template>
  <!-- label-position="top"：label 放上面，适合窄表单 -->
  <el-form :model="form" label-position="top" style="max-width: 400px">
    <el-form-item label="模型名称" prop="name">
      <el-input v-model="form.name" placeholder="请输入" />
    </el-form-item>
    <el-form-item label="训练框架" prop="framework">
      <el-select v-model="form.framework" disabled>  <!-- 禁用态 -->
        <el-option label="PyTorch" value="pytorch" />
      </el-select>
    </el-form-item>
  </el-form>
</template>
```

> **后端同学先对个坐标**：`el-form` 的 `rules` 配置就像你后端在 DTO 字段上写 `@NotBlank @Size(min=3)`——声明式地声明"这个字段该满足什么约束"，框架自动帮你跑校验、返回错误。之前手写的 `if (errors.name)` 那一套，被库封装成了配置。

关键点：之前手写的校验逻辑，在 `el-form` 里变成了一份 `rules` 声明 + 一句 `validate()` 调用——这就是组件库把"通用模式"封装好后的样子。

---

### 3. el-pagination 分页（实战引入）

#### 是什么

表格数据多了不能一页全显示，要分页。`el-pagination` 组件把分页器做好了：总数、每页条数、当前页码、上一页/下一页。

```vue
<template>
  <el-table :data="pagedModels" border>
    <el-table-column prop="name" label="模型名称" />
    <el-table-column prop="framework" label="训练框架" />
  </el-table>

  <!-- 分页器 -->
  <el-pagination
    v-model:current-page="page"
    v-model:page-size="pageSize"
    :total="models.length"
    layout="total, sizes, prev, pager, next"
    :page-sizes="[5, 10, 20]"
    style="margin-top: 16px; justify-content: flex-end"
  />
</template>

<script setup>
import { ref, computed } from 'vue'

const models = ref([/* 一大堆模型数据 */])
const page = ref(1)
const pageSize = ref(5)

// 用 computed 切片：当前页显示哪几条
const pagedModels = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return models.value.slice(start, start + pageSize.value)
})
</script>
```

> **后端同学先对个坐标**：前端分页切片 ≈ 你后端 SQL 里 `LIMIT ? OFFSET ?`——后端分页是数据库切好了返回一页；前端分页是一次拿全部数据，浏览器自己切。数据量小用前端分页，数据量大要走后端分页（后续联调单元再讲）。

---

### 4. el-dialog 弹窗（后台常用补充）

后台里"点编辑弹出表单"是标配，本单元顺便过一下 `el-dialog`。

```vue
<template>
  <el-button @click="dialogVisible = true">编辑模型</el-button>

  <!-- v-model 控制显隐 -->
  <el-dialog v-model="dialogVisible" title="编辑模型" width="500px">
    <el-form :model="form" label-width="80px">
      <el-form-item label="模型名称">
        <el-input v-model="form.name" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="onSave">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { reactive, ref } from 'vue'
const dialogVisible = ref(false)
const form = reactive({ name: '' })

function onSave() {
  // 保存逻辑（后续联调单元换成真接口）
  dialogVisible.value = false
}
</script>
```

> **后端同学先对个坐标**：`el-dialog` 的 `v-model` 就是控制显隐的布尔值——和你后端写 `if (showModal) { ... }` 一个思路，只是 Vue 帮你把"显示/隐藏"做成了声明式。

---

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| 坑 1：嵌套路由 children 的 path 带开头斜杠 | 访问 `/admin/models` 不渲染，访问 `/models` 反而渲染了 | 子路由 path 一律不加开头斜杠 |
| 坑 2：访问父路由 `/admin` 时内容区空白 | 侧边栏和顶栏都在，中间内容区是空的 | 给父路由加 `redirect: '/admin/models'` |
| 坑 3：el-menu 点了菜单不跳转 / 高亮不跟着走 | 菜单项点了没反应，刷新后高亮的还是旧菜单 | `el-menu` 加 `router`，高亮用 `:default-active="$route.path"` |
| 坑 4：el-table 空数据时表格塌陷或列宽挤压 | 空数组时表格整个塌了，数据少时列被挤得很窄 | 关键列设 `width`、操作列 `fixed="right"`，用 `empty-text` 自定义空状态文案 |
| 坑 5：分页切片和 total 对不上 | 总数 23 条但末页只有 3 条，改了 pageSize 表格没刷新 | `total` 直接用 `models.length`，`pageSize` 变更时把 `page` 重置回 1 |
| 坑 6：el-form 的 rules 不生效，红字不出来 | 写了 `rules`，点提交时没看到红字提示 | `el-form` 要有 `:model`/`:rules`/`ref`，`el-form-item` 的 `prop` 与 rules 的 key 完全对应 |
| 坑 7：el-container 高度不占满，内容区滚不动 | `el-main` 没有自己的滚动条，整页跟着滚 | `el-container` 设 `height: 100vh`，父级 `body` 不能有默认 margin |
| 坑 8：菜单分组手风琴一次展开多个 | 点一个分组，之前展开的分组不收起来 | `el-menu` 加 `unique-opened` |
| 坑 9：el-form 里的 label-width 不对齐 | label 长短不一，冒号对不齐，界面乱 | 给 `el-form` 设统一的 `label-width`（如 `100px`） |
| 坑 10：router-view 没加 key，切页面时组件状态残留 | 从列表切到新建再切回，表单里填的内容还在 | `<router-view :key="$route.fullPath" />` |

### 坑 1：嵌套路由 children 的 path 带了开头斜杠

**现象**：你写了 `children: [{ path: '/models' }]`，结果访问 `/admin/models` 不渲染，访问 `/models` 反而渲染了。

**为什么**：子路由 path 以 `/` 开头会被当成"根路径"，不再拼到父路由后面。

**正确做法**：子路由 path 一律不加开头斜杠。

```js
// ✅ 正确
children: [{ path: 'models', component: ModelList }]
```

### 坑 2：访问父路由 /admin 时内容区空白

**现象**：点侧边菜单跳 `/admin`，侧边栏和顶栏都出来了，但中间内容区是空的。

**为什么**：父路由只配了 children，没配"默认显示哪个子页"。浏览器访问 `/admin` 时，没有任何子路由精确匹配 `/admin`。

**正确做法**：给父路由加 `redirect: '/admin/models'`。

```js
{
  path: '/admin',
  component: AdminLayout,
  redirect: '/admin/models',  // ← 加这一行
  children: [...]
}
```

### 坑 3：el-menu 点了菜单但不跳转，或高亮不跟着走

**现象**：菜单项点了没反应，或者刷新页面后高亮的还是旧菜单。

**为什么**：`el-menu` 默认不是 router 模式，它只是个 UI 菜单，不会真的跳路由。要加 `router` 属性才会把 `index` 当路径跳。高亮用 `:default-active="$route.path"` 绑定当前路由。

**正确做法**：

```vue
<el-menu router :default-active="$route.path">
  <el-menu-item index="/admin/models">模型管理</el-menu-item>
</el-menu>
```

### 坑 4：el-table 空数据时表格"消失"或列宽挤压

**现象**：`models` 是空数组 `[]` 时，表格整个塌了；或者数据少的时候列宽被挤得很窄。

**为什么**：el-table 默认空数据时会显示"暂无数据"，但如果你没设列宽，列宽会按内容自适应，数据少时看起来怪。

**正确做法**：
- 给关键列设 `width`，操作列通常 `fixed="right"`。
- 用 `empty-text` 自定义空状态文案。

```vue
<el-table :data="models" empty-text="暂无模型，请先新建">
  <el-table-column prop="name" label="名称" width="180" />
  <el-table-column prop="framework" label="框架" />
  <el-table-column label="操作" width="150" fixed="right">...</el-table-column>
</el-table>
```

### 坑 5：分页切片和 total 对不上

**现象**：分页器显示总共有 23 条，但切到最后一页只有 3 条；或者 `pageSize` 改了但表格没刷新。

**为什么**：切片逻辑要和 `total`、`pageSize` 保持一致。`total` 应该是 `models.length`，`pageSize` 改了要重置 `page` 回 1。

**正确做法**：

```js
import { watch } from 'vue'

// pageSize 变了，页码回到第 1 页
watch(pageSize, () => { page.value = 1 })

const pagedModels = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return models.value.slice(start, start + pageSize.value)
})
// total 直接用 models.length，不要自己算
```

### 坑 6：el-form 的 rules 不生效，红字不出来

**现象**：你写了 `rules`，但点提交时没看到红字提示。

**为什么**：`rules` 里的 `prop` 必须和 `el-form-item` 上的 `prop` 完全对应；少了 `ref="formRef"` 也调不到 `validate`。

**正确做法**：
- `el-form` 上要有 `:model="form"` 和 `:rules="rules"` 和 `ref="formRef"`。
- 每个 `el-form-item` 上要有 `prop="字段名"`，和 rules 的 key 对应。

```vue
<el-form :model="form" :rules="rules" ref="formRef">
  <el-form-item label="名称" prop="name">  <!-- prop 必须和 rules.name 对应 -->
    <el-input v-model="form.name" />
  </el-form-item>
</el-form>
```

### 坑 7：el-container 高度不占满，内容区滚不动

**现象**：布局出来了，但 `el-main` 没有自己的滚动条，整个页面跟着滚。

**为什么**：`el-container` 默认高度是内容高度，不是视口高度。要给它设 `height: 100vh`，并且父级 `body` 不能有默认 margin。

**正确做法**：

```vue
<el-container style="height: 100vh">
  <el-aside width="200px">...</el-aside>
  <el-container>
    <el-header>...</el-header>
    <el-main>... <!-- 内容超长时这里出现滚动条 --> ...</el-main>
  </el-container>
</el-container>
```

### 坑 8：菜单分组手风琴一次展开多个

**现象**：侧边菜单点一个分组，之前展开的分组不收起来。

**为什么**：`el-menu` 默认允许多个 `el-sub-menu` 同时展开。要一次只展开一个，加 `unique-opened` 属性。

**正确做法**：

```vue
<el-menu router :default-active="$route.path" unique-opened>
  <el-sub-menu index="/g1">...</el-sub-menu>
  <el-sub-menu index="/g2">...</el-sub-menu>
</el-menu>
```

### 坑 9：el-form 里的 label-width 不对齐

**现象**：表单项的 label 长短不一，冒号对不齐，界面看着乱。

**为什么**：没给 `el-form` 设统一的 `label-width`，每个 label 按内容自适应宽度。

**正确做法**：给 `el-form` 设 `label-width="80px"`（或更宽），所有 label 占同样宽度，自动右对齐。

```vue
<el-form :model="form" :rules="rules" label-width="100px">
  <el-form-item label="模型名称" prop="name">...</el-form-item>
  <el-form-item label="训练框架" prop="framework">...</el-form-item>
</el-form>
```

### 坑 10：router-view 没加 key，切页面时组件状态残留

**现象**：从"模型列表"切到"新建模型"再切回来，新建表单里填的内容还在——其实你想要的是切回来重新挂载。

**为什么**：Vue Router 默认复用同一个组件实例，组件不销毁，状态自然保留。要每次切路由都重新挂载，给 `router-view` 里的组件加 `:key`。

**正确做法**：

```vue
<el-main>
  <!-- 用 $route.fullPath 做 key，路径变了组件就重新挂载 -->
  <router-view :key="$route.fullPath" />
</el-main>
```

---

## 随堂练习

### 基础练习

1. 把之前的列表页改造成 `el-table` 表格，至少包含"名称 / 框架 / 参数量 / 操作"四列。
2. 给后台加一个"看板"子路由 `/admin/dashboard`，在侧边菜单里加上对应菜单项，点进去能正常切换内容区。
3. 把之前的新建模型表单迁移到 `el-form` + `el-form-item`，并用 `rules` 写好必填校验。
4. 给 `el-menu` 加 `router` 和 `:default-active="$route.path"`，确认点菜单能跳转、刷新后高亮正确。

### 进阶练习

5. 把侧边菜单改成两个分组："模型管理"（列表 / 新建）和"任务管理"（任务列表 / 进行中），用 `el-sub-menu` 实现。
6. 给表格加"状态"列：根据任务 status 显示不同颜色的 `el-tag`（pending 灰 / running 蓝 / done 绿 / failed 红）。
7. 实现分页：`el-pagination` + computed 切片，每页 5 条，能切页、能改每页条数。
8. 给后台加一个面包屑（`el-breadcrumb`），显示"首页 / 当前页面"，并随路由变化自动更新。
9. 给 `el-table` 加一个"斑马纹"（`stripe`）和"边框"（`border`），对比观感。

---

## 挑战题

### 挑战 1：表格分页

**题干**：给模型表格加分页：用 `el-pagination` 组件，把假数据拆成每页 5 条，切换页码时表格只显示当前页的数据。

**提示**：
- 维护 `page` 和 `pageSize` 两个 ref。
- 用 `computed` 对全量数组做 `slice((page-1)*pageSize, page*pageSize)`。
- `:total="models.length"`，layout 用 `total, prev, pager, next`。

**参考思路**：切片在 computed 里做，page/pageSize 变了 computed 自动重算。pageSize 变化时 watch 一下把 page 重置为 1。这是纯前端分页，数据量小够用；数据量大要走后端分页（后续联调单元讲）。

### 挑战 2：面包屑跟随路由 + 侧边栏分组手风琴

**题干**：做两件事：
- 顶栏加一个 `el-breadcrumb`，根据当前路由自动显示"首页 / 一级菜单 / 二级菜单"。
- 侧边栏菜单分组，一次只展开一个（手风琴效果）。

**提示**：
- 面包屑用 `$route.matched` 数组——它会列出当前路由匹配到的所有层级。
- 手风琴给 `el-menu` 加 `unique-opened`。
- 路由配置里给每个子路由加 `meta: { title: '模型列表' }`，面包屑读 `route.meta.title`。

**参考思路**：`$route.matched` 是个数组，从父到子依次排列，每个元素的 `meta.title` 就是面包屑每一段。用 `v-for` 渲染 `el-breadcrumb-item`。手风琴就是 `unique-opened` 一行属性。

### 挑战 3：表格搜索 + 列筛选

**题干**：在表格上方加一个搜索框，输入关键字时表格实时过滤匹配的模型；再加一个下拉框按框架筛选。

**提示**：
- 维护 `keyword` 和 `frameworkFilter` 两个 ref。
- 用 computed 先过滤全量数据，再切片分页。
- 过滤逻辑：`models.filter(m => m.name.includes(keyword) && (!frameworkFilter || m.framework === frameworkFilter))`。

**参考思路**：computed 链：全量数据 → 按关键字过滤 → 按框架过滤 → 分页切片。任何一步变了，下游自动重算。这就是 computed 链式依赖的威力——不用你手动调刷新。

### 挑战 4：顶栏用户信息 + 折叠侧边栏

**题干**：顶栏右侧放一个"管理员"用户名下拉菜单（`el-dropdown`），左边放一个折叠按钮，点击能收起/展开侧边栏。

**提示**：
- 维护 `sidebarCollapsed` ref，`el-aside` 的 `width` 根据它在 `200px` 和 `64px` 之间切。
- `el-dropdown` 放顶栏右侧，菜单项"退出登录"（本单元先只做 UI，不真跳）。
- 折叠按钮用 `el-icon` 的 Fold / Expand。

**参考思路**：aside width 用 `:width="sidebarCollapsed ? '64px' : '200px'"` 绑数据。菜单文字在折叠时隐藏（用 `collapse` 属性让 el-menu 自己处理）。这就是 ruoyi 那种后台折叠菜单的标准做法。

---

## 验收点

- [ ] 后台采用嵌套路由：父布局 `AdminLayout` 含常驻侧边栏 + 顶栏，内容区是 `<router-view>`。
- [ ] 侧边菜单至少有 3 个菜单项（模型管理 / 新建模型 / 训练任务），点击后内容区切换、侧边栏保持不动。
- [ ] 访问 `/admin` 根路径时自动重定向到 `/admin/models`，不会白屏。
- [ ] 菜单开启了 `router` 模式，且 `:default-active="$route.path"` 让高亮跟随当前路由。
- [ ] 模型列表用 `el-table` 展示，列包含名称、框架、参数量，并有"编辑"操作按钮。
- [ ] 新建模型表单用 `el-form` + `el-form-item`，必填校验由 `rules` 声明并生效。
- [ ] 表格实现了前端分页（`el-pagination` + computed 切片），切页正常。
- [ ] 至少做了一个 `el-sub-menu` 分组菜单（或面包屑跟随路由）。
- [ ] `el-container` 高度占满视口（`height: 100vh`），内容区超长时自己出滚动条。
- [ ] 项目能 `npm run dev` 启动，浏览器访问后台地址能看到完整的侧边栏 + 内容区布局。

---

## 本日 Element Plus 组件速查

| 组件 | 作用 | 常用写法 |
|---|---|---|
| `el-container` | 布局容器（整体） | `<el-container style="height:100vh">` |
| `el-aside` | 侧边栏 | `<el-aside width="200px">` |
| `el-header` | 顶栏 | `<el-header>` |
| `el-main` | 主内容区 | 里面放 `<router-view />` |
| `el-menu` / `el-menu-item` | 侧边菜单 | `<el-menu router :default-active="$route.path">` |
| `el-sub-menu` | 可展开分组菜单 | `<el-sub-menu index="g1"><template #title>..</template>..</el-sub-menu>` |
| `el-menu` 加 `unique-opened` | 手风琴（一次只展开一个） | `<el-menu unique-opened>` |
| `el-table` / `el-table-column` | 表格 | `:data="models"` + `prop="字段名"` |
| `el-table-column` 自定义列 | 列里放按钮 | `<template #default="scope">...scope.row...</template>` |
| `el-table` 加 `stripe` / `border` | 斑马纹 / 边框 | `<el-table stripe border>` |
| `el-table` 加 `empty-text` | 空状态文案 | `empty-text="暂无数据"` |
| `el-table-column` 加 `fixed="right"` | 列固定在右侧 | `<el-table-column fixed="right">` |
| `el-pagination` | 分页 | `v-model:current-page` + `:total` + `layout` |
| `el-form` / `el-form-item` | 表单 | `:model="form" :rules="rules" ref="formRef"` |
| `el-form-item` 加 `prop="name"` | 对应 rules 里的字段 | 必须和 rules key 一致 |
| `el-input` / `el-select` / `el-option` | 表单控件 | 均用 `v-model` 绑定 |
| `el-breadcrumb` / `el-breadcrumb-item` | 面包屑 | 随 `$route.matched` 渲染 |
| `el-tag` | 状态标签 | `<el-tag type="success">done</el-tag>` |
| 嵌套路由 | 父壳 + 子页 | 父 `component: Layout`，子路由 `path: 'models'`（不带斜杠） |
| 父路由 `redirect` | 默认子页 | `redirect: '/admin/models'` |
| `router-view :key="$route.fullPath"` | 切路由强制重新挂载组件 | 避免组件状态残留 |
| `el-dropdown` | 顶栏用户名下拉菜单 | `<el-dropdown><el-dropdown-menu>..</el-dropdown-menu></el-dropdown>` |
| `el-aside :width="collapsed ? '64px' : '200px'"` | 侧边栏折叠 | 绑数据控制宽度 |
| `el-menu` 加 `collapse` | 菜单折叠成只显图标 | 配合 aside 折叠 |
| `$route.matched` | 当前路由匹配到的层级数组 | 面包屑用 |
| `route.meta.title` | 路由元信息里的标题 | 面包屑每段文字 |
| `el-dialog` | 弹窗 | `<el-dialog v-model="visible" title="..">` |
| `el-dialog` 的 `#footer` | 弹窗底部按钮区 | `<template #footer>...</template>` |

---

## 今日配套检查点工程

- 代码目录：`day8/代码/`
- 启动方式：进入该目录后执行 `npm install && npm run dev`
- 该工程实现了本单元全部教学点：一个带嵌套路由的后台整体布局，含侧边菜单、表格列表、表单录入三个可用页面。
