---
title: "Vue 项目一 Day1 项目骨架（Vite / 路由 / SFC / SPA）"
date: 2026-10-08
tags:
  - 项目
  - vue
---
# Day 1 · 项目骨架（Vite / 路由 / SFC / SPA）

> 项目一 · 在线考试系统 · Day1
> 配套工程：`day1/代码` · `npm install && npm run dev`

---

## 写在前面：后端同学先对个坐标

本单元把工程跑起来——用 **Vite** 一键生成 Vue 工程、配好 **前端路由**、做出可点击导航切换的考试列表首页。

| 前端 | 后端类比 |
|---|---|
| `npm create vite` | `spring init` |
| `package.json` | `pom.xml` |
| `src/main.js` | 带 `main` 方法的启动类 |
| `src/router/index.js` | 你写的 `WebMvcConfigurer` 路由配置类 |
| `<template>` | Thymeleaf 模板 |
| `<script setup>` | Controller |
| 前端路由 | 后端 URL 路由 |

区别只是前端跑在浏览器里，没有 Java 进程。

**本日标签**：Vite 脚手架 / vue-router 路由 / SFC 三段式 / SPA 单页应用

---

## 01 今日目标

学完你就能把一个 Vue 工程从命令行跑起来，并理解它每一个文件是干什么的。

| 关键词 | 目标 | 说明 |
|---|---|---|
| `vite` | 创建并启动 Vue 工程 | 一条命令生成 exam-system，`npm run dev` 启动看到页面 |
| `src/` | 看懂目录结构 | index.html / main.js / App.vue / views/ / router/ 各管什么 |
| `router` | 配路由 + 可点导航 | 做出考试列表首页，点导航切换不刷新整页 |
| `SFC` | 独立新建一个页面 | 认识 `.vue` 三段式，能自己加一个 About 页并注册路由 |

---

## 02 核心知识点

### 1 · Vite 创建工程 + 启动

**是什么**
Vite 是 Vue 官方推荐的工程脚手架（类比后端用 Spring Initializr 一键生成工程）。它把构建工具、热更新、开发服务器都配好，你只管写业务代码。

**为什么**
手写一个前端工程要配 Webpack、配 Babel、配本地服务器，一堆配置文件。Vite 把这些封装成一条命令，开箱即用。别再用"新建文件夹 + 拖几个 .html"起步——那样后面没法装路由库、没法做组件化。

**什么时候用**
只要是正经做 Vue 项目，一律用 Vite 起工程。哪怕是个小 demo 也走 Vite，保持工作流一致，后面换项目零成本。

**常见误解**
- ❌ "Vite 是一个框架" —— 不是，它只是构建工具/脚手架，框架是 Vue 本身。
- ❌ "`npm run dev` 启动后生成的就是最终产物" —— 不是，dev 模式只是本地开发用，上线前要跑 `npm run build` 打包。
- ❌ "Vite 只能配 Vue" —— 不是，它也支持 React/Svelte 等，但本项目用 Vue 模板。

```bash
# 基础写法：创建一个叫 exam-system 的 Vue 工程
npm create vite@latest exam-system -- --template vue
cd exam-system
npm install
npm run dev
```

> 启动后终端会打印一个地址（通常是 `http://localhost:5173`），浏览器打开即可。改代码后页面自动热更新（HMR），不用手动刷新。端口被占用时 Vite 会自动换下一个端口（5174、5175…）。

```bash
# 5173 被别的项目占了的时候
npm run dev -- --port 5200
```

**启动成功的标志性输出**

```
  VITE v5.x.x  ready in 300 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**常见错误写法对比**

```diff
# ❌ 错误：少了 --，npm 会把参数吞掉，Vite 问你要模板时卡住
npm create vite@latest exam-system --template vue

# ✅ 正确：-- 后面的参数才会透传给 create-vite
npm create vite@latest exam-system -- --template vue
```

> **后端类比**：`npm create vite` ≈ `spring init`，`npm install` ≈ `mvn dependency:resolve` 拉依赖，`npm run dev` ≈ `spring-boot:run` 起本地服务。区别只是后端起的是 Java 进程，前端起的是一个静态文件服务器 + 热更新中间件。

---

### 2 · package.json：前端的 pom.xml

**是什么**
项目根目录下的清单文件，记了项目名、版本、依赖列表、可执行命令。

**为什么**
后端用 `pom.xml` 或 `build.gradle` 管依赖和生命周期命令，前端用 `package.json` 干一模一样的事。clone 一个前端项目，第一件事就是看这个文件。

**常见误解**
- ❌ **dependencies 和 devDependencies 随便放** —— 不要。Vue、vue-router 是浏览器跑起来就要用的，放 `dependencies`；Vite、构建插件是你本地打包用的，放 `devDependencies`。放错了不影响开发，但上线打包会多打一堆没用的东西。
- ❌ **`^3.4.0` 是锁定版本** —— 不是，`^` 表示"兼容 3.x 最新版"，下次 `npm install` 可能拉到 3.5。要严格锁版用 `~3.4.0` 或提交 `package-lock.json`（Vite 工程默认会生成 lock 文件）。

```json
{
  "name": "exam-system",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.3.0"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.0",
    "vite": "^5.0.0"
  }
}
```

| package.json 字段 | 后端对应 | 说明 |
|---|---|---|
| `scripts.dev` | IDEA 里点的 run 按钮 | 本地开发启动命令 |
| `scripts.build` | `mvn package` | 打包生产产物 |
| `dependencies` | `<dependencies>` | 运行时也要用的库（Vue、路由库） |
| `devDependencies` | `<scope>provided</scope>` | 只在开发/构建时用（Vite 本身、插件） |
| `name` / `version` | pom.xml 的 artifactId / version | 项目坐标 |

> **后端类比**：`npm install` 相当于把 pom.xml 里所有依赖拉到本地；`node_modules/` 相当于 Maven 本地仓库里这次项目用到的那堆 jar 的副本。

---

### 3 · 工程目录结构

**是什么**
Vite 生成的工程有一套固定目录约定，每个文件职责单一。

**为什么**
后端项目有 controller / service / mapper / entity 的分层约定，前端也有 views / components / router / store 的分层约定。照着约定放文件，别人（包括之后的你自己）一眼能找到东西。

**常见误解**
- ❌ **node_modules 要提交到 Git** —— 不要，它几千个文件、体积巨大，package.json 里记了版本号，别人 clone 后跑 `npm install` 就会重新生成。`.gitignore` 里已经默认排除了它。
- ❌ **改了代码要重启 dev 服务器** —— 不用，Vite 会监听文件变化自动热更新；只有装新依赖才需要重启。
- ❌ **`src/assets` 里的图片和 `public/` 里一样** —— 不一样。assets 里的图会被 Vite 构建处理（加 hash、压缩），public/ 里的文件原样拷贝。小图标放 assets，大文件放 public。

```
exam-system/
├── index.html         # 页面入口，里面有挂载点 <div id="app">
├── package.json       # 项目元信息 + 依赖清单 + 命令脚本（≈ pom.xml）
├── package-lock.json  # 依赖版本锁定文件（别手改）
├── vite.config.js     # Vite 构建配置（≈ application.yml，初期不用动）
├── .gitignore         # Git 忽略规则（node_modules 已经在里面）
├── node_modules/      # npm install 装下来的依赖库（≈ Maven 本地仓库副本）
└── src/
    ├── main.js        # 创建应用、注册路由、挂载（≈ main 方法入口）
    ├── App.vue        # 整体布局（顶栏 + 导航 + 内容区）
    ├── views/         # 每个路由一页，如 ExamList.vue、ExamDetail.vue
    ├── components/    # 可复用小组件（后续单元用，本单元先空着）
    ├── assets/        # 静态资源（图片、字体），会被构建处理
    └── router/
        └── index.js   # 路由表（≈ Spring 的 @RequestMapping 集中配置）
```

> **后端类比**：`src/main.js` ≈ Spring Boot 里那个带 `public static void main` 的启动类；`src/router/index.js` ≈ 你写的 `WebMvcConfigurer` 配置类。

---

### 4 · 挂载点：index.html 与 main.js

**是什么**
`index.html` 里有一个空的 `<div id="app">`，Vue 启动后会把整个应用塞进这个 div。`main.js` 是入口 JS，负责"创建应用 → 注册插件 → 挂载"。

**为什么**
浏览器本来只会渲染静态 HTML。Vue 是一个"接管 DOM"的框架——它需要一个明确的根节点作为殖民地，所有动态内容都在这个节点内部渲染，节点外的东西它不管。

**常见误解**
- ❌ **挂载点必须叫 `#app`** —— 不一定叫这个名字，但 index.html 里的 `<div id="app">` 和 main.js 里的 `.mount('#app')` 必须对得上，一个字都不能差。把 div id 改成 root 却忘了改 mount，页面就一片空白。
- ❌ **可以挂到 `<body>` 上** —— 不要，挂到一个独立 div 里，避免 Vue 接管后和浏览器默认样式打架。
- ❌ **`#app` 里原来写的内容会保留** —— 不会，挂载点里的初始 HTML 会被 Vue 模板完全替换掉。

```html
<!-- index.html -->
<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8" />
    <title>在线考试系统</title>
  </head>
  <body>
    <!-- Vue 应用最终挂载到这个 div，它就是整个页面的根 -->
    <div id="app"></div>
    <!-- 入口 JS：Vue 从这里接管 #app -->
    <script type="module" src="/src/main.js"></script>
  </body>
</html>
```

```js
// src/main.js
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// createApp(App) 创建应用实例；.use(router) 装上路由插件；.mount('#app') 挂到挂载点
createApp(App).use(router).mount('#app')
```

```js
// 进阶：链式挂多个插件
const app = createApp(App)
app.use(router)
// app.use(createPinia())   // 以后加插件就这一行
app.mount('#app')
```

> **后端类比**：`mount('#app')` ≈ 你在 Spring Boot 里 `run()` 那一下——调用之后，框架才正式开始干活。挂载之前 import 的那些模块，都还只是"准备好了但没启动"。

**LIVE 演示 · 挂载点匹配检查**
> 交互说明：改 index.html 里的 div id（app / root / appp）与 main.js 里 mount 的选择器，两者一致则渲染正常，不一致则控制台报 `mount target selector returned null`，页面一片空白。

---

### 5 · .vue 单文件组件（SFC）三段式

**是什么**
每个 `.vue` 文件就是一个组件，里面固定三段——`<template>` 写结构、`<script>` 写逻辑、`<style>` 写样式。三段在同一个文件里，内聚。

**为什么**
后端 Controller 文件里通常同时有路由注解、业务逻辑、返回视图，是"一个类管一件事"。前端把一个页面的结构/逻辑/样式塞在一个 `.vue` 里，也是"一个组件管一件事"，找东西不用跳三个文件。

**常见误解**
- ❌ **三段顺序必须固定** —— 不强制，但惯例是 template → script → style，照着写别人看得顺。
- ❌ **`<style scoped>` 里写的样式全局生效** —— 不是，scoped 表示只对当前组件生效，别组件的同名 class 不受影响（下一单元细讲）。

```vue
<!-- HelloWorld.vue -->
<template>
  <!-- 结构：这页面长什么样 -->
  <div class="hello">
    <h2>{{ msg }}</h2>
  </div>
</template>

<script setup>
// 逻辑：这个组件有什么数据、什么方法
const msg = '你好，考试系统'
</script>

<style scoped>
/* 样式：这个组件长什么样 */
.hello { padding: 20px; }
</style>
```

| SFC 区块 | 作用 | 后端类比 |
|---|---|---|
| `<template>` | 页面结构（HTML） | Thymeleaf / JSP 模板片段 |
| `<script setup>` | 数据和方法（JS） | Controller / Service 方法体 |
| `<style scoped>` | 样式（CSS） | 该页专属的主题样式表 |

> **后端类比**：一个 `.vue` 文件 ≈ 后端的一个 `@Controller` 类 + 它对应的那个 xxx.html 模板 + 它专属的 CSS 皮肤，三件套打包在一起。

---

### 6 · 路由：地址 ↔ 页面组件 的映射

**是什么**
后端路由是"URL → Controller 方法"，前端路由是"URL → 页面组件"。浏览器地址栏变成 `/exam/1`，页面就把 `ExamDetail.vue` 渲染出来，不刷新整页。

**为什么**
传统多页应用（MPA）每次点链接浏览器都要重新拉一个 HTML、重新执行所有 JS，白屏一下。SPA（单页应用）把所有页面组件提前加载好，切页只换中间那块内容，秒切。

**常见误解**
- ❌ **配了路由表，页面就自动会切换** —— 还差一步，必须在 App.vue 里放 `<router-view />` 当出口，否则路由匹配上了也没地方渲染。
- ❌ **路由路径随便写** —— path 前面必须带 `/`，否则会被当成相对路径拼接，跳转行为很奇怪。
- ❌ **路由表顺序无所谓** —— 有通配路由（404）时，通配必须放最后，否则会把前面的都吃掉。

```bash
npm install vue-router@4
```

```js
// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import ExamList from '../views/ExamList.vue'
import ExamDetail from '../views/ExamDetail.vue'

const router = createRouter({
  history: createWebHistory(),   // History 模式，URL 长得像后端路由 /exam/1
  routes: [
    { path: '/',        name: 'exam-list',   component: ExamList },
    { path: '/exam/1',  name: 'exam-detail', component: ExamDetail }
  ]
})

export default router
```

```js
// 进阶：带名字 + 懒加载
const routes = [
  { path: '/',        name: 'exam-list',   component: ExamList },
  { path: '/exam/1',  name: 'exam-detail', component: ExamDetail },
  // About 页不常用，动态 import 按需加载，首屏不会把它的 JS 包打进去
  { path: '/about',   name: 'about',       component: () => import('../views/About.vue') }
]
```

| 模式 | URL 长相 | 后端配合 | 本项目用 |
|---|---|---|---|
| `createWebHistory()` | `/exam/1` | 上线时后端要配 fallback，否则刷新 404 | 默认用这个 |
| `createWebHashHistory()` | `/#/exam/1` | 不用配，`#` 后面的不发服务器 | 快速部署图省事时用 |

> **后端类比**：`routes` 数组 ≈ Spring Boot 里你在 `@Configuration` 类里手写的路由注册表；`component` 字段 ≈ 那个 URL 要调到哪个 Controller。区别是后端 Controller 方法返回 JSON/视图名，前端 component 直接就是一个 `.vue` 组件对象。

---

### 7 · App.vue 布局：router-link 与 router-view

**是什么**
`App.vue` 是整个应用的外壳。它里面写死不变的部分（顶栏、侧边导航），再放一个 `<router-view />` 作为"当前页内容"的占位。

**为什么**
所有页面共享同一个顶栏和导航，如果每个页面组件都复制一遍顶栏代码，以后改顶栏要改 N 个文件。放在 App.vue 里写一次，全局生效。

```vue
<!-- App.vue -->
<template>
  <header class="topbar">在线考试系统</header>

  <nav class="nav">
    <!-- router-link 最终渲染成 <a>，但 Vue 拦截点击，不刷新整页 -->
    <router-link to="/">考试列表</router-link>
    <router-link to="/exam/1">开始考试</router-link>
  </nav>

  <!-- router-view：当前 URL 对应的组件就渲染在这里 -->
  <main class="content">
    <router-view />
  </main>
</template>
```

```diff
<!-- ❌ 用原生 a，点了浏览器整页刷新 -->
<a href="/exam/1">进入考试</a>

<!-- ✅ 用 router-link，SPA 内跳转，不刷新 -->
<router-link to="/exam/1">进入考试</router-link>
```

> 两者视觉上都是蓝底下划线的链接，但行为天差地别：`<a href>` 触发浏览器默认导航重新下载 HTML；`<router-link>` 被 Vue 拦截，只换局部组件。

**LIVE 演示 · SPA 切页演示**
> 点导航只换中间内容，地址栏跟着变；旁边那个"原生 a"会整页刷新（演示中只弹提示，不真的刷新）。
> 演示路由：`/` 考试列表 · `/exam/1` 开始考试 · `/about` 关于

> **后端类比**：`<router-link>` ≈ 你在 Thymeleaf 里写的 `th:href="@{/exam/1}"`，但区别是 Thymeleaf 是服务端渲染切页，router-link 是前端切页不回服务器。

---

### 8 · SPA vs MPA：先搞清楚你在写什么

**是什么**
- **MPA（多页应用）**：传统网站——每点一个链接浏览器都重新下载一个 HTML。
- **SPA（单页应用）**：Vue 这种——第一次加载时把整个应用的 JS 全拉下来，之后切页只换局部 DOM，不回服务器要 HTML。

**为什么**
后端同学做的传统 Spring Boot + Thymeleaf 就是 MPA。本项目用 vue-router 就是 SPA。理解这个区别，你才能明白为什么"用 `<a href>` 整页刷新"在 SPA 里是反模式。

| 维度 | MPA（传统多页） | SPA（Vue 单页） |
|---|---|---|
| 切页时 | 浏览器重新请求 HTML，白屏一下 | 只换局部 DOM，秒切 |
| 路由在哪 | 后端 Controller | 前端 vue-router |
| 状态保持 | 切页就丢（要存 session/localStorage） | 组件内状态天然保留 |
| 首屏速度 | 快（只下一个页） | 稍慢（要下整个应用 JS） |
| 适合场景 | 内容站、SEO 敏感站 | 后台管理系统、本项目这种工具型应用 |

> **后端类比**：你做过的管理后台如果是 MPA，每次点菜单页面都闪一下；换成 Vue SPA 后就不闪了，但代价是第一次打开要多等一小会加载 JS。本项目是考试系统，工具型，SPA 体验明显更好。

---

### 9 · HTML 结构基础（写死假数据）

**是什么**
页面骨架直接写在 `.vue` 的 `<template>` 里，标签和普通 HTML 一模一样——`<h2>`、`<ul>`、`<li>`、`<p>`、`<a>` 随便用。

**为什么**
后端同学写过 Jinja2 模板，这里手感几乎一样。区别只是模板里现在先写死假数据，后面单元再用 JS 循环渲染。

**常见误解**
- ❌ **`<template>` 必须只能有一个根元素** —— Vue 3 支持多根节点（Fragment），但刚开始写建议包一层 `<div>`，结构清晰。
- ❌ **class 属性不能用** —— 可以用，和普通 HTML 一模一样；只是后续单元会教你用 `:class` 动态绑。
- ❌ **HTML 标签要全小写带斜杠闭合** —— HTML 不像 XML 那么严格，但 `.vue` 的模板建议规范闭合，可读性好。

```vue
<!-- src/views/ExamList.vue（先写死假数据） -->
<template>
  <div class="page">
    <h2>我的考试</h2>
    <ul class="exam-list">
      <li class="exam-item">
        <h3>计算机基础</h3>
        <p>共 20 题 · 满分 100</p>
        <router-link to="/exam/1">进入考试</router-link>
      </li>
      <li class="exam-item">
        <h3>JavaScript 入门</h3>
        <p>共 15 题 · 满分 75</p>
        <router-link to="/exam/2">进入考试</router-link>
      </li>
    </ul>
  </div>
</template>
```

```vue
<!-- ExamDetail.vue 先放占位页 -->
<template>
  <h2>试卷页（后面单元会在这里渲染题目、做答题）</h2>
</template>
```

| 标签 | 用途 | 后端直觉 |
|---|---|---|
| `<header>` | 页头 / 区块头 | 页面顶部那块 |
| `<nav>` | 导航条 | 菜单 |
| `<main>` | 主体内容区 | 正文 |
| `<footer>` | 页脚 | 底部版权 |
| `<ul>` / `<li>` | 无序列表 | 一条条的列表 |
| `<h1>`~`<h6>` | 标题层级 | 一级标题到六级标题 |

> 这些标签和 `<div>` 渲染出来长得一样（都是块级盒子），但语义化写有利于后续 SEO 和无障碍，本项目先养成习惯。

---

### 10 · ES Module：import / export 基础

**是什么**
Vue 工程里所有 JS 文件都按 ES Module 规范组织——一个文件 export 导出东西，另一个文件 import 引入。这是浏览器原生的模块机制，不用像老式 `<script>` 那样把所有 JS 按顺序堆在 HTML 里。

**为什么**
后端同学写 Java 也懂 `import com.example.QuestionDO`——类要 import 才能用。前端 ES Module 一模一样：`import ExamList from '../views/ExamList.vue'`，别的文件导出的组件你才能用。

```js
// 导出：router/index.js 里
export default router   // 默认导出，一个文件只能有一个 default

// 导入：main.js 里
import router from './router'   // 对应 default，名字随便起
```

| 写法 | 导出端 | 导入端 |
|---|---|---|
| 默认导出 | `export default router` | `import router from './router'` |
| 命名导出 | `export const foo = 1` | `import { foo } from './x'` |

> 本项目路由、App 都是默认导出。后续组件会用到命名导出，先认识。

> **后端类比**：`import` ≈ Java 的 import 语句；`export default` ≈ 你那个类本身就是要被别人用的主类。

---

## 03 常见坑与答疑

点开每一条看现象、原因和正确做法。这些都是后端同学第一天最容易踩的。

### 坑 1 · npm create vite 报错或卡住

- **现象**：敲完命令半天不动，或者蹦一堆红错。
- **为什么**：三种情况：① Node 版本太低（Vite 5+ 需要 Node 18 以上，跑 `node -v` 看一眼）；② npm 默认镜像在国外，拉包慢/超时；③ npm 缓存损坏。
- **正确做法**：

```bash
node -v    # 先确认 node 版本 >= 18
npm create vite@latest exam-system -- --template vue --registry=https://registry.npmmirror.com
npm cache clean --force   # 还卡住就清缓存重来
```

### 坑 2 · 路由配了但页面一片空白

- **现象**：路由表写了，地址栏 URL 也变了，但页面啥也不显示。
- **为什么**：九成是下面三种之一：① App.vue 里忘了放 `<router-view />`，组件渲染到虚空；② 路由路径写错（漏了开头的 `/`）；③ 组件没有正确 import，import 进来是 undefined。
- **正确做法**：先开浏览器开发者工具 Console 看红色报错，照着报错名查；再确认 App.vue 里有 `<router-view />`；再确认路由表里的 component 字段 import 路径写对了（`../views/ExamList.vue`，别漏 `.vue` 后缀也别写错大小写——macOS 默认不区分大小写，但 Linux 部署会区分）。

### 坑 3 · `<a href>` 点了整页刷新白屏一下

- **现象**：列表里的"进入考试"点了之后，浏览器整个页面刷新，闪一下。
- **为什么**：你用的是原生 `<a href="/exam/1">`，浏览器把它当普通超链接处理，重新请求 HTML。
- **正确做法**：全站跳转一律用 `<router-link to="/exam/1">进入考试</router-link>`，让 Vue 拦截点击。

### 坑 4 · #app 挂载点和 mount('#app') 对不上

- **现象**：控制台报 `Failed to mount app: mount target selector "#app" returned null`。
- **为什么**：index.html 里的 div id 和 main.js 里 mount 的选择器字符串不一致。可能你把 div id 改成了 root，或者 mount 里写成了 `#appp`。
- **正确做法**：两边逐字符核对。`<div id="app">` 和 `.mount('#app')` 完全一致才行。

### 坑 5 · 装了路由库但 import router 报错

- **现象**：main.js 里 `import router from './router'` 报红，说找不到模块。
- **为什么**：你装了 vue-router 但没建 `src/router/index.js`，或者建了文件但文件名大小写不对（比如写成 `Router.js`）。
- **正确做法**：确认 `src/router/index.js` 真实存在，且文件末尾有 `export default router`。

### 坑 6 · 改了代码页面没反应

- **现象**：保存了 `.vue` 文件，浏览器页面纹丝不动。
- **为什么**：① dev 服务器没在跑（终端关了）；② 改的是 index.html，Vite 对这个文件的热更新有时需要手动刷新一次；③ 浏览器开了别的标签页，你看的是旧实例。
- **正确做法**：先看终端 `npm run dev` 还在不在跑；再手动刷新一次浏览器；确认浏览器地址栏端口和终端打印的一致。

### 坑 7 · 路由路径大小写 / 拼写不一致

- **现象**：`<router-link to="/ExamList">` 点了之后 404 或白屏。
- **为什么**：路由表里写的是 `/exam-list`，你 link 里写成了 `/ExamList`——URL 区分大小写。macOS 本地开发不敏感，部署到 Linux 服务器上就直接 404。
- **正确做法**：路径一律小写、单词用短横线分隔（kebab-case），路由表和 router-link 两边逐字符对齐。

### 坑 8 · npm install 报 ERESOLVE 依赖冲突

- **现象**：`npm install` 报一串 `ERESOLVE unable to resolve dependency tree`。
- **为什么**：npm 7+ 对依赖版本冲突检查更严，有时候是 lock 文件和 package.json 不一致。
- **正确做法**：

```bash
rm -rf node_modules package-lock.json
npm install
# 还不行再试：
npm install --legacy-peer-deps
```

### 坑 9 · 改了 router 文件没生效

- **现象**：路由表加了新路由，页面还是 404。
- **为什么**：Vite 对路由表这种 JS 文件热更新有时不彻底，或者你改完忘了保存。
- **正确做法**：先保存文件；再不行手动刷新浏览器；还不行就停掉 `npm run dev` 重启。

### 坑 10 · 终端占用了端口

- **现象**：`npm run dev` 报 `Port 5173 is already in use`。
- **为什么**：之前跑的 dev 服务器没关干净，占着 5173。
- **正确做法**：要么在终端 `Ctrl+C` 关掉旧进程再启；要么让 Vite 自动换端口（它会自动试 5174、5175）；要么显式指定 `--port 5200`。

### 坑 11 · 看不懂浏览器报错怎么办

- **现象**：控制台蹦一堆红错，英文看不懂。
- **为什么**：前端报错信息习惯和后端不同，但关键词是通用的。
- **正确做法**：报错信息里找这几个关键词——`is not defined`（变量没定义）、`Cannot find module`（import 路径错）、`Failed to mount`（挂载点问题）、`404`（路由没配）。把这几个词对着上面的坑查，基本能定位。

---

## 04 随堂练习

### 基础练习

1. 浏览器打开 `http://localhost:5173`，确认能看到顶栏和"我的考试"列表。
2. 点击导航的"考试列表"和"开始考试"，确认地址栏 URL 变化、页面内容随之切换。
3. 在 `ExamList.vue` 里再加一条考试假数据（自己想个科目名），保存后看页面是否自动多一条。
4. 把 `ExamDetail.vue` 里的占位文字改成你自己的一句话，确认热更新生效（保存即看到变化）。
5. 打开 `package.json`，把 `name` 字段改成你喜欢的工程名，保存后看终端有没有报错（这个字段不影响运行，认识一下即可）。

### 进阶练习

6. 自己加一个 `/about` 页面：新建 `src/views/About.vue`（随便写两句介绍），在路由表加一条 `{ path: '/about', name: 'about', component: About }`，再在 App.vue 导航里加一个 `<router-link to="/about">关于</router-link>`。
7. 把列表里所有 `<a href>` 替换成 `<router-link to>`，点"进入考试"观察地址栏——确认没有整页刷新（网络面板里没有新的 HTML 文档请求）。
8. 故意把 App.vue 里的 `<router-view />` 删掉，刷新页面看会怎样，理解 router-view 的作用；看完记得加回来。
9. 给 `/about` 路由配一个懒加载写法 `component: () => import('../views/About.vue')`，保存后打开浏览器网络面板，点"关于"时观察 About 的 JS 是不是按需才加载。

---

## 05 挑战题

### 挑战 1 · 进行中 / 已结束状态标签（先写死）

- **题干**：给考试列表每条加一个状态标签——"计算机基础"标成"进行中"，"JavaScript 入门"标成"已结束"。先写死文字即可，样式和条件展示留到后续单元。
- **提示**：在每条 `<li>` 里加一个 `<span class="tag">进行中</span>`，class 先取个能区分的名字（比如 `tag-doing` / `tag-done`）。
- **参考思路**：不用想动态逻辑，就是在每条 li 内部、`<h3>` 旁边塞一个 `<span>`，文字先硬编码。后续学了 `v-if` 再根据状态字段决定显示哪个。

### 挑战 2 · 动态路由 /exam/:id 读出参数

- **题干**：把路由表写死的 `/exam/1`、`/exam/2` 改成一条通配路由 `/exam/:id`，并在 `ExamDetail.vue` 里把这个 id 读出来显示在页面上（比如"正在进行第 1 场考试"）。
- **提示**：路由表里把 `{ path: '/exam/1', ... }` 改成 `{ path: '/exam/:id', ... }`；组件里用 `useRoute()` 拿到当前路由对象，`.params.id` 就是路径里那段参数。
- **参考思路**：
  - 路由表：`{ path: '/exam/:id', name: 'exam-detail', component: ExamDetail }`。
  - `ExamDetail.vue` 的 `<script setup>` 里：`import { useRoute } from 'vue-router'`，然后 `const route = useRoute()`，`route.params.id` 就是路径里传进来的 id（字符串类型，需要数字就 `Number(route.params.id)`）。
  - 模板里直接 `{{ route.params.id }}` 显示。链接改成 `<router-link to="/exam/1">` 和 `<router-link to="/exam/2">`，观察点不同链接时 `route.params.id` 的变化。

### 挑战 3 · 404 兜底页

- **题干**：用户手敲一个不存在的地址（比如 `/xxx`），现在页面空白。加一个"404 页面不存在"提示页。
- **提示**：路由表最后加一条通配路由 `{ path: '/:pathMatch(.*)*', component: NotFound }`，新建 `views/NotFound.vue` 写一句"页面走丢了"。
- **参考思路**：
  - 路由表最后一条必须是通配，放前面会把所有路由都吃掉。
  - `path: '/:pathMatch(.*)*'` 是 vue-router 4 的标准 404 写法。
  - `NotFound.vue` 里再加一个 `<router-link to="/">回首页</router-link>`，方便用户回来。

### 挑战 4 · 重定向

- **题干**：访问根路径 `/` 时自动跳到考试列表（现在 `/` 就是考试列表，所以这题主要是理解 redirect 写法）；以后如果首页路径改成 `/exams`，用 redirect 让旧链接不失效。
- **提示**：路由表里加一条 `{ path: '/', redirect: '/exams' }`，再把考试列表的 path 改成 `/exams`。
- **参考思路**：
  - `redirect` 字段直接写目标路径字符串即可，不需要 component。
  - 改完之后导航里所有 `to="/"` 的 router-link 都不用动，因为 redirect 会自动把 `/` 转到 `/exams`，地址栏最终显示 `/exams`。

---

## 06 验收点

下课核对：点一项打一项勾。

- [ ] 执行 `npm install && npm run dev` 能成功启动，浏览器控制台无报错。
- [ ] 首页 `/` 能看到顶栏、导航和考试列表。
- [ ] 点击导航能切换页面，地址栏 URL 与页面内容一致。
- [ ] `src/views/` 下有考试列表页和试卷占位页，路由表配置正确。
- [ ] 考试列表里每条都显示科目、题数、满分（假数据即可）。
- [ ] 全站跳转用的是 `<router-link>`，没有原生 `<a href>` 整页刷新（至少导航栏是）。
- [ ] App.vue 里有且仅有一个 `<router-view />` 出口。
- [ ] 改任何一个 `.vue` 文件保存后，浏览器页面自动热更新，无需手动刷新。
- [ ] `package.json` 里 dependencies 至少包含 `vue` 和 `vue-router`。
- [ ] 能独立新建一个 views 页面并在路由表注册成功。

---

## 07 本日指令速查

| 命令 / 写法 | 作用 |
|---|---|
| `npm create vite@latest <名> -- --template vue` | 创建 Vue 工程 |
| `npm install` | 安装 package.json 里声明的依赖 |
| `npm run dev` | 启动开发服务器（自动热更新） |
| `npm run dev -- --port 5200` | 指定端口启动 |
| `npm run build` | 打包生产产物（本单元先知道有这回事） |
| `npm install vue-router@4` | 安装路由库 |
| `npm cache clean --force` | 清 npm 缓存（装包出问题时用） |
| `createApp(App).use(router).mount('#app')` | 创建应用、注册路由、挂载到 #app |
| `createRouter({ history, routes })` | 创建路由实例 |
| `createWebHistory()` | 使用 History 模式的 URL（`/exam/1` 这种） |
| `createWebHashHistory()` | Hash 模式 URL（`/#/exam/1`，上线免配置） |
| `{ path: '/', component: Xxx }` | 路由表一条记录 |
| `{ path: '/exam/:id', component: Xxx }` | 带动态参数的路由 |
| `{ path: '/:pathMatch(.*)*', component: NotFound }` | 404 通配路由 |
| `{ path: '/old', redirect: '/new' }` | 重定向 |
| `component: () => import('../views/Xxx.vue')` | 路由懒加载（按需打包） |
| `<router-link to="/">` | 导航链接（SPA 内跳转，不刷新整页） |
| `<router-view />` | 当前路由组件的渲染出口 |
| `useRoute()` | 在组件里拿到当前路由对象（含 params） |
| `route.params.id` | 读出动态路由里的 `:id` 参数 |
| `<script setup> ... </script>` | SFC 的逻辑区块写法 |
| `<style scoped> ... </style>` | SFC 的样式区块（只作用于本组件） |

---

## 今日配套检查点工程

- 代码目录：`day1/代码/`
- 启动方式：

```bash
cd day1/代码
npm install
npm run dev
```

- 该工程已实现本日全部教学点：可启动的 Vue 工程骨架 + 路由导航 + 考试列表首页。

> 本单元小结：本单元干的事，相当于把 Spring Boot 工程初始化好、配好 Controller 路由、写好首页和 About 两个 Controller。区别只是前端跑在浏览器里，没有服务器进程——Vite 那个 dev server 只是帮你本地预览，真正上线后静态文件扔到任何 CDN 都行。
