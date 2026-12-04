---
title: "Week-09 Vue前端（两周前端课）"
date: 2026-10-08
tags:
  - 课程
  - vue
aliases:
  - 两周Vue前端课
---
# Week-09 Vue前端（两周前端课）

> 课程定位：面向后端同学的两周 Vue 前端课。第 1 周做《在线考试系统》，第 2 周做《AI 模型实验管理平台》，D1–D10 逐日推进。
> 复习权威结构是 [[Vue前端-知识-BASE]]——本笔记只做编排层，知识一律消费 BASE 表，不内联复制。
> 原料引用：[[两周 Vue 前端课-讲义]]（D1–D10 全览 + 指令速查）、[[Vue 项目一 Day1 项目骨架（Vite 路由 SFC SPA）]]（Day1 详讲，后端类比视角）、[[Vue 项目二 Day7 组件化改造（props emit slot）]]（Day7 详讲）、[[2026-10-08 Vue 课堂笔记整理]]（课堂截图转写稿）。
> 教师侧资料包：`~/Desktop/Vue前端/day1–day10`（每天一份 `讲义.md` + 课件 HTML + 配套工程 `代码/`），目前 Day1 / Day2 / Day7 已入库 `项目练习/`，其余日待蒸馏。

## 一、总览

![[Vue前端-知识-BASE#两周课 D1–D10 知识地图]]

## 二、第一阶段：工程骨架与三件套基础（D1–D2）

目标：一条命令把 Vue 工程跑起来，看懂每个文件的角色，做出可点击导航切换的考试列表首页。

先建坐标系——后端类比：

![[Vue前端-知识-BASE#工程与配置类比（Day1）]]

![[Vue前端-知识-BASE#概念类比（课程总览 + Day1）]]

再补三件套基础（HTML / CSS / JS）：

![[Vue前端-知识-BASE#HTML 语义标签速查]]

![[Vue前端-知识-BASE#挂载点与 DOM 接管]]

![[Vue前端-知识-BASE#CSS 盒模型比较（content-box vs border-box）]]

![[Vue前端-知识-BASE#display 体系速查]]

课堂实例见 [[2026-10-08 Vue 课堂笔记整理]]（npm 工程构建流程、SFC 三段式板书、选择器与盒模型速写）。

D2 布局与动态类名（2026-10-09 课）：

![[Vue前端-知识-BASE#复合属性与多值简写速查]]

![[Vue前端-知识-BASE#flex 布局速查]]

![[Vue前端-知识-BASE#卡片化与悬停三件套]]

![[Vue前端-知识-BASE#列表样式 list-style 速查]]

![[Vue前端-知识-BASE#:class 绑定三写法]]

![[Vue前端-知识-BASE#ref 响应式速查]]

![[Vue前端-知识-BASE#scoped 样式隔离机制]]

![[Vue前端-知识-BASE#CSS 颜色值写法]]

JS 基础与选择器（三件套补完，含 AI 会话消化）：

![[Vue前端-知识-BASE#var / let / const]]

![[Vue前端-知识-BASE#函数写法速查（普通函数 vs 箭头函数）]]

![[Vue前端-知识-BASE#CSS 选择器与优先级速查]]

![[Vue前端-知识-BASE#CSS 长度单位与常用函数速查]]

![[Vue前端-知识-BASE#元素尺寸 API 与包含块]]

![[Vue前端-知识-BASE#flex 容器与项目属性补齐速查]]

![[Vue前端-知识-BASE#flex 常见坑与布局套路]]

![[Vue前端-知识-BASE#概念类比（Day2：CSS 与动态绑定）]]

课堂实例见 [[2026-10-09 Vue 课堂笔记整理]]（flex 页面外壳、胶囊导航、圆头像、404 通配 + meta、卡片三件套、:class 三写法与导航高亮、课堂 canvas [[2026-10-09 Vue Day2 盒模型与class绑定 课堂笔记.canvas]]）。

## 三、第二阶段：数据驱动与交互（D3–D5）

目标：列表页美化（v-bind / v-if / v-show）→ 题目页（JS 数据 + v-for）→ 答题交互（@click + 选中反馈）→ 提交判分（v-model / computed / v-if / v-else）。

![[Vue前端-知识-BASE#模板指令速查]]

![[Vue前端-知识-BASE#v-if vs v-show]]

![[Vue前端-知识-BASE#v-for 专题]]

晚间预习（2026-10-09）：嵌套遍历与空数据分支（D3 前置）

![[Vue前端-知识-BASE#v-for 嵌套与空数据分支套路]]

![[Vue前端-知识-BASE#computed 计算属性]]

D5（2026-10-13 课）：原生表单 → v-model → axios 三层封装 → dev 代理 → async/await → 存储。实际进度超前讲义计划（表单与接口联调 D5 已开课）。

![[Vue前端-知识-BASE#表单默认提交行为速查]]

![[Vue前端-知识-BASE#v-model 表单绑定速查]]

![[Vue前端-知识-BASE#Axios / 跨域 / token]]

![[Vue前端-知识-BASE#vite dev 代理配置速查]]

![[Vue前端-知识-BASE#比较视角：Fetch vs Axios]]

![[Vue前端-知识-BASE#比较视角：原生 form 控件 vs div 模拟]]

![[Vue前端-知识-BASE#比较视角：localStorage vs sessionStorage]]

课堂实例见 [[2026-10-13 Vue 课堂笔记整理]]（D5 原生 form 全套控件、v-model 改造、axios 实例/双拦截器/API 分层、vite 代理前缀解耦、async/await、localStorage/sessionStorage）。

D5 作业复盘（2026-10-13 晚间）：从零接通 exam-system-1013 四步闭环（登录 → 列表 → 答题 → 提交），HttpOnly Cookie 方案与拦截器拆信封实战。

![[Vue前端-知识-BASE#Axios / 跨域 / token]]

课堂实例见 [[2026-10-13 晚间作业复盘 课堂笔记整理]]（四步闭环关键决策、踩坑 9 则、状态机三态、axios 参数位置、登录态两种口径对比）。

D6（2026-10-14 课，进度超前讲义）：computed 原理深挖 → 数组方法 toggle → 路由模块化与全局守卫 → CSS position → Ant Design Vue 接入 → watch 全选联动。

![[Vue前端-知识-BASE#computed 计算属性]]

![[Vue前端-知识-BASE#JS 数组方法速查]]

![[Vue前端-知识-BASE#watch 侦听器速查]]

![[Vue前端-知识-BASE#vue-router 速查]]

![[Vue前端-知识-BASE#CSS position 速查（D6）]]

![[Vue前端-知识-BASE#组件库接入速查（Ant Design Vue，D6）]]

课堂实例见 [[2026-10-14 Vue 课堂笔记整理]]（computed 缓存与纯函数纪律、多选 push/filter toggle、beforeEach 登录校验、fixed 顶栏与 calc、Antd 三种注册、watch 全选/半选联动）。

## 四、第三阶段：表单与组件化（D6–D7）

目标：新建模型表单（HTML 表单 + v-model + 组件库接触）→ 组件化改造（props / emit + slot + 组件库原理）。

![[Vue前端-知识-BASE#组件通信 props / emit / slot]]

![[Vue前端-知识-BASE#slot 插槽速查（D7）]]

![[Vue前端-知识-BASE#组件库原理与选型（D7）]]

![[Vue前端-知识-BASE#defineExpose 与自定义 v-model 速查（D7）]]

D7（2026-10-15 课）组件化改造：把重复卡片抽成组件 → 默认插槽 → 具名插槽（含默认兜底与 `$slots`）→ 作用域插槽（IDE 悬停 `SlotProps` 提示层）→ props / emit 单向数据流 → 组件库原理与选型 → `defineExpose` 与自定义 v-model。课堂检查任务"登录弹窗卡片是否由 slot 相关知识点构成"实测结论为**是**（`el-dialog` 壳 + `<template #footer>` 具名插槽 + 子表单 `:loading` props / `@submit` 自定义事件 + ref 调 `reset()`）。

课堂实例见 [[2026-10-15 Vue 课堂笔记整理]]（三图实证：默认 / 具名插槽与 Antd 表单使用侧；插槽命名单侧不一致存疑；组件通信断链三查清单；登录弹窗卡片实测）与教师侧讲义详讲 [[Vue 项目二 Day7 组件化改造（props emit slot）]]。

D3–D4 交互与通信（2026-10-10/12 课）：

![[Vue前端-知识-BASE#生命周期钩子速查（Composition API）]]

![[Vue前端-知识-BASE#事件修饰符与按键别名速查]]

![[Vue前端-知识-BASE#声明式 vs 编程式导航]]

![[Vue前端-知识-BASE#路径别名配置（vite + tsconfig 成对）]]

课堂实例见 [[2026-10-10 Vue 课堂笔记整理]]（D3 列表三态、StatusBadge 查表重构、嵌套 v-for 题目页）、[[2026-10-12 Vue 课堂笔记整理]]（D4 事件修饰符、生命周期、emit 父子通信闭环）

表单与可访问性（D6 前置，AI 会话消化）：

![[Vue前端-知识-BASE#表单控件与属性速查]]

![[Vue前端-知识-BASE#原生 HTML 校验 vs JS 自定义校验]]

![[Vue前端-知识-BASE#可访问性底线速查（WCAG AA）]]

## 五、第四阶段：工程化收尾（D8–D10）

目标：后台整体布局（嵌套路由 + Element Plus）→ 接口联调（Axios + Pinia + 跨域 / token）→ 打包部署 + 答辩。

![[Vue前端-知识-BASE#vue-router 速查]]

![[Vue前端-知识-BASE#路由路径传参：Spring vs Vue]]

![[Vue前端-知识-BASE#Pinia 状态]]

![[Vue前端-知识-BASE#Axios / 跨域 / token]]

![[Vue前端-知识-BASE#静态文件与缓存]]

![[Vue前端-知识-BASE#打包与部署]]

## 六、比较视角总复习（面试向）

![[Vue前端-知识-BASE#SPA vs MPA]]

![[Vue前端-知识-BASE#SPA 性能与 Web Vitals（2024–2026 新视角）]]

![[Vue前端-知识-BASE#客户端渲染 vs SSR（SEO 视角）]]

![[Vue前端-知识-BASE#JS vs TS]]

![[Vue前端-知识-BASE#JSX vs TSX]]

关联问答：`2026-10-08 前端与Java综合问答` AI 会话（已消化，原文档已不在库中）——SOLID 五大原则、v-for、Tomcat 前后端分离打包、静态文件知识体系、SPA SEO 难点、TypeScript 优势八连问。

## 七、口诀与易错点

![[Vue前端-知识-BASE#口诀集]]

![[Vue前端-知识-BASE#易错点清单（⚠️）]]

## 八、待确认清单

- ~~`var / let / const` 区别~~ → **已关闭**（2026-10-09 消化 AI 会话入 BASE「var / let / const」表，含作用域/提升/TDZ/锁绑定语义）
- `pnpm` / `yarn` 与 `npm` 的实现差异（node_modules 结构、锁文件、速度；BASE「npm / pnpm / yarn」表仍标待确认）
- 导航守卫细节（原料仅提名词，未展开；BASE「vue-router 速查」表仍标待确认）
