---
title: "HTTP 协议与 Spring MVC：一个请求的一生"
date: 2026-09-10
tags: ["专题", "spring", "服务端"]
---

# HTTP 协议与 Spring MVC：一个请求的一生

> 把 `Week-08 JAVA服务端` 的模块一（HTTP 协议）和模块四（Spring MVC）串成一条主线：**应用层协议定了"怎么说话"，MVC 定了"话进来之后谁接、谁处理、谁回"**。
> 知识上游：`[[Java服务端-知识-BASE]]`（本文所有表格均嵌入自它，勿在此内联复制）。

## 一、HTTP 是什么：应用层协议的坐标

TCP/IP 分层里，HTTP 位于**应用层**——它不关心数据怎么分包、怎么重传（那是 TCP 的事），只规定**客户端和服务器之间交换消息的格式和语义**：

- 无连接：每次请求/响应独立完成（HTTP/1.1 起默认 keep-alive 复用 TCP 连接，但语义上仍是独立的"一次一问一答"）
- 无状态：服务器默认不记得上一次请求（靠 Cookie/Session/Token 补状态）
- 文本/可读：请求行 + 头 + 空行 + 体，早期版本纯文本可直接肉眼读

```
应用层   HTTP    ← "说什么、怎么说"（本文主角）
传输层   TCP     ← 怎么可靠地传（三次握手、重传、端口）
网络层   IP      ← 传给哪台机器
链路层   以太网   ← 同网段怎么跳
```

**HTTPS = HTTP over TLS**：语义不变，TCP 之上先协商加密（TLS 握手），之后的 HTTP 报文全部密文。

## 二、报文结构：请求与响应

![[Java服务端-知识-BASE#比较视角：HTTP 请求 vs 响应]]

![[Java服务端-知识-BASE#HTTP 状态码分类速查]]

![[Java服务端-知识-BASE#HTTP 常见请求头速查]]

![[Java服务端-知识-BASE#HTTP 常见响应头速查]]

记忆抓手：**状态码第一位是类别**——2 成功、3 重定向、4 客户端错了、5 服务端错了；304 是"缓存还在用，别重传"。

## 三、一个请求进入 Java 之后的旅程

浏览器发出 HTTP 报文后，数据沿协议栈上行，到应用层交给监听端口（默认 80/8080）的 **Servlet 容器**（Tomcat）。Spring MVC 不是替代 Servlet，而是架在 Servlet 上的一个分发框架：

```
浏览器  ──HTTP 报文──▶  Tomcat（解析报文 → HttpServletRequest）
                         │
                   DispatcherServlet（前端控制器，所有请求的入口）
                         │ 按 URL 找 HandlerMapping
                         ▼
                   Controller（@RequestMapping 方法）
                         │ 调
                   Service → Mapper → 数据库
                         │ 返回数据
                   Controller 组装成响应
                         │
                   HttpMessageConverter 序列化（对象 → JSON）
                         │
浏览器  ◀──HTTP 响应──  Tomcat 写回 socket
```

![[Java服务端-知识-BASE#Spring MVC 请求处理链速查]]

## 四、MVC 三个字各自管什么

| 层 | 职责 | Spring 注解 | 不该做的事 |
| :--- | :--- | :--- | :--- |
| Model | 数据与业务规则 | `@Service` / `@Repository` / `@Component` | 不碰 HTTP、不返回 JSON 细节 |
| View | 展示（前后端分离后多为前端的事） | 传统 JSP/Thymeleaf；现在通常只剩统一的 JSON 返回 | 不写业务逻辑 |
| Controller | 接请求、校验参数、调度 Service、返回响应 | `@Controller` / `@RestController` | 不写业务逻辑（只做编排） |

> 前后端分离时代，"V"基本移出了 Java 服务端：Controller 返回对象，`@RestController`（= @Controller + @ResponseBody）靠 HttpMessageConverter 直接序列化成 JSON——Java 端只剩 MC 两层在干活的错觉，分层职责依然成立。

## 五、面试问答块

**Q：HTTP 和 TCP 是什么关系？**
A：TCP 是传输层，保证可靠字节流；HTTP 是应用层，定义报文格式和请求-响应语义。HTTP/1.1 和 HTTP/2 都跑在 TCP 上，HTTP/3 改跑 QUIC（UDP）。

**Q：GET 和 POST 的区别？**
A：语义上 GET 取资源（幂等、可缓存、参数在 URL 长度受限），POST 提交数据（改变状态、参数在体里）。实际工程中 GET 带体在部分代理/服务器下会被丢弃，别依赖。

**Q：301 和 302 的区别？**
A：301 永久迁移（浏览器和搜索引擎会更新地址，后续直接访问新地址）；302 临时跳转（每次还要先来旧地址问）。

**Q：DispatcherServlet 是什么？**
A：前端控制器，Spring MVC 的唯一入口 Servlet。接管所有请求后委托 HandlerMapping 找控制器方法，HandlerAdapter 执行，异常走 @ExceptionHandler，返回前经 HttpMessageConverter 序列化。它是"一个请求的一生"在 Java 侧的总调度。

**Q：@Controller 和 @RestController 的区别？**
A：@RestController = @Controller + @ResponseBody：每个方法的返回值直接序列化为响应体（JSON），不走视图解析器。纯接口服务用 @RestController。

**Q：MVC 分层最大的坑是什么？**
A：Controller 里写业务逻辑。一旦 Controller 胖起来，事务边界、复用、单测全部受影响——Controller 只该做"接、校验、调、返"四件事。

## 六、与课程的对照

| 内容 | 课程位置 |
| :--- | :--- |
| HTTP 报文细节、拦截器取原始协议数据 | Week-08 模块一 |
| DispatcherServlet 源码、参数解析、返回值处理 | Week-08 模块四 |
| 分层架构职责与统一返回契约 | Week-08 模块六（Spring Boot 分层架构） |
