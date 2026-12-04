---
title: "Vue 项目二 Day9 接口联调"
date: 2026-10-15
tags:
  - 项目
  - vue
---
# Day 9 · 接口联调（Axios + Pinia + 跨域 / token）

> 项目二 · AI 模型实验管理平台 · Day9（第 4 单元）
> 配套工程：`day9/代码` · 先按该目录 README 启动 mock 后端，再 `npm install && npm run dev`
> 来源：教师侧讲义 `Desktop/Vue前端/day9/讲义.md`。入库整理口径——加 frontmatter、保留原段落与代码、坑点另加一张速查表、练习 / 挑战 / 验收清单原样保留。

---

## 写在前面：后端同学先对个坐标

本单元把页面上的假数据换成真后端接口——前端发请求 ≈ 你在 Postman 里调自己的接口，只不过这次是浏览器在调，还要处理跨域、token、错误这三件套。

| 前端 | 后端类比 |
|---|---|
| 写死的假数据 | 单元测试 / 桩服务里的 mock 数据 |
| 浏览器发 Axios 请求 | 你在 Postman 里填 method、URL、headers、body 点 Send |
| Axios | Python 的 `requests` 库 / Java 的 RestTemplate，只是跑在浏览器里 |
| `await axios.get('/api/models')` | 等后端响应回来再取响应体 |
| `Promise.all([...])` 并行请求 | `CompletableFuture.allOf(...)` 并行发两个远程调用 |
| Pinia 存 token | HttpSession / 全局配置中心——所有请求都要带的那把"钥匙" |
| `v-loading` 加载态 | 后端页面上"数据加载中"的 spinner |
| Vite 代理 | Nginx 网关转发：前端以为在同源 5173，其实转到 8080 |
| Axios 拦截器 | Servlet Filter / Spring Interceptor——每个请求进出都过一道 |
| 响应拦截器统一处理 401 | Filter 校验 token 失败统一返回 401、统一跳登录 |

---

> 项目二第 4 单元。之前所有页面上的数据都是我们自己写死在 JS 里的假数据。本单元把它换成**真后端接口**：模型列表来自后端、新建模型是真的 POST 到后端、删改也走接口。
> 后端同学会非常有亲切感——你终于要和"自己写的那个服务"对话了。前端发请求 ≈ 你在 Postman 里调自己的接口，只是这次是浏览器在调，还要处理跨域、token、错误这三件套。

---

## 今日目标

- 会用 **Axios** 发 GET / POST / PUT / DELETE 请求，用 `await` 拿到后端返回的数据。
- 会用 **Pinia** 建一个全局状态，存 token 和用户信息（类比后端的 session）。
- 理解**跨域**：开发阶段用 Vite 代理解决；理解**鉴权**：用请求头带 token。
- 会做最基本的**错误处理**：请求失败有提示，token 过期有反应。
- 会用 Axios 拦截器统一加 token、统一处理 401，业务代码不重复写这些。

---

## 核心知识点

### 1. Axios：发 HTTP 请求，await 拿结果

#### 是什么

Axios 是前端最常用的 HTTP 库。它的调用方式和你在后端写 `restTemplate.exchange` / `requests.get` 几乎一样：指定方法、URL、参数，等它返回。`axios.get(...)` 返回一个 Promise，前面加 `await` 就能等它出结果。

#### 为什么用它而不是 fetch

浏览器原生有 `fetch`，但 Axios 多了几个实用能力：自动转 JSON、拦截器、请求取消、超时控制、兼容老浏览器。项目里统一用 Axios，业务代码写起来更省事。

#### 什么时候用

只要前端要和后端接口交互，就用 Axios。GET 拉列表、POST 新建、PUT 更新、DELETE 删除，一套方法全搞定。

#### 常见误解

- 误解一：`axios.get(url)` 直接返回数据。不对，它返回 Promise，要 `await` 才有数据。
- 误解二：`await` 在哪都能写。不对，`await` 只能用在 `async` 函数里。
- 误解三：请求失败会自动抛出，不用 catch。不对，不 catch 就是未捕获的 Promise 错误，控制台一片红。

> **后端同学先对个坐标**：Axios ≈ Python 的 `requests` 库 / Java 的 RestTemplate，只不过跑在浏览器里。你在 Postman 里填 method、URL、headers、body 点 Send，Axios 就是用代码做同一件事。

**基础写法：CRUD 四件套**

```vue
<script setup>
import { ref } from 'vue'
import axios from 'axios'

const list = ref([])
const loading = ref(false)

// GET：拉取模型列表
async function fetchModels() {
  loading.value = true
  try {
    // await：等后端返回，{ data } 就是后端响应体
    const { data } = await axios.get('/api/models')
    list.value = data        // 把后端返回的数组塞进响应式变量，表格自动刷新
  } catch (err) {
    console.error('拉取失败：', err)
  } finally {
    loading.value = false
  }
}

// POST：新建模型
async function createModel(form) {
  await axios.post('/api/models', form)  // 第二个参数就是请求体 JSON
  fetchModels()                          // 创建成功后重新拉列表
}

// PUT：更新某个模型（URL 带上 id）
async function updateModel(id, form) {
  await axios.put(`/api/models/${id}`, form)
}

// DELETE：删除某个模型
async function removeModel(id) {
  await axios.delete(`/api/models/${id}`)
  fetchModels()
}
</script>
```

**进阶写法：带查询参数 + 错误处理**

```js
// GET 带查询参数：?page=1&size=10&framework=pytorch
async function fetchModels({ page = 1, size = 10, framework = '' } = {}) {
  const { data } = await axios.get('/api/models', {
    params: { page, size, framework }  // axios 自动把这个对象拼成 query string
  })
  return data
}

// POST 带自定义 header
async function createModel(form) {
  const { data } = await axios.post('/api/models', form, {
    headers: { 'X-Custom-Header': 'xxx' }
  })
  return data
}
```

**实战片段：并行请求（Promise.all）**

```js
// 看板页要同时拉模型列表和任务列表，并行发两个请求，总耗时取较慢那个
async function fetchDashboardData() {
  loading.value = true
  try {
    const [modelsRes, tasksRes] = await Promise.all([
      request.get('/models'),
      request.get('/tasks')
    ])
    models.value = modelsRes
    tasks.value = tasksRes
  } finally {
    loading.value = false
  }
}
```

> **后端同学先对个坐标**：`Promise.all` 就像你后端用 `CompletableFuture.allOf(...)` 并行发两个远程调用——两个请求同时飞，谁慢等谁，总耗时比串行发省一半。

**实战片段：loading + 错误提示串起来**

```vue
<template>
  <el-table v-loading="loading" :data="list" border>
    <el-table-column prop="name" label="模型名称" />
  </el-table>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const list = ref([])
const loading = ref(false)

async function fetchModels() {
  loading.value = true
  try {
    const { data } = await axios.get('/api/models')
    list.value = data
  } catch (err) {
    ElMessage.error('拉取模型列表失败：' + (err.message || '网络错误'))
  } finally {
    loading.value = false
  }
}
</script>
```

> **后端同学先对个坐标**：`v-loading` 指令就像你后端页面上"数据加载中"的 spinner——请求没回来时盖一层半透明遮罩 + 转圈，回来后自动消失。`finally` 块无论成败都关 loading，和你后端 `try { ... } finally { conn.close() }` 一模一样。

**常见错误写法对比**

```js
// ❌ 错误：漏写 await，拿到的是 Promise 而不是数据
const data = axios.get('/api/models')
console.log(data)  // Promise { <pending> }，不是数组

// ✅ 正确：加 await
const { data } = await axios.get('/api/models')
```

```js
// ❌ 错误：没 catch，请求失败时控制台一片未捕获错误
async function fetchModels() {
  const { data } = await axios.get('/api/models')
  list.value = data
}

// ✅ 正确：try/catch 包起来
async function fetchModels() {
  try {
    const { data } = await axios.get('/api/models')
    list.value = data
  } catch (err) {
    console.error(err)
  }
}
```

关键点：
- GET 用 `axios.get(url)`；POST/PUT 第二个参数直接传 JS 对象，Axios 自动帮你转成 JSON 请求体。
- `await` 必须写在 `async` 函数里。
- `try / catch / finally`：成功用数据，失败记错误，最后无论成败都把 loading 关掉。

---

### 2. Pinia：全局状态（存 token / 共享数据）

#### 是什么

有些数据（比如登录后的 token、当前用户信息）很多页面都要用，不能每次从接口拉、也不能 props 一层层传。Pinia 就是 Vue 官方的"全局大仓库"，任何组件都能取、都能改。

#### 为什么需要它

token 这种东西：登录页要写、每个请求要带、顶栏要显示用户名、退出登录要清。如果用 props 传，要从 App → Layout → Header → Avatar 传三层，烦不胜烦。Pinia 让任何组件 `useUserStore()` 一行拿到。

#### 什么时候用

- 跨页面共享的少量数据：token、用户信息、权限、主题色。
- 不要把所有数据都塞 Pinia——列表数据、表单数据还是放组件本地 ref，用到了再拉。

#### 常见误解

- 误解一：Pinia 是数据库。不对，它只是内存里的 JS 对象，刷新页面就没了——所以要顺手写一份 `localStorage`。
- 误解二：Pinia 能代替后端。不对，它只是前端内存缓存，真数据还是来自接口。

> **后端同学先对个坐标**：Pinia ≈ 后端的 session / 全局配置中心——所有请求都要带的那把"钥匙"放在一个大家都能拿到的地方。你后端把 token 存在 HttpSession 里，前端就存在 Pinia + localStorage 里。

**基础写法：定义一个 user store**

```js
// src/stores/user.js
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  // state：全局状态
  const token = ref('')
  const username = ref('')

  // action：改状态的方法（相当于后端在 session 里 set 一下）
  function setToken(t) {
    token.value = t
    localStorage.setItem('token', t)  // 顺手存一份到浏览器，刷新页面不丢
  }

  function setUsername(name) {
    username.value = name
  }

  function logout() {
    token.value = ''
    username.value = ''
    localStorage.removeItem('token')
  }

  return { token, username, setToken, setUsername, logout }
})
```

**实战片段：应用启动时从 localStorage 恢复 token**

```js
// src/stores/user.js 里，初始化时读 localStorage
export const useUserStore = defineStore('user', () => {
  // 应用刚启动时，从 localStorage 把 token 读回来，避免刷新就掉线
  const token = ref(localStorage.getItem('token') || '')
  const username = ref(localStorage.getItem('username') || '')

  function setToken(t) {
    token.value = t
    localStorage.setItem('token', t)
  }
  // ... 同上
})
```

```vue
<!-- 任何组件里使用 -->
<script setup>
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
// 直接读 userStore.token，直接调 userStore.setToken('xxx')
// 模板里可以直接 {{ userStore.username }}
</script>
```

**在 main.js 里注册 Pinia**

```js
// src/main.js
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'

const app = createApp(App)
app.use(createPinia())  // ← 必须先注册，组件里 useStore 才能用
app.mount('#app')
```

关键点：
- 先在 `main.js` 里 `app.use(createPinia())` 注册一下才能用。
- token 存 Pinia 的同时写一份 `localStorage`，刷新页面后从 localStorage 恢复，不然一刷新就"掉线"。

---

### 3. 跨域与 token

#### 是什么

这是前后端联调最容易卡住的两个点：跨域（浏览器安全策略）和 token（鉴权）。

#### 跨域：为什么会被拦

浏览器有个安全策略：前端页面跑在 `http://localhost:5173`，直接请求 `http://localhost:8080`（后端）会被浏览器拦下——这叫跨域。开发阶段最省事的解法是用 **Vite 代理**：让 Vite 开发服务器做中间人，前端请求自己同源的 `/api`，Vite 再偷偷转发给后端。

> **后端同学先对个坐标**：Vite 代理 ≈ 你后端的 Nginx 网关转发——前端以为在和自己说话（同源 5173），其实 Vite 在背后把请求转给 8080。生产部署时再用 Nginx 做同样的转发。

**基础写法：vite.config.js 配代理**

```js
// vite.config.js
import { defineConfig } from 'vite'

export default defineConfig({
  server: {
    proxy: {
      // 凡是 /api 开头的请求，都转发到后端地址
      '/api': {
        target: 'http://localhost:8080',  // 后端真实地址
        changeOrigin: true
        // 如果后端接口不带 /api 前缀，可以把它剥掉
        // rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
```

这样前端代码里请求 `/api/models`，浏览器认为是同源（都是 5173），不拦；Vite 在背后把它转给 8080。生产部署时再用 Nginx 做同样的转发。

#### token 鉴权

**是什么**：后端接口一般要求在请求头里带 token 才放行。登录成功后后端返回一个 token，前端存起来，之后每个请求都带上。

```js
import axios from 'axios'
import { useUserStore } from '../stores/user'

async function fetchModels() {
  const userStore = useUserStore()
  const { data } = await axios.get('/api/models', {
    headers: {
      Authorization: `Bearer ${userStore.token}`  // 后端约定的鉴权头
    }
  })
  return data
}
```

**进阶写法：Axios 实例 + 请求拦截器（自动带 token）**

每个请求都手写 `headers` 太烦。Axios 支持"拦截器"——所有请求发出前自动过一道，统一加 token。

```js
// src/utils/request.js
import axios from 'axios'
import { useUserStore } from '../stores/user'

// 创建一个 Axios 实例，baseURL 统一前缀
const request = axios.create({
  baseURL: '/api',
  timeout: 10000  // 10 秒超时
})

// 请求拦截器：每次发请求前自动执行
request.interceptors.request.use((config) => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config  // 一定要 return config，不然请求发不出去
})

export default request
```

以后业务代码直接 `import request from './utils/request'` 再 `request.get('/models')`，token 自动带上，不用每个函数都写一遍。

> **后端同学先对个坐标**：拦截器 ≈ 你后端的 Servlet Filter / Spring Interceptor——每个请求进来都先过一道，统一加日志、统一鉴权、统一处理。Axios 拦截器就是浏览器版的 Filter，只不过是在"请求发出去之前"和"响应回来之后"各过一道。

**对照表：拦截器位置与作用**

| 拦截器 | 执行时机 | 典型用途 |
|---|---|---|
| `interceptors.request.use(fn)` | 请求发出前 | 加 token、加公共 header |
| `interceptors.response.use(fn)` | 响应回来后（成功） | 剥掉外层 data、统一日志 |
| `interceptors.response.use(fn, errFn)` | 响应回来后（失败） | 统一处理 401/500、弹错误提示 |

---

### 4. 错误处理

#### 是什么

请求不可能永远成功：网络断了、后端 500、token 过期 401……至少做到：失败有提示，401 统一跳登录。

#### 为什么要统一处理

每个业务函数都写一遍 `if (status === 401) { 跳登录 }`，10 个接口就写 10 遍。用响应拦截器统一处理，业务代码只管成功路径。

```js
// src/utils/request.js 追加响应拦截器
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

request.interceptors.response.use(
  (response) => {
    // 成功：直接返回 response.data，业务代码不用再解构
    return response.data
  },
  (error) => {
    const status = error.response?.status
    if (status === 401) {
      // token 过期：清登录态，跳登录页
      useUserStore().logout()
      window.location.href = '/login'
    } else if (status === 403) {
      ElMessage.error('没有权限访问该资源')
    } else if (status >= 500) {
      ElMessage.error('服务器开小差了，请稍后重试')
    } else {
      ElMessage.error(error.response?.data?.message || '请求失败')
    }
    return Promise.reject(error)  // 继续往外抛，让业务函数知道失败了
  }
)
```

**业务函数里就清爽了**

```js
import request from '../utils/request'

// 拦截器已经剥了一层 data，这里直接拿数组
export function fetchModels() {
  return request.get('/models')  // 返回的就是后端的 data 数组
}
export function createModel(form) {
  return request.post('/models', form)
}
```

关键点：401 一律按"登录过期"处理；其他错误统一弹一个提示，别让页面无声无息地坏掉。

---

### 5. 登录时序：先拿 token 再发业务请求（补充）

#### 是什么

登录页调 `/api/login`，后端返回 token，前端存 Pinia + localStorage，之后才能发业务请求。这个时序不能反。

```js
// src/stores/user.js 里加一个 login action
export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  // ...

  async function login(username, password) {
    // 调登录接口
    const { data } = await axios.post('/api/login', { username, password })
    // 后端返回 { token: 'xxx', username: 'xxx' }
    token.value = data.token
    username.value = data.username
    localStorage.setItem('token', data.token)
    localStorage.setItem('username', data.username)
  }

  return { token, username, login, logout }
})
```

```vue
<!-- 登录页组件 -->
<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const form = reactive({ username: '', password: '' })

async function onLogin() {
  try {
    await userStore.login(form.username, form.password)  // ① 先拿 token
    ElMessage.success('登录成功')
    router.push('/admin/models')                          // ② 再跳业务页
  } catch (err) {
    ElMessage.error('登录失败：账号或密码错误')
  }
}
</script>
```

> **后端同学先对个坐标**：这个时序就是你后端"先过 Filter 校验 token，再进 Controller"的前端版——只不过前端是"先调 login 拿到 token 存起来，之后请求拦截器自动带上"。顺序不能反：没 token 就发业务请求，后端直接 401。

---

## 常见坑与答疑

### 坑点速查表

| 坑 | 现象 | 正确做法 |
|:---|:---|:---|
| 坑 1：漏写 await | `list.value = data` 拿到的是 Promise，表格报 "data.map is not a function" | 所有 Axios 调用加 `await`，函数标 `async` |
| 坑 2：没 catch | 控制台报 "Uncaught (in promise)"，页面没反应 | 业务函数 try/catch；全局用响应拦截器统一 catch |
| 坑 3：拦截器里读不到 token | `useUserStore().token` 是空串，登录后明明存过 | 在拦截器函数**内部**调 `useUserStore()`，别在模块顶层调 |
| 坑 4：Vite 代理没生效 | Network 里请求仍打 `localhost:8080`，控制台报 CORS | 请求写相对路径 `/api/...`；改完 `vite.config.js` 重启 dev server；确认 target 端口一致 |
| 坑 5：store 在组件外使用报错 | "getActivePinia() was called but there was no active Pinia" | 函数内部调 `useStore()`，别在模块顶层调（同坑 3） |
| 坑 6：切页请求竞态 | 快速切模型时显示的是上一个模型的数据 | 用 `AbortController` 取消上一个未完成请求，或用"请求序号"忽略过期响应 |
| 坑 7：401 死循环跳登录 | 登录页加载时又请求 `/api/me` 又 401，又跳登录…… | 登录接口不带 token；401 拦截器里判断"已在登录页就不再跳" |
| 坑 8：超时设太短 | 慢接口被前端取消，报 "timeout of 3000ms exceeded" | 全局设合理值（10s），慢接口单独在请求配置里覆盖 |
| 坑 9：POST 体被序列化成 form | 后端收到空体，或 `Content-Type` 变成 form-urlencoded | POST 第二个参数直接传普通 JS 对象，别手动 stringify |
| 坑 10：刷新后 token 丢失 | 刷新浏览器后所有请求都 401 | 存 token 时顺手写 localStorage，启动时从 localStorage 恢复 |

### 坑 1：漏写 await，拿到 Promise 不是数据

**现象**：`const data = axios.get('/api/models')`，然后 `list.value = data`，表格报错"data.map is not a function"。

**为什么**：没 `await` 时拿到的是 Promise 对象，不是后端返回的数据。

**正确做法**：所有 Axios 调用都加 `await`，且函数要标 `async`。

```js
const { data } = await axios.get('/api/models')
```

### 坑 2：没 catch，控制台一片未捕获错误

**现象**：请求失败时，控制台报 "Uncaught (in promise)"，页面没反应。

**为什么**：Axios 请求失败会 reject Promise，不写 catch 就是未捕获错误。

**正确做法**：业务函数用 try/catch；全局用响应拦截器统一 catch。

```js
try {
  const data = await request.get('/models')
} catch (err) {
  // 拦截器已经弹过提示了，这里不用再弹
}
```

### 坑 3：拦截器里读不到 token（Pinia 还没初始化）

**现象**：请求拦截器里 `useUserStore().token` 是空字符串，但登录后确实存了。

**为什么**：`useUserStore()` 必须在 Pinia 注册之后才能调。如果拦截器在模块加载时就执行了 `useUserStore()`，那时 Pinia 还没 `app.use(createPinia())`。

**正确做法**：在拦截器函数**内部**调 `useUserStore()`，不要在模块顶层调。

```js
// ❌ 错误：模块加载时就调，Pinia 还没初始化
// const userStore = useUserStore()
// request.interceptors.request.use((config) => {
//   config.headers.Authorization = `Bearer ${userStore.token}`
// })

// ✅ 正确：在拦截器函数内部调，运行时 Pinia 已就绪
request.interceptors.request.use((config) => {
  const userStore = useUserStore()  // ← 放这里
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config
})
```

### 坑 4：Vite 代理没生效，浏览器还是报跨域错误

**现象**：配了 `vite.config.js` 的 proxy，但浏览器 Network 里看到请求还是打到了 `localhost:8080`，控制台报 CORS 错误。

**为什么**：常见原因有三个：
- 请求 URL 写的是 `http://localhost:8080/api/models`（绝对地址），不是 `/api/models`（相对路径）——代理只拦相对路径。
- 改完 `vite.config.js` 没重启 `npm run dev`，配置没生效。
- 后端没开 CORS 时，代理其实是解决方案；但如果代理没配对，浏览器就会直接报跨域。

**正确做法**：
- 请求 URL 一律写相对路径 `/api/models`，不要写 `http://localhost:8080`。
- 改完 `vite.config.js` 必须重启 dev server。
- 确认 `target` 端口和后端实际端口一致。

```js
// ✅ 前端代码里写相对路径
axios.get('/api/models')

// ❌ 错误：写死后端地址，绕过代理
// axios.get('http://localhost:8080/api/models')
```

### 坑 5：Pinia store 在组件外使用报错

**现象**：在 `utils/request.js` 里 `useUserStore()` 报错："getActivePinia() was called but there was no active Pinia"。

**为什么**：Pinia 要求在 `app.use(pinia)` 之后才能 `useStore()`。模块顶层代码在 app 启动前就执行了，那时还没 Pinia。

**正确做法**：在函数内部调 `useStore()`，不要在模块顶层调。和坑 3 是同一个道理。

```js
// ✅ 拦截器函数内部调
request.interceptors.request.use((config) => {
  const userStore = useUserStore()
  // ...
})
```

### 坑 6：快速切换页面导致请求竞态，数据返回乱序

**现象**：用户快速从"模型 A"切到"模型 B"，结果页面上显示的是模型 A 的详情（后发的请求先返回，先发的后返回覆盖了）。

**为什么**：两个请求都在飞，后发的先回来，先发的后回来把对的数据覆盖了。

**正确做法**：用 `AbortController` 取消上一个未完成的请求，或者用一个"请求序号"忽略过期响应。

```js
let abortController = null

async function fetchDetail(id) {
  // 取消上一次未完成的请求
  if (abortController) abortController.abort()
  abortController = new AbortController()

  const { data } = await request.get(`/models/${id}`, {
    signal: abortController.signal
  })
  detail.value = data
}
```

### 坑 7：401 后死循环跳转登录页

**现象**：token 过期，响应拦截器弹 401 跳登录；登录页加载时又请求了 `/api/me` 检查登录态，又 401，又跳登录……死循环。

**为什么**：跳登录页后，登录页自己也发请求（检查 token 是否还有效），又触发 401 拦截器。

**正确做法**：登录接口本身不要带 token，且 401 拦截器里判断"当前已经在登录页就不要再跳"。

```js
request.interceptors.response.use(
  (r) => r.data,
  (error) => {
    if (error.response?.status === 401) {
      useUserStore().logout()
      // 已经在登录页就别再跳了
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)
```

### 坑 8：请求超时设置太短，慢接口被误杀

**现象**：后端偶尔响应慢（比如跑一个统计接口要 5 秒），前端 Axios 设了 3 秒超时，请求被前端取消，报"timeout of 3000ms exceeded"。

**为什么**：`timeout` 是全局的，慢接口和快接口共用一个阈值。

**正确做法**：全局设一个合理值（10s），慢接口单独在请求配置里覆盖。

```js
// 全局默认 10 秒
const request = axios.create({ baseURL: '/api', timeout: 10000 })

// 某个慢接口单独设 60 秒
request.get('/models/export', { timeout: 60000 })
```

### 坑 9：POST 请求体被序列化成了 form 而不是 JSON

**现象**：后端收到的请求体是空的，或者 `Content-Type` 是 `application/x-www-form-urlencoded` 而不是 `application/json`。

**为什么**：Axios 默认 POST 一个 JS 对象会自动设 `Content-Type: application/json`。但如果你传的是 `URLSearchParams` 或手动设了 header，行为会变。

**正确做法**：POST 第二个参数直接传普通 JS 对象，Axios 自动转 JSON，不要手动 stringify。

```js
// ✅ 正确：直接传对象，Axios 自动 JSON.stringify
await request.post('/models', { name: 'resnet50', framework: 'pytorch' })

// ❌ 错误：手动 stringify 后 Axios 不知道该设什么 Content-Type
// await request.post('/models', JSON.stringify({ name: 'resnet50' }))
```

### 坑 10：token 存 Pinia 但刷新页面后丢失

**现象**：登录后能正常请求；一刷新浏览器，所有请求都 401 了。

**为什么**：Pinia 是内存状态，刷新页面 JS 重新加载，Pinia 里的 token 没了。你只存了 Pinia 没存 localStorage。

**正确做法**：存 token 时顺手写 localStorage，应用启动时从 localStorage 恢复。

```js
function setToken(t) {
  token.value = t
  localStorage.setItem('token', t)  // ← 必须
}
// 初始化时
const token = ref(localStorage.getItem('token') || '')
```

---

## 随堂练习

### 基础练习

1. 把 Day8 表格里的假数据删掉，页面一加载就 `fetchModels()` 从 `/api/models` 拉真数据（配合配套工程里的 mock 后端）。
2. 在新建模型表单提交时改成 `await request.post('/models', form)`，成功后提示"创建成功"并刷新列表。
3. 写一个删除按钮，调用 `request.delete('/models/' + id)`，删除成功后重新拉列表。
4. 在 `src/utils/request.js` 配好请求拦截器，自动带 `Authorization: Bearer <token>`。

### 进阶练习

5. 加一个 loading 状态：`v-loading="loading"` 绑在表格上，请求期间显示转圈。
6. 在响应拦截器里统一处理 401：清登录态 + 跳 `/login`，业务函数里不用再写。
7. 做一个登录页：调 `POST /api/login`，成功后存 token 到 Pinia + localStorage，跳转到 `/admin/models`。
8. 给"编辑模型"功能加 PUT 请求：点编辑时把当前行数据回填到表单，保存时 `request.put('/models/' + id, form)`。
9. 用 `AbortController` 实现：在模型列表页输入搜索关键字时，取消上一次未完成的搜索请求，避免竞态。

---

## 挑战题

### 挑战 1：token 过期刷新 / 401 统一处理

**题干**：把请求拦截器写好，并在响应拦截器里统一判断 `401`——一旦收到 401 就自动清登录态、跳回登录页，不要每个业务函数各写一遍。

**提示**：
- 请求拦截器：从 Pinia 读 token，有就加 `Authorization` 头。
- 响应拦截器：`error.response.status === 401` 时 `userStore.logout()` + `window.location.href = '/login'`。
- 注意避免死循环：已经在登录页就别再跳。

**参考思路**：拦截器是全局唯一的"交通岗"，所有请求进出都过这里。401 只在拦截器里判断一次，业务函数只管成功路径。这就是为什么业务代码看起来清爽——脏活累活都在拦截器里。

### 挑战 2：AbortController 取消请求 + 轮询任务状态

**题干**：做两件事：
- 在模型详情页切换不同 id 时，用 `AbortController` 取消上一个未完成的请求。
- 在"训练任务"页，用 `setInterval` 每隔几秒轮询一次任务状态接口，页面切走时 `clearInterval` 清掉。

**提示**：
- AbortController：模块级存一个 controller，新请求前 `abort()` 旧的，再新建一个。
- 轮询：`setInterval` 在 `onMounted` 里启动，`onUnmounted` 里 `clearInterval` 清理。
- 注意：组件卸载时不清 interval，会内存泄漏 + 报错"给已卸载组件设状态"。

**参考思路**：轮询是前端最常见的"模拟 WebSocket"手段——任务跑着，每隔几秒问后端"好了没"。关键是清理：`onUnmounted(() => clearInterval(timer))`。真正生产环境会用 WebSocket 或 SSE，但轮询简单够用。

### 挑战 3：接口数据本地缓存（离线兜底）

**题干**：模型列表拉到后存一份 `localStorage`，下次进入页面先显示缓存数据（秒开），再后台请求最新数据覆盖。如果接口挂了，至少缓存还能看。

**提示**：
- `fetchModels` 成功后 `localStorage.setItem('models-cache', JSON.stringify(data))`。
- 页面 `onMounted` 时先 `JSON.parse(localStorage.getItem('models-cache'))` 填到 list，再发请求。
- 请求失败时不报错，只用缓存数据。

**参考思路**：这就是"stale-while-revalidate"策略——先显示旧数据，后台拉新数据替换。后端同学对这个模式不陌生（CDN 缓存就是这个思路）。关键是缓存失效时机：新建/删除成功后要手动清缓存。

---

## 验收点

- [ ] 模型列表数据来自后端接口（`GET /api/models`），不再是写死的假数组。
- [ ] 新建模型走 `POST /api/models`，删除走 `DELETE /api/models/:id`，更新走 `PUT /api/models/:id`，成功后列表能正确刷新。
- [ ] 用 Vite 代理解决跨域，前端请求 `/api/...` 能正常打到后端，没有浏览器跨域报错。
- [ ] 用 Pinia 存了 token，发请求时通过请求头 `Authorization: Bearer <token>` 自动带上（请求拦截器）。
- [ ] 配置了 Axios 实例（`baseURL: '/api'`），业务代码统一 `import request from '@/utils/request'`。
- [ ] 请求失败时有错误提示（ElMessage）；收到 401 时会清登录态并跳转登录页。
- [ ] 登录页能调 `POST /api/login` 拿 token 并保存，跳转后台后请求自动带 token。
- [ ] 至少一个列表页加了 `v-loading`，请求期间显示加载态。
- [ ] 切页/切模型时没有出现"数据乱序"的竞态问题（或已用 AbortController 处理）。
- [ ] 项目能 `npm run dev` 启动，配合 mock 后端跑通"列表 / 新建 / 删除"完整流程。

---

## 今日配套检查点工程

- 代码目录：`day9/代码/`
- 启动方式：**先按该目录下 `README` 的说明启动 mock 后端，再进入该目录执行 `npm install && npm run dev`**
- 该工程实现了本单元全部教学点：Axios 增删查 + Pinia 存 token + Vite 代理 + 401 错误处理，配套 mock 后端让你就能跑通真接口联调。

---

## 本日 API 速查

| 写法 | 作用 |
|---|---|
| `axios.get(url)` | GET 请求，返回 Promise |
| `axios.post(url, data)` | POST 请求，data 为请求体对象 |
| `axios.put(url, data)` | PUT（更新） |
| `axios.delete(url)` | DELETE（删除） |
| `axios.get(url, { params: { page: 1 } })` | GET 带 query 参数 |
| `const { data } = await axios.get(...)` | 等待并取出响应体 |
| `axios.create({ baseURL: '/api' })` | 创建 Axios 实例，统一前缀 |
| `request.interceptors.request.use(fn)` | 请求拦截器，自动加 token |
| `request.interceptors.response.use(okFn, errFn)` | 响应拦截器，成功剥 data / 失败统一处理 |
| `defineStore('user', () => {...})` | 定义一个 Pinia store |
| `useUserStore().token` / `.setToken(t)` | 组件里读写全局状态 |
| `localStorage.setItem(key, val)` | 浏览器本地存储（刷新不丢） |
| `localStorage.getItem(key)` | 读本地存储 |
| `localStorage.removeItem(key)` | 清本地存储 |
| `vite.config.js` 里 `server.proxy['/api']` | 开发代理，解决跨域 |
| `headers: { Authorization: 'Bearer xxx' }` | 请求头带 token |
| `try { ... } catch (err) { ... }` | 捕获请求错误 |
| `err.response?.status === 401` | 判断 token 过期 |
| `err.response?.data?.message` | 后端返回的错误文案 |
| `AbortController` | 取消未完成的请求 |
| `new AbortController().signal` | 传给 axios 的 signal 选项 |
| `controller.abort()` | 取消请求 |
| `setInterval(fn, ms)` | 轮询定时器 |
| `clearInterval(timer)` | 清理轮询定时器（onUnmounted 里调） |
| `onMounted` / `onUnmounted` | 组件生命周期钩子 |
| `ElMessage.error('...')` | 全局错误提示 |
| `ElMessage.success('...')` | 成功提示 |
