---
title: "2026-09-11 从 HTTP 方法到第一个 Spring Boot 课堂笔记整理"
date: 2026-09-11
category: 课程
tags:
  - 课程
  - 服务端
aliases:
---

# 从 HTTP 方法到第一个 Spring Boot

> 原草稿：`2026-09-11 手写笔记`（已归档 .archive/手写笔记/）（已归档）。本日课程量极大：HTTP 方法 → 请求/响应头深入 → 跨域 → 状态码面试点 → 原生 Servlet + web.xml 实操 → Spring MVC 接管 → 第一个 Spring Boot 项目 → JSON 作业。
> 表格知识上游：`[[Java服务端-知识-BASE]]`（HTTP 请求方法 / URI vs URL / 跨域 CORS / Servlet 与 web.xml 最小配置）。

#### ![[2026-09-11 从 Servlet 到 Spring Boot.canvas]]

## 一、面试入口：HTTP 方法你真的只用两个

#### ![[Java服务端-知识-BASE#HTTP 请求方法速查]]

- 课堂原话：POST 和 DELETE 没区别（实际开发中互相替代）；一般发请求就发 GET/POST 两个，其他用处不大；HEAD 曾用于检查跨域，已被浏览器机制替代。
- **POST"较安全"是错觉**：仅指参数不在 URL/浏览器历史里，不是加密；GET 快但明文。
- 405 = 地址对、请求行的方法错——服务器可用它调控允许的请求方式。

## 二、URI vs URL 与请求行拆解

#### ![[Java服务端-知识-BASE#比较视角：URI vs URL]]

课堂在 IDEA 控制台打印原始报文逐行讲：`GET /api/login.do?username=liguocheng&pwd=123456 HTTP/1.1`（请求行，参数明文拼 URL）→ 若干请求头（`Host` / `Connection: keep-alive` / `sec-ch-ua` 客户端提示 / `User-Agent` / `Accept` / `Accept-Encoding` / `Accept-Language` / `Cookie`）。

- **Host 为什么必带**：HTTP/1.1 必需；一张网卡多域名靠它区分（堡垒机内外网两张网卡，按请求 IP 分发到不同路径，做二级内容区分）；物理隔离是最高级别的保密条例。
- **User-Agent 会说真话**：连客户端应用名、内核、版本都暴露。课堂案例：京东曾按 UA 平台差别定价（苹果/安卓搜到的价格不一样）；36氪等 APP 改 UA 才返回内容。UA 的语义是"**告诉服务端我有什么能力**"，而非"我必须以什么方式"。
- **Accept**：决定能接收哪些类型（带 `q=` 权重）；Accept-Encoding 是压缩策略（gzip/br/zstd）；Accept-Language 从操作系统来；Cookie 后期作用很大。

## 三、跨域 CORS：服务器说了算

#### ![[Java服务端-知识-BASE#跨域 CORS 速查]]

课堂实证（F12 看百度真实响应头）：`Access-Control-Allow-Origin: https://www.baidu.com`（**具体域名而非 `*`**）、`Access-Control-Allow-Methods: GET, POST, PUT, DELETE, PATCH, OPTIONS`、`Access-Control-Allow-Credentials: true`、`Access-Control-Max-Age: 86400`。工程化前后端分离中天天见。

## 四、响应与状态码：面试官的重点

- `Set-Cookie` 下发实例：`Domain=baidu.com; Expires=...; Secure; SameSite=None`。
- `200 OK (from disk cache)` = 本地缓存直接用（304 的浏览器侧表现）。
- 状态码课堂补充：**401/403 的挑战-响应会弹浏览器原生丑登录框，实际项目都回 200 再重定向登录页**；304 = 本地存一下（如图片）；5xx 金科玉律——出了就查自己服务器日志，一定是后端没做好。
- C/S 架构可以不用 HTTP 通讯，B/S（浏览器/服务器）一般必须用。

## 五、Tomcat 与原生 Servlet 实操

Tomcat = "雄猫/阿帕奇公猫"，核心组件 **Catalina**；CATALINA_BASE（IDEA 部署副本）≠ CATALINA_HOME（安装目录）；Tomcat 自带 404/500 错误页。原生开发流程：

1. war 工程（pom packaging=war）+ IDEA Web facet
2. 写 `UserServlet extends HttpServlet`，重写 doGet/doPost
3. web.xml 声明 + 映射（最小骨架见 BASE 表）
4. Tomcat 运行配置（踩坑：`Error: Application Server not specified`）

#### ![[Java服务端-知识-BASE#Servlet 与 web.xml 最小配置速查]]

⚠️ **500 实例化 Servlet 类异常**（课堂实测）：Tomcat 9 是 javax 世界，import 了 `jakarta.servlet.*` 就炸。解法：换 javax import 或升 Tomcat 10+。`provided` scope = 编译期要、打包不带（Tomcat lib 自带）。

## 六、Spring MVC 接管：web.xml 从膨胀到只剩两段

同一 web.xml 换成 DispatcherServlet + `contextConfigLocation` → `classpath:applicationContext.xml` → `context:component-scan`。但**版本不匹配三连**来了：Tomcat 9 配不上 Spring 7（基线 Jakarta EE 11，最低 Tomcat 11），报 `BeanDefinitionStoreException: Failed to read candidate component class`。课堂定位："以上实现最小依赖的用户登录，但不利于工程与生产——**了解配置的繁琐与核心即可**。"

## 七、第一个 Spring Boot 项目（myfirstspringboot）

- 生成：官方 `start.spring.io`（阿里云镜像 Connection refused，换官方即可）；Boot 4.1.1 / Maven / JDK 17 / Jar；勾 Lombok + Spring Web + Spring Security + MyBatis + MySQL Driver。
- ⚠️ 加了 Security 依赖后**所有请求被默认登录页拦截**（Please sign in / Invalid credentials）——`/login` 被安全框架抢占，不是代码 bug。
- 请求链路：`/User/login?username=test&pwd=123` → 类级 + 方法级 `@RequestMapping` 拼路径 → 参数**按名字自动装配**（或整个对象 `login(User u)`，表单字段按名装进对象）→ `@Service` + `@Autowired` → Mapper（`@MapperScan` 扫描 + `mybatis.mapper-locations` 配 XML）→ return 对象/List。
- **返回自动变 JSON**：`{"account":"fayunyao","id":12,"pwd":null}`（pwd 被 Service 置 null 后原样输出）——先有此需求才有 Spring 的自动序列化，对象属性的返回就是 JSON。

## 八、JSON 作业与教师要求

JSON（JavaScript Object Notation）：两种结构——Object `{ K:V }`（用 `obj.K` 取值）、Array `[ V,V ]`（用 `arr[i]` 取值）。⚠️ Console 实测 `arr.1` → **undefined**（点号取不了数字索引）；数组与对象可多层互相嵌套。

- **课后作业**：MyBatis 项目自建库——用户表（id/phonenum/gender/email）+ 地址表（省/市/县/详细地址），两个 Mapper 各实现增删改查并测试。
- **教师原话**：MyBatis 和 Spring 熟练度有点低了，**Spring Boot 多写几遍，真的非常重要——作业要求写 5 遍**。

## ⚠️ 真实踩坑与易错汇总

1. jakarta/javax 包名混用 → 500（Tomcat 9 实测）。
2. Spring 7 ↔ Tomcat 11 基线、`BeanDefinitionStoreException`、Boot 4 要 JDK 17——版本三角不匹配。
3. `/login` 被 Spring Security 默认页抢占。
4. start.aliyun.com 镜像 Connection refused → start.spring.io。
5. Apifox `read ECONNRESET` → 工具代理问题，「更换 Proxy」，不是服务端错。
6. 2026-09-12 备忘：新工程起手两件事——**①导包 ②写配置文件**。

## 附：课堂趣闻与安全提醒

- 浏览器功能跟着内核走：Chromium 带内核，UA 里 Mozilla/AppleWebKit/Gecko 是历史遗产字段。
- 预测帖诈骗可伪造截图（涉嫌帮信罪）——做互联网技术要确认技术风险来源。
- 教师口误纠偏：HTTPS 是 HTTP + **TLS**（课堂口语说 SSL）。
