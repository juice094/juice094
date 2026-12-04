---
title: "Vue 项目二 Day10 平台收尾与答辩"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 10 · 平台收尾 + 答辩

> 项目二 · AI 模型实验管理平台 · Day10（收官单元）
> 配套工程：`day10/代码` · `npm install && npm run dev`；打包 `npm run build` 产出 `dist/`
> 来源：教师侧讲义 `Desktop/Vue前端/day10/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元把做好的平台打包成能真上线的静态产物、补一块"数据是真的"的看板，再把整个项目讲清楚——从"能跑"到"能交"。

| 前端 | 后端类比 |
|---|---|
| `npm run build` | `mvn package` 出产物 |
| `dist/`（一堆 HTML/JS/CSS 静态文件） | jar 包——最终交付物，区别是它不用 JVM 跑 |
| tree-shaking（把没用到的代码摇掉） | ProGuard 把没用的类 / 方法从 jar 里去掉 |
| 路由懒加载（访问哪个路由才下载哪个 chunk） | 微服务按需加载 Bean，请求到哪个路径才加载哪个 |
| `.env.development` / `.env.production` | `application-dev.yml` / `application-prod.yml`（不同 profile 配不同的值） |
| 部署到 CDN / 静态托管 / Nginx | 后端部署到本地 / 测试 / 生产不同环境 |
| `computed` 做看板统计 | Service 层的统计方法 / `GROUP BY` 统计 SQL |
| ECharts 画饼图 | JFreeChart 出报表——后端算数据，前端画图形 |
| `el-empty` 空状态 | 列表页"暂无数据"占位图，而不是白屏 |
| 答辩 | 项目组 code review / 上线评审——讲"为什么这么设计、问题怎么排" |

---

> 项目二收官单元，也是全程课程的收尾。本单元把整个项目做出来的《AI 模型实验管理平台》打包成一个可以真正上线的产物，再做一个数据看板让平台"有面子"，最后完成答辩。
> 后端同学对这一步不陌生——就像你写完一个 Spring Boot 项目后 `mvn package` 打成 jar、丢到服务器上跑，前端也有对应的"打包"动作，只不过产物是一堆静态文件。

---

## 今日目标

- 会用 `npm run build` 把项目打包成 `dist/` 静态产物，并知道它能部署到哪里。
- 做一个数据看板：统计模型总数、训练任务状态分布，用简单图表或数字卡片展示出来。
- 准备好答辩：能讲清"功能、数据从哪来、用了哪些 Vue 特性、难点怎么解决"。
- 理解打包后路由 404 的原因（history 模式需要服务器 fallback），以及静态资源路径 `base` 配置。

---

## 核心知识点

### 1. 打包部署：npm run build → dist/

#### 是什么

开发时我们用 `npm run dev` 跑的是 Vite 开发服务器（带热更新、代理），那是给人写代码用的。真正上线时，要把所有 `.vue` / `.js` / `.css` 编译压缩成浏览器能直接打开的静态文件。

#### 为什么要打包

开发服务器带了一大堆开发期才用的东西：热更新、源码 map、未压缩的代码、代理。这些上线都不需要。打包做三件事：
- 把所有 `.vue` 编译成浏览器能懂的 JS。
- 把 JS/CSS 压缩、tree-shaking（删掉没用到的代码）。
- 给文件名加 hash（`index.abc123.js`），利用浏览器缓存。

#### tree-shaking 是什么

你写了 `import { ref } from 'vue'`，但没用 `computed`——打包工具会自动把 `computed` 从最终产物里删掉。这就是 tree-shaking：像摇树一样把没用到的代码"摇掉"。这也是为什么 ES Module（`import/export`）比 CommonJS（`require`）更适合前端——静态分析才能 tree-shake。

> **后端同学先对个坐标**：tree-shaking ≈ 你后端用 ProGuard 把没用到的类 / 方法从 jar 包里去掉——减小产物体积，启动更快。前端是浏览器下载 JS 文件，体积小一点用户打开就快一点。

#### 什么时候用

- 本地验证：`npm run build` + `npm run preview`。
- 部署到服务器 / 静态托管平台。

#### 常见误解

- 误解一：打包后还需要 Node 服务器跑。不对，`dist/` 是纯静态文件，任何静态服务器（Nginx / CDN / 对象存储）都能跑。
- 误解二：打包完直接双击 `index.html` 就能跑。不对，路由用了 history 模式，直接 file:// 打开会 404；要走 HTTP 服务。
- 误解三：打包完接口就不用了。不对，前端还是要通过 HTTP 请求后端，只是前端代码本身变成静态文件。
- 误解四：打包产物和开发代码是一样的。不对，打包后代码被压缩、混淆、切成小 chunk，和你写的 `.vue` 文件长得完全不一样。

> **后端同学先对个坐标**：`npm run build` ≈ `mvn package` / `npm run tsc` 出产物；`dist/` ≈ 你 jar 包外面那层"最终交付物"，只不过它是 HTML/JS/CSS。区别是 jar 要 JVM 跑，dist 只要浏览器打开就行。

**基础写法：打包命令**

```bash
# 在项目根目录执行
npm run build
```

执行完，项目里会多出一个 `dist/` 目录，里面大致是这样：

```
dist/
├── index.html
├── assets/
│   ├── index.abc123.js    # 打包压缩后的 JS
│   ├── index.def456.css   # 打包压缩后的 CSS
│   └── logo.xyz789.png    # 静态资源
└── favicon.ico
```

**部署方式任选其一**：

- **静态托管平台**（最省事）：Vercel / Netlify / GitHub Pages / 国内的对象存储 + CDN，把 `dist/` 整个传上去即可。
- **自己的服务器**：把 `dist/` 放到 Nginx 的静态目录下，配一个域名就能访问。
- **本地预览验证**：打包完可以用 `npm run preview` 起一个本地服务，模拟线上环境检查一遍有没有坏。

**对照表：常见部署方式对比**

| 部署方式 | 难度 | 适用场景 | 域名 |
|---|---|---|---|
| `npm run preview` | 最简单 | 本地验证 | localhost |
| GitHub Pages | 简单 | 个人项目 / 开源 | `xxx.github.io` |
| Vercel / Netlify | 简单 | 海外项目 | 自动分配 + 自定义 |
| 对象存储 + CDN（阿里云 OSS / 腾讯云 COS） | 中等 | 国内生产 | 自定义域名 |
| 自己的 Nginx 服务器 | 中等 | 公司内部系统 | 自定义域名 |

> **后端同学先对个坐标**：这些部署方式就像你后端项目部署到不同环境——本地 dev / 测试服务器 / 生产服务器。区别是后端要打包成 jar 跑 Java 进程，前端只是传一堆静态文件到 CDN，连进程都不用起。

**对照表：三种路由模式 vs 服务器要求**

| 路由模式 | URL 样子 | 服务器要求 | 适用场景 |
|---|---|---|---|
| `createWebHistory()` | `/admin/models` | 必须配 fallback 到 index.html | 正式项目（推荐） |
| `createWebHashHistory()` | `/#/admin/models` | 无特殊要求 | GitHub Pages 等无法配 Nginx 的场景 |
| memory 模式 | 不暴露在 URL | 浏览器里跑 | 测试用，不用在生产 |

**环境变量：把后端地址抽出代码**

开发时代码里写 `/api`，靠 Vite 代理转发；但生产环境后端地址可能和开发不一样。Vite 支持 `.env` 文件配置环境变量：

```bash
# .env.development（开发环境）
VITE_API_BASE=/api

# .env.production（生产环境）
VITE_API_BASE=https://your-api.com
```

```js
// src/utils/request.js
const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE  // 打包时自动替换成对应环境的值
})
```

> **后端同学先对个坐标**：`.env` 文件 ≈ 你后端的 `application-dev.yml` / `application-prod.yml`——不同环境配不同的值，打包时自动选对应的 profile。前端没有 profile 概念，Vite 用 `.env.[mode]` 文件名区分。

**Nginx 配置示例**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件目录
    root /var/www/dist;
    index index.html;

    # 关键：history 模式路由 fallback 到 index.html
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 后端接口代理（和 Vite 开发代理一个思路）
    location /api/ {
        proxy_pass http://backend:8080;
    }
}
```

> **后端同学先对个坐标**：Nginx 配置里的 `try_files ... /index.html` 就是解决前端路由 404 的关键——用户访问 `/admin/models`，Nginx 发现服务器上没这个文件，就回退到 `index.html`，让前端路由自己处理。这和 Vite 开发代理是同一个思路，只是生产环境换成 Nginx。

**常见错误写法对比**

```bash
# ❌ 错误：打包完直接双击 dist/index.html
# 结果：路由是 history 模式，file:// 协议下所有路由都 404

# ✅ 正确：用 HTTP 服务跑起来
npm run preview   # 本地模拟线上
# 或部署到 Nginx / 静态托管平台
```

**性能优化清单（打包前过一遍）**

打包慢 / 产物大时，按这个清单查：

| 优化项 | 怎么做 | 收益 |
|---|---|---|
| Element Plus 按需引入 | `unplugin-vue-components` 自动按需注册 | JS 体积减一半 |
| ECharts 按需引入 | `import { PieChart, LineChart } from 'echarts/charts'` | 图表库体积从 1MB 降到 200KB |
| 图片压缩 | 大图走 CDN / 转 WebP | 减少 assets 体积 |
| 路由懒加载 | `component: () => import('../views/ModelList.vue')` | 首屏只加载当前页 |
| 手动分包 | `manualChunks` 把大库拆出来 | 利用浏览器并行下载 |

**路由懒加载示例**

```js
// src/router/index.js
const routes = [
  {
    path: '/admin',
    component: AdminLayout,
    children: [
      // 懒加载：只有访问这个路由时才下载对应 JS chunk
      { path: 'models', component: () => import('../views/ModelList.vue') },
      { path: 'create', component: () => import('../views/ModelCreate.vue') },
      { path: 'tasks', component: () => import('../views/TaskList.vue') }
    ]
  }
]
```

> **后端同学先对个坐标**：路由懒加载 ≈ 你后端微服务里"按需加载 Bean"——不是应用启动时把所有 Controller 都实例化，而是请求到哪个路径才加载哪个。前端是"用户访问哪个路由才下载哪个 JS chunk"，首屏更快。

---

### 2. 数据看板：统计模型数 / 任务状态分布

#### 是什么

看板页就是把后端数据"算一算"展示出来。数据来自之前接好的接口，统计逻辑用 `computed` 写——它会随数据变化自动重算。

#### 为什么用 computed

看板要展示"模型总数"、"进行中任务数"这些派生值。如果用普通变量手动算，数据一变你得记得手动重算；用 `computed`，依赖数据一变它自动更新，不用管。

#### 什么时候用

凡是"从已有数据派生出新值"的场景，都用 computed：计数、过滤求和、分组统计、过滤列表。

> **后端同学先对个坐标**：`computed` ≈ 你后端在 Service 层写的"统计方法"——传进来 models 和 tasks 两个 List，返回总数和分布。区别是前端 computed 是响应式的，数据变了页面自动重算，不用你手动调。

**第一步：数字卡片（模型总数）**

```vue
<template>
  <div class="stat-cards">
    <div class="card">
      <div class="num">{{ totalModels }}</div>
      <div class="label">模型总数</div>
    </div>
    <div class="card">
      <div class="num">{{ runningTasks }}</div>
      <div class="label">进行中的任务</div>
    </div>
    <div class="card">
      <div class="num">{{ doneTasks }}</div>
      <div class="label">已完成任务</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../utils/request'

const models = ref([])   // 来自 GET /api/models
const tasks = ref([])     // 来自 GET /api/tasks

onMounted(async () => {
  models.value = await request.get('/models')
  tasks.value = await request.get('/tasks')
})

// computed：依赖数据自动算，数据一变它自动更新
const totalModels = computed(() => models.value.length)
const runningTasks = computed(() =>
  tasks.value.filter(t => t.status === 'running').length
)
const doneTasks = computed(() =>
  tasks.value.filter(t => t.status === 'done').length
)
</script>

<style scoped>
.stat-cards { display: flex; gap: 16px; }
.card {
  flex: 1; padding: 20px; background: #fff;
  border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.num { font-size: 32px; font-weight: bold; color: #409eff; }
.label { color: #999; margin-top: 4px; }
</style>
```

**第二步：任务状态分布（按状态分组计数）**

```js
// 统计每个状态各有多少个任务
const taskStatusDist = computed(() => {
  const dist = { pending: 0, running: 0, done: 0, failed: 0 }
  tasks.value.forEach(t => {
    if (dist[t.status] !== undefined) dist[t.status]++
  })
  return dist
})
// 返回形如 { pending: 2, running: 5, done: 10, failed: 1 }
```

**第三步：用 el-progress 画分布条（不引图表库）**

```vue
<template>
  <div class="dist">
    <div v-for="(count, status) in taskStatusDist" :key="status">
      <span>{{ status }}：{{ count }}</span>
      <el-progress
        :percentage="tasks.length ? (count / tasks.length * 100).toFixed(1) : 0"
        :status="status === 'failed' ? 'exception' : (status === 'done' ? 'success' : '')"
      />
    </div>
  </div>
</template>
```

**实战片段：看板加载态 + 空数据兜底**

```vue
<template>
  <div v-loading="loading">
    <template v-if="models.length">
      <!-- 有数据：显示卡片 -->
    </template>
    <el-empty v-else description="暂无数据，请先新建模型" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'

const models = ref([])
const tasks = ref([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const [m, t] = await Promise.all([
      request.get('/models'),
      request.get('/tasks')
    ])
    models.value = m
    tasks.value = t
  } catch (err) {
    // 接口挂了，显示空状态
    models.value = []
    tasks.value = []
  } finally {
    loading.value = false
  }
})
</script>
```

> **后端同学先对个坐标**：`el-empty` 空状态 ≈ 你后端列表页"暂无数据"的占位图——有数据显示表格，没数据显示一个友好的空状态，而不是白屏。这是前后端后台的通用 UX。

有了这份分布，想画饼图就引入一个图表库（如 ECharts）把数据喂进去；不想引入库，用几个带颜色的进度条 / 数字方块展示分布也是合格的看板——重点是"数据是真的、统计逻辑是对的"。

**实战片段：模型框架分布（按 framework 分组）**

```js
// 统计每种框架下有多少个模型
const frameworkDist = computed(() => {
  const dist = {}
  models.value.forEach(m => {
    dist[m.framework] = (dist[m.framework] || 0) + 1
  })
  return dist
})
// 返回形如 { pytorch: 5, tensorflow: 2, mxnet: 1 }
```

**实战片段：参数量 Top 5 模型**

```js
// 按参数量倒序，取前 5 个"最大"的模型
const topModels = computed(() => {
  return [...models.value]
    .sort((a, b) => b.params - a.params)
    .slice(0, 5)
})
```

**实战片段：成功率（done / 总任务数）**

```js
// 任务成功率 = 已完成 / 总任务数 * 100%
const successRate = computed(() => {
  if (!tasks.value.length) return 0
  const done = tasks.value.filter(t => t.status === 'done').length
  return ((done / tasks.value.length) * 100).toFixed(1)
})
// 显示成 "85.5%"
```

**实战片段：最近更新时间（排序 + 取最新）**

```js
// 按 updatedAt 倒序，取最近 5 条任务
const recentTasks = computed(() => {
  return [...tasks.value]
    .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt))
    .slice(0, 5)
})
```

**实战片段：失败任务占比（红色警示卡片）**

```vue
<template>
  <div class="card danger" v-if="failedRate > 10">
    <div class="num">{{ failedRate }}%</div>
    <div class="label">任务失败率偏高</div>
  </div>
</template>

<script setup>
const failedRate = computed(() => {
  if (!tasks.value.length) return 0
  const failed = tasks.value.filter(t => t.status === 'failed').length
  return ((failed / tasks.value.length) * 100).toFixed(1)
})
</script>
```

> **后端同学先对个坐标**：这些 computed 就像你后端在 Service 层写的统计 SQL——`SELECT framework, COUNT(*) FROM models GROUP BY framework`。区别是前端在内存里算（数据量小），后端在数据库里算（数据量大）。数据量小前端算快，数据量大要走后端聚合接口。

**实战片段：用 ECharts 画饼图（可选）**

```bash
npm install echarts
```

```vue
<script setup>
import { onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'

const chartRef = ref(null)
let chart = null

onMounted(() => {
  chart = echarts.init(chartRef.value)
})

// 任务数据变了，重绘图
watch(taskStatusDist, (dist) => {
  if (!chart) return
  chart.setOption({
    series: [{
      type: 'pie',
      radius: '60%',
      data: Object.entries(dist).map(([name, value]) => ({ name, value }))
    }]
  })
}, { deep: true })
</script>

<template>
  <div ref="chartRef" style="width: 400px; height: 300px"></div>
</template>
```

> **后端同学先对个坐标**：ECharts 就像你后端用 JFreeChart 画统计图——数据是后端算好的分布，前端把它喂给图表库，库帮你渲染成饼图/柱状图。后端算数据，前端画图形，分工和后端出报表一模一样。

---

### 3. 答辩要点

#### 是什么

答辩不是背稿，是把整个项目做的事情讲清楚。按下面四块组织，每块几句话即可。

#### 为什么要这样组织

面试官 / 老师想听的不是"我用了 Vue"，而是"你解决了什么问题、怎么解决的"。按"功能 → 数据 → 技术 → 难点"四块讲，逻辑清晰，对方能跟上。

1. **功能**：这个平台能干什么？（管理模型、发起训练任务、看任务状态、新建模型表单、列表查询……现场演示一遍。）
2. **数据从哪来**：页面上的数据不是假的——列表来自 `GET /api/models`，新建走 `POST`，删除走 `DELETE`，token 存在 Pinia 里通过请求头带给后端。
3. **用了哪些 Vue 特性**：`v-for` 渲染列表、`v-model` 做表单双向绑定、`props/emit` 做组件化、嵌套路由做后台布局、`computed` 做看板统计、Element Plus 搭界面。
4. **难点怎么解决**：准备 1-2 个你真实踩过的坑，比如：跨域怎么用 Vite 代理解决的、表单校验怎么写的、token 过期怎么统一处理的。讲"问题 → 你查了什么 → 怎么修的"，比讲"我会 XX"有说服力得多。

#### 答辩演示流程建议

按下面顺序演示，流畅讲完即可：

1. **打开首页**：展示登录页，输入账号密码登录。
2. **模型列表**：展示 el-table 表格，说"数据来自 GET /api/models"。
3. **新建模型**：点"新建模型"，填表单，故意留空一个字段看校验红字，再填对提交，看列表刷新。
4. **编辑 / 删除**：点编辑回填表单，改个名字保存；再删一条，看列表更新。
5. **看板**：切到看板页，展示数字卡片和任务分布。
6. **讲技术栈**：嵌套路由、props/emit、Pinia、Axios 拦截器、Element Plus。
7. **讲踩坑**：挑一个你真实遇到的坑（跨域 / 401 / 路由 404），讲问题和解决过程。

> **后端同学先对个坐标**：答辩 ≈ 你后端项目组的 code review / 上线评审——不是背文档，是讲"这个系统为什么这么设计、遇到问题怎么排的"。讲真实踩坑比讲"我会 XX"有说服力。

#### 常见答辩追问 & 回答思路

评委可能会追问下面这些问题，提前准备好：

| 追问 | 回答思路 |
|---|---|
| "为什么选 Vue 不选 React？" | 学习曲线平缓、中文文档好、Element Plus 生态成熟；项目小，Vue 够用 |
| "你这个项目和纯静态页面有什么区别？" | 有响应式数据绑定、组件化复用、前端路由、接口联调，不是写死的 HTML |
| "token 存在 localStorage 安全吗？" | 有 XSS 风险，但内部后台够用；更高安全要求存 HttpOnly Cookie |
| "如果数据量到 10 万条，前端分页还够用吗？" | 不够，要走后端分页（数据库 LIMIT/OFFSET），前端只传 page/size |
| "为什么要用 Pinia 不直接用全局变量？" | Pinia 是响应式的，改了状态界面自动更新；全局变量不会触发重渲染 |
| "打包后首屏加载慢怎么优化？" | 路由懒加载、Element Plus 按需引入、手动分包、图片压缩 |

---

### 4. 全程回顾：前端概念 ↔ 后端概念对照表

项目做完了，回头把整个项目里出现的前端概念，和后端同学熟悉的概念对一遍坐标，方便记忆。

| 前端概念 | 后端对应 | 本项目里的例子 |
|---|---|---|
| `template` | 后端模板（Jinja2/Thymeleaf） | ModelList.vue 里的 HTML 结构 |
| `script setup` | Controller / Service 逻辑 | 拉列表、提交表单的函数 |
| `v-model` | 表单框架自动绑定 | 新建模型表单的输入框 |
| `v-for` | JSTL c:forEach | 表格行循环渲染 |
| `v-if` | 条件渲染 | 错误提示红字 |
| `props` | 构造函数入参 | ModelCard 接收 model 对象 |
| `emit` | 事件发布 / 回调 | 子组件通知父组件"删除这个 id" |
| `slot` | 模板 block | el-card 的 header 具名插槽 |
| 路由 `/admin/models` | Spring MVC `@RequestMapping` | 后台页面地址 |
| 嵌套路由 | 分组路由 + 布局 | AdminLayout 壳 + 子页 |
| Pinia | HttpSession / 全局配置 | 存 token 和用户名 |
| Axios | RestTemplate / requests | GET/POST/DELETE 调后端 |
| Vite 代理 / Nginx proxy_pass | 网关转发 | 解决跨域 |
| 请求拦截器 | Servlet Filter | 自动加 Authorization 头 |
| `npm run build` | `mvn package` | 出静态产物 |
| `dist/` | jar 包 | 部署产物 |

> 这张表建议截个图存着——以后看任何前端代码，都能在这张表里找到对应的后端概念，不会发怵。

---

### 5. 演示前环境准备清单

答辩演示最怕"现场翻车"。按这个清单过一遍，很快就能检查完：

- [ ] mock 后端是否在跑（`curl http://localhost:8080/api/models` 能返回 JSON）
- [ ] 前端 `npm run dev` 是否在跑（浏览器打开 `http://localhost:5174`）
- [ ] 浏览器 localStorage 里有没有旧 token（有就先清掉，重新登录）
- [ ] 数据库 / mock 里有没有准备好演示数据：至少 3 个模型、5 个任务、状态分布均匀（pending/running/done/failed 都要有）
- [ ] 看板页数字是不是真实的（不是写死的 0）
- [ ] 浏览器控制台有没有红色报错（演示前先 F12 看一眼）
- [ ] 屏幕字体大小调到合适（评委坐得远能看清）
- [ ] 关闭无关的浏览器标签页和弹窗通知

> **后端同学先对个坐标**：这个清单就像你后端上线前的 checklist——检查服务是否启动、数据库连没连、日志里有没有报错。演示翻车的 90% 原因是环境没准备好，不是代码有问题。

---

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|---|---|---|
| 坑 1 打包后路由 404 | dev 正常，部署后直接访问 `/admin/models` 报 404，只有首页能开 | Nginx 加 `try_files $uri $uri/ /index.html;`，或改用 hash 模式路由 |
| 坑 2 看板数据空白 | 看板数字全是 0，控制台不报错 | 确认 mock 后端已起；接口用相对路径 `/api/...` 靠代理转发；失败别静默吞错 |
| 坑 3 chunk 过大警告 | 打包时终端黄字 "chunk larger than 500 kB" | Element Plus / ECharts 按需引入，或 `manualChunks` 手动分包 |
| 坑 4 静态资源路径错（部署子目录图片 404） | 部署到子目录后 JS/CSS 从根目录加载，404 | `vite.config.js` 里设 `base: '/admin/'` |
| 坑 5 演示前数据环境没准备好 | 演示点"新建模型"报 500，mock 后端没起或库是空的 | 演示前过清单：mock 后端 / 前端 dev / 登录态 / 演示数据四样就绪 |
| 坑 6 打包后旧 token 导致 401 | 老用户浏览器里的开发期旧 token 请求被后端 401 | 401 拦截器里统一 `logout()` 清 localStorage，让用户重新登录 |
| 坑 7 computed 依赖的 ref 忘了 .value | `computed(() => models.length)` 报错 | JS 里 ref 要写 `models.value.length` |
| 坑 8 `npm run preview` 与 `npm run dev` 不一致 | 开发正常，预览后样式错位 / 接口不通 | preview 跑的是生产配置；确认后端在跑、相对路径能被正确转发 |
| 坑 9 打包后 ECharts 图表不显示 | 饼图位置空白，控制台不报错 | 等数据加载完 / DOM 可见后再 `init`，resize 时调 `chart.resize()` |
| 坑 10 部署后静态资源 404（路径带 dist 前缀） | 部署后 CSS/JS 加载 `/dist/assets/xxx.js`，404 | 生产环境 `base` 配 `/` 或 `/子目录/`，别写死 `/dist/` |

### 坑 1：打包后路由 404（history 模式需要 fallback）

**现象**：本地 `npm run dev` 一切正常；打包部署后，直接访问 `/admin/models` 报 404，只有首页 `/` 能打开。

**为什么**：路由用了 `createWebHistory()`（history 模式）。浏览器访问 `/admin/models` 时，服务器收到这个路径去磁盘找文件——但服务器上只有 `index.html` 和 `assets/`，没有 `/admin/models` 这个文件，所以 404。本地 dev server 自动帮你 fallback 了，生产服务器（Nginx）要自己配。

**正确做法**：Nginx 加 `try_files $uri $uri/ /index.html;`，把所有未命中的路径都回退到 index.html，让前端路由自己处理。

```nginx
location / {
    try_files $uri $uri/ /index.html;
}
```

如果服务器不支持配 fallback（比如 GitHub Pages），就改用 hash 模式路由 `createWebHashHistory()`（URL 带 `#`，如 `/#/admin/models`），不需要服务器 fallback。

### 坑 2：看板数据空白（mock 后端没起 / 接口地址写死）

**现象**：看板页打开，数字卡片全是 0，但控制台没报错。

**为什么**：常见原因：
- 配套 mock 后端没启动，请求失败被 catch 吞了，`models.value` 还是空数组。
- 接口地址写死成了 `http://localhost:8080`，部署后这个地址在用户机器上不存在。

**正确做法**：
- 开发时确认 mock 后端已启动。
- 接口地址用相对路径 `/api/...`，靠 Vite 代理 / Nginx 转发。
- 请求失败时 console 一下，别静默吞错。

### 坑 3：chunk 过大警告（chunk size warning）

**现象**：打包时终端黄色警告："chunk larger than 500 kB"。

**为什么**：全量引入 Element Plus + ECharts 等大库，单个 JS 文件太大，首屏加载慢。

**正确做法**：
- Element Plus 改按需引入（`unplugin-vue-components`）。
- ECharts 只引入用到的图表。
- 或者在 `vite.config.js` 里手动分包，把大库拆成独立 chunk。

```js
// vite.config.js 手动分包示例
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          echarts: ['echarts'],
          element: ['element-plus']
        }
      }
    }
  }
})
```

### 坑 4：静态资源路径错（部署到子目录时图片 404）

**现象**：打包后部署到 `https://xxx.com/admin/` 子目录，结果 JS/CSS 加载的是 `/assets/xxx.js`（根目录），404。

**为什么**：Vite 默认 `base: '/'`，假设部署在域名根目录。部署到子目录时要改 `base`。

**正确做法**：

```js
// vite.config.js
export default defineConfig({
  base: '/admin/'   // 部署到子目录时
})
```

### 坑 5：演示前数据环境没准备好

**现象**：答辩演示时点"新建模型"，结果报"500 错误"——因为 mock 后端没起，或者数据库是空的。

**为什么**：演示前没检查环境。前端页面、mock 后端、浏览器登录态三样都要就绪。

**正确做法**：演示前按清单走一遍：
1. mock 后端是否启动（`curl http://localhost:8080/api/models` 能返回数据）。
2. 前端 `npm run dev` 是否在跑。
3. 浏览器是否已登录（token 是否在 localStorage）。
4. 准备好演示数据（至少 3 个模型、5 个任务）。

### 坑 6：打包后 `localStorage` 里的旧 token 导致 401

**现象**：打包部署后，老用户浏览器里还存着开发时的旧 token，请求带上后后端 401。

**为什么**：localStorage 是按域名存的，开发环境 `localhost:5173` 和生产环境 `your-domain.com` 是不同源，理论上不冲突。但如果同一个域名下换了后端，旧 token 就失效了。

**正确做法**：401 拦截器里统一 `logout()` 清 localStorage，让用户重新登录。这部分在 Day9 已经写好了。

### 坑 7：computed 依赖的 ref 忘了 .value

**现象**：`computed(() => models.length)` 报错，因为 `models` 是 ref，在 computed 里要 `models.value.length`。

**为什么**：computed 的回调是普通 JS 函数，不是模板，ref 在 JS 里要 `.value`。

**正确做法**：

```js
// ✅ 正确：JS 里 ref 要 .value
const total = computed(() => models.value.length)

// ❌ 错误：漏了 .value
// const total = computed(() => models.length)
```

### 坑 8：`npm run preview` 看到的和 `npm run dev` 不一致

**现象**：开发时好好的，打包预览后样式错位、接口不通。

**为什么**：preview 跑的是打包后的产物，用的是生产环境配置。开发代理在生产环境不存在，接口请求会真的打到相对路径——如果 Nginx 没配好转发就挂了。

**正确做法**：preview 就是为了提前发现这些问题。preview 时也要确认后端 / mock 在跑，且相对路径能被正确转发。

### 坑 9：打包后 ECharts 图表不显示（DOM 尺寸为 0）

**现象**：看板页饼图位置空白，控制台没报错。

**为什么**：ECharts `init` 时如果 DOM 元素还没布局好（宽度 0），图表画不出来。通常是 `v-if` 控制的容器，数据还没加载完就 init 了。

**正确做法**：等数据加载完、DOM 可见后再 init；窗口 resize 时调 `chart.resize()`。

```js
import { nextTick } from 'vue'

watch(taskStatusDist, async (dist) => {
  await nextTick()  // 等 DOM 更新
  if (!chart) chart = echarts.init(chartRef.value)
  chart.setOption({ ... })
}, { deep: true })
```

### 坑 10：本地能跑，部署后静态资源 404（路径带了 dist 前缀）

**现象**：部署后 CSS/JS 加载的是 `/dist/assets/xxx.js`，404。

**为什么**：`vite.config.js` 里 `base` 没配，或者本地 preview 时能跑（因为 preview 自己处理了路径），但部署到 Nginx 根目录时资源路径不对。

**正确做法**：生产环境 `base: '/'`（部署在域名根目录）或 `base: '/子目录/'`（部署在子目录）。不要写死 `/dist/`。

---

## 随堂练习

### 基础练习

1. 在项目根目录执行 `npm run build`，确认 `dist/` 目录生成成功，再执行 `npm run preview` 在浏览器里检查打包后的页面是否正常。
2. 加一个看板页：展示"模型总数"和"各状态任务数"两个数字卡片，数据从后端接口拉。
3. 对着镜子或同学，把上面"答辩要点"四块各讲一遍。
4. 在 `vite.config.js` 里配一个 `base: './'`（相对路径），重新打包，确认 `index.html` 里资源路径是相对的。

### 进阶练习

5. 给看板加"任务状态分布"进度条：用 `el-progress` 画每个状态的占比。
6. 给看板加一个"最近 5 条任务"列表，按创建时间倒序。
7. 写一个简单的"导出报告"按钮：把看板数据拼成 CSV，用 `Blob` 下载到本地。
8. 用 `localStorage` 缓存看板数据：进页面先显示缓存，再后台拉新数据覆盖（接口挂了也能看旧数据）。
9. 配一个 Nginx 配置文件示例（写到 README 里），说明 `try_files` 和 `/api/` 转发怎么写。
10. 把路由改成懒加载（`component: () => import(...)`），重新打包，看 dist/assets 下是不是多出了几个小 chunk。

---

## 挑战题

### 挑战 1：部署说明文档

**题干**：写一份部署说明文档（README 形式）：写清这个项目怎么本地跑、怎么打包、`dist/` 怎么部署到 Nginx 或静态托管平台、环境变量（后端地址）怎么配。

**提示**：
- 本地开发：`npm install` → 起 mock 后端 → `npm run dev`。
- 打包：`npm run build` 产出 `dist/`。
- Nginx：贴一段配置，含 `try_files` 和 `/api/` 转发。
- 环境变量：后端地址用 `.env` 文件配，不要写死在代码里。

**参考思路**：文档结构：前置依赖 → 本地开发 → 打包构建 → 部署到 Nginx → 常见问题（404 / 跨域 / token）。这就是开源项目 README 的标准结构。

### 挑战 2：看板导出报告（打印 / CSV）

**题干**：看板页加一个"导出报告"按钮，点了之后能把当前看板数据导出成 CSV 文件下载，或者调浏览器打印（`window.print()`）。

**提示**：
- CSV：把 `taskStatusDist` 拼成 `状态,数量\npending,2\nrunning,5...`，用 `new Blob([csv], { type: 'text/csv' })` 生成文件，再用 `URL.createObjectURL` 触发下载。
- 打印：调 `window.print()`，配合 CSS `@media print` 只打印看板区域。

**参考思路**：Blob + a[download] 是前端下载文件的标准套路。CSV 本质就是文本，不用引第三方库。打印方案更简单但样式不好控，CSV 更通用。

### 挑战 3：localStorage 缓存接口数据做离线兜底

**题干**：模型列表和任务列表拉到后存一份 localStorage，下次进页面先显示缓存（秒开），再后台请求新数据覆盖；接口失败时至少缓存还能看。

**提示**：
- 拉数据成功后 `localStorage.setItem('models-cache', JSON.stringify(data))`。
- `onMounted` 时先 `JSON.parse(localStorage.getItem('models-cache'))` 填到 ref，再发请求。
- 请求失败时不报错，只用缓存。
- 新建/删除成功后手动清缓存。

**参考思路**：这是 stale-while-revalidate 模式——先显示旧数据，后台拉新数据替换。关键是缓存失效时机：写操作后要手动清缓存，不然用户看到的是旧数据。

### 挑战 4：路由懒加载 + 手动分包

**题干**：把所有路由改成懒加载（`component: () => import(...)`），并在 `vite.config.js` 里配 `manualChunks` 把 `element-plus` 和 `echarts` 拆成独立 chunk。重新打包，观察 dist/assets 下的文件变化。

**提示**：
- 路由组件全部改成动态 import。
- `manualChunks: { element: ['element-plus'], echarts: ['echarts'] }`。
- 打包后看 dist/assets 下是不是多了 `element.xxx.js` 和 `echarts.xxx.js`，主 bundle 变小了。

**参考思路**：懒加载让首屏只加载当前页需要的 JS；manualChunks 把不常变的大库（element/echarts）拆出来，用户浏览器缓存一次后下次访问不用再下。这是生产级前端性能优化的标准做法。

---

## 验收点

- [ ] 在项目根目录执行 `npm run build` 成功，生成 `dist/` 目录（内含 index.html 和 assets 静态资源）。
- [ ] `npm run preview` 或直接部署后，页面能正常访问，主要功能（列表 / 新建 / 删除）在打包产物里依然可用。
- [ ] 看板页展示了模型总数、任务状态分布，数字来自真实后端数据，不是写死的。
- [ ] 看板用了 `computed` 做统计，数据变化时数字自动更新。
- [ ] 看板有加载态（`v-loading`）和空数据兜底（`el-empty`）。
- [ ] 写了一份部署说明文档（README），覆盖本地跑 / 打包 / Nginx 部署 / 环境变量。
- [ ] 知道 history 模式路由 404 的原因，以及 Nginx `try_files` 的作用。
- [ ] 至少做了一个导出功能（CSV 下载 / 打印）或 localStorage 缓存兜底。
- [ ] 路由改成了懒加载（`component: () => import(...)`），或知道怎么改。
- [ ] 能现场演示平台的主要功能流程。
- [ ] 能口头讲清：功能清单、数据来自哪些接口、用到的 Vue 特性、至少一个真实踩坑及解决过程。
- [ ] 项目整体能 `npm install && npm run dev` 一键跑起来。

---

## 本日命令 / 部署速查

| 命令 / 写法 | 作用                                       |
|---|---|
| `npm run dev` | 本地开发（带热更新、代理）                            |
| `npm run build` | 打包产出 `dist/` 静态产物                        |
| `npm run preview` | 本地预览打包后的产物（模拟线上）                         |
| `dist/index.html` + `dist/assets/` | 可直接部署的静态文件                               |
| 部署目标 | Nginx 静态目录 / Vercel / Netlify / 对象存储+CDN |
| Nginx `try_files $uri $uri/ /index.html;` | history 路由 fallback，解决刷新 404             |
| Nginx `location /api/ { proxy_pass ...; }` | 生产环境转发后端接口                               |
| `vite.config.js` 的 `base: '/admin/'` | 部署到子目录时改资源路径前缀                           |
| `vite.config.js` 的 `build.rollupOptions.output.manualChunks` | 手动分包，拆大 chunk                            |
| `computed(() => arr.length)` | 响应式统计（数据变自动重算）                           |
| `arr.filter(t => t.status === 'running').length` | 按状态过滤计数                                  |
| `arr.forEach(t => dist[t.status]++)` | 按状态分组统计分布                                |
| `new Blob([csv], { type: 'text/csv' })` | 生成可下载的 CSV 文件                            |
| `URL.createObjectURL(blob)` | 把 Blob 转成下载链接                            |
| `window.print()` | 调浏览器打印                                   |
| `window.location.href = '/login'` | 跳登录页                                     |
| `createWebHistory()` | history 模式路由（需要服务器 fallback）             |
| `createWebHashHistory()` | hash 模式路由（URL 带 "#"，不需要 fallback）        |
| `.env.development` / `.env.production` | 环境变量文件                                   |
| `import.meta.env.VITE_API_BASE` | 读环境变量                                    |
| `component: () => import('...')` | 路由懒加载                                    |
| `nextTick()` | 等 DOM 更新完再操作                             |
| `echarts.init(el)` | 初始化图表实例                                  |
| `chart.setOption({...})` | 给图表喂数据                                   |
| `chart.resize()` | 窗口变化时重绘图表                                |
| `new Blob([content], { type })` | 生成文件对象                                   |
| `URL.createObjectURL(blob)` | 把 Blob 转下载链接                             |
| `a.click()` 触发下载 | 前端下载文件的标准套路                              |
| `el-empty` | 空数据占位组件                                  |
| `v-loading="bool"` | 加载遮罩指令                                   |
| `Promise.all([p1, p2])` | 并行请求多个接口                                 |
| `arr.sort((a,b) => new Date(b.t) - new Date(a.t))` | 按时间倒序                                    |
| `arr.slice(0, 5)` | 取前 N 条                                   |
| `Object.entries(dist)` | 把统计对象转成 [key, value] 数组                  |

---

## 今日配套检查点工程

- 代码目录：`day10/代码/`
- 启动方式：进入该目录后执行 `npm install && npm run dev`（看板数据如需真实接口，先按 `day9/代码/` 的 README 起 mock 后端）
- 该工程实现了本单元全部教学点：一个打包配置就绪、带数据看板页的完整平台，执行 `npm run build` 即可产出 `dist/`。
- 验证步骤：
  1. `npm install` 装依赖。
  2. `npm run dev` 启动开发服务器，打开浏览器访问看板页。
  3. `npm run build` 打包，确认 `dist/` 生成。
  4. `npm run preview` 本地预览打包产物，确认和开发时一致。
  5. 打开 `dist/index.html` 所在的 HTTP 服务，刷新 `/admin/models` 确认不 404（preview 已配好 fallback）。
