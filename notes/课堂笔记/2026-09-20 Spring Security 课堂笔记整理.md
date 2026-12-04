---
title: "2026-09-20 Spring Security 课堂笔记整理"
date: 2026-09-20
tags:
  - 课程
  - spring
  - 服务端
---

# 让框架接管登录：Spring Security 的非侵入式认证

![[2026-09-20 Spring Security 课堂笔记.canvas]]

> 原始材料：`2026-09-20 手写笔记`（Week-10 课堂流水草稿，已归档 `.archive/手写笔记/`，仅原始原料不作复习材料；16 张截图已逐张转写为下文文字 / 代码，转写不可辨处标 `[?]`，未作编造；另 1 张未入草稿的截图 `Pasted image 20260920093949.png` 经核对与 `20260920093954.png` 内容完全一致，属重复粘贴，不另列）。
> 本日 17 张课堂截图转写后即冗余，原图已移入回收站，不必再翻阅。
> 表格知识上游：`[[Java服务端-知识-BASE]]`（认证流程 / 关键组件 / CSRF 两表以 BASE 为唯一权威，见文末嵌入）。
> 本日主线：**为什么用框架 → 认证执行流程（含失败分支）→ SecurityFilterChain 配置链 → 关键 Bean 与扩展点 → CSRF 两种处理 → 非侵入式的本质**。

## 〇、面试入口：登录接口为什么要交给 Spring Security 写？

**Q：现在让你给一个 Spring Boot 项目加登录认证，你会怎么写？**

低分答：Controller 里收账号密码，`mapper` 查库，`if` 比对，手动塞 Session。（上周 `llll` 项目就是这么写的——能跑，但全是自己造的轮子。）

高分答：

1. **不重复造轮子**——shiro / Spring Security 都做好了登录与权限管理，自己写"会觉得很傻"（09-16 课堂原话，当时列了 Shiro 与 Spring Security 两个候选，Week-10 落 Spring Security）。
2. **非侵入式**——老业务代码一行不动：Controller / Service / Mapper 保持原样，安全由 `SecurityConfig` 配置类 + `UserDetailsService` 接管。
3. **规则集中**——放行哪些路径、失败跳哪里、密码怎么存，全在一个 `SecurityFilterChain` Bean 里声明。

> 安全机制在 Web 层的坐标：拦截器管 Controller 进出、AOP 管方法级横切，而 Spring Security 是 **Filter 链**，挂在 Servlet 层、比拦截器更靠前，天然覆盖所有请求。三者的分工对比见 BASE 表 `![[Java服务端-知识-BASE#比较视角：拦截器 vs AOP（自定义注解放哪一层）]]`，09-16 的"注解放 AOP 还是拦截器之争"在这里升级为"框架级 Filter 链"。

## 一、认证执行流程：从请求到 SecurityContext

课堂手写链路（文字版）：

```text
POST /api/user/login（账号密码）
  → Security FilterChain 逐个过滤器
  → CSRF 过滤器（表单请求先过这关，处理方式见第四节）
  → /login 被 permitAll 放行 → Controller（/api/user 薄层，直接转 Service）
  → Service.login：造 UsernamePasswordAuthenticationToken，交给 AuthenticationManager
  → AuthenticationManager.authenticate(token)：
        委托 UserDetailsService.loadUserByUsername 查库
        → Assert.notNull(u, "登录失败，请检查用户名和密码")
        → BCryptPasswordEncoder 比对密码哈希
  → ✅ 认证成功：SecurityContextHolder.getContext().setAuthentication(authentication)
  → ❌ 未认证 / 失败：AuthenticationEntryPoint.commence(request, response, 异常)
        课堂实现：response.getWriter().println(...) 写回前端
```

**三个"不自写"的委托点**（面试考点）：

| 你想自己写的 | 框架里的接管者 | 你的活儿 |
| :--- | :--- | :--- |
| `if` 查库比对 | `UserDetailsService.loadUserByUsername` | 只写"按用户名查库"，查不到 `Assert.notNull` 抛异常 |
| `if` 密码相等 | `BCryptPasswordEncoder`（哈希不可逆） | 只声明 Bean，DB 里也只存哈希 |
| 登录失败跳转/提示 | `AuthenticationEntryPoint.commence` | 在 `commence` 里决定重定向还是写 JSON |

> 流程速查表（含每步坑点）以 BASE 为权威：`![[Java服务端-知识-BASE#Spring Security 认证流程速查]]`；关键 Bean 速查：`![[Java服务端-知识-BASE#Spring Security 关键组件速查]]`。

## 二、完整代码（课堂最终版）

`SecurityConfig`——规则集中地（对应截图 093954~094349、095753、164724）：

```java
@Configuration
@EnableMethodSecurity                                  // 方法级安全开关
public class SecurityConfig {

    @Autowired
    AuthorizeExceptionPointImpl authorizeExceptionPoint;   // 自定义认证失败出口

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity security) {
        return security
            .csrf(csrf -> csrf.disable())                  // CSRF：调试期禁用（见第四节）
            .exceptionHandling(exception ->                // 认证失败走自定义入口
                    exception.authenticationEntryPoint(authorizeExceptionPoint))
            .authorizeHttpRequests(request ->              // 授权规则
                    request.requestMatchers("/api/user/login").permitAll()
                           .anyRequest().authenticated())
            .build();
    }

    @Bean
    public AuthenticationManager getAuthenticationManager(AuthenticationConfiguration configuration) {
        return configuration.getAuthenticationManager();   // 认证管理器从配置类拿
    }

    @Bean
    public BCryptPasswordEncoder getPwdEncoder() {
        return new BCryptPasswordEncoder();                // 密码哈希：DB 不存明文
    }

    @Bean
    public HttpSessionSecurityContextRepository getR() {
        return new HttpSessionSecurityContextRepository(); // SecurityContext 持久化进 Session
    }
}
```

`SecurityUserDetailServiceImpl`——查库交给框架（截图 092520）：

```java
@Override
public UserDetails loadUserByUsername(String username) throws [ UsernameNotFoundException，右侧被截断 ] {
    User u = mapper.selectByUsername(username);
    Assert.notNull(u, "登录失败，请检查用户名和密码");
    return u;
}
```

`AuthorizeExceptionPointImpl`——认证失败出口（截图 095244、095503、100252）：

```java
@Component
public class AuthorizeExceptionPointImpl implements AuthenticationEntryPoint {
    @Override
    public void commence(HttpServletRequest request, HttpServletResponse response,
                         AuthenticationException authException) throws IOException {
        authException.printStackTrace();                 // 调试版先打堆栈
        response.getWriter().println([ 返回内容，截图此处为空白待填 ]);   // 正式版写 JSON / 重定向
    }
}
```

`UserService.login` / `addUser`——业务层薄（截图 105237、105857、141111、162024）：

```java
@Resource
AuthenticationManager authenticationManager;
@Autowired
UserMapper mapper;

public ResultObject login(User user, HttpServletRequest request, HttpServletResponse response) {
    UsernamePasswordAuthenticationToken token =
            new UsernamePasswordAuthenticationToken(user.getUsername(), user.getPassword());
    Authentication authentication = authenticationManager.authenticate(token);
    // 认证成功：放进 SecurityContext，后续请求才被认可
    SecurityContextHolder.getContext().setAuthentication(authentication);
    return ResultObject.OK();
}

public ResultObject addUser(User user) {
    Assert.notNull(user, "添加用户不能为空");
    Assert.hasText(user.getUsername(), "用户名不能为空");
    Assert.hasText(user.getPassword(), "密码不能为空");
    User u = mapper.selectByUsername(user.getUsername());
    Assert.isNull(u, "用户已经存在");
    int r = mapper.insert(user);
    return r > 0 ? ResultObject.OK("添加成功") : [失败分支截图未见];
}
```

`UserController`——不变（截图 110142、162024）：`/api/user` 下 `/login` 转 `service.login`、`/addUser` 转 `service.addUser`。**登录方法签名要多收 `request, response`**——Session / Cookie 写入需要它们（162024 截图：旧的一参版被注释掉，改为三参版）。

## 三、⚠️ 真实踩坑（课堂实录）

1. **认证失败的默认行为不符合前后端分离**：未认证请求默认行为不是写 JSON，而是走框架默认出口（重定向 / 401 弹窗）。课堂解法 = 自定义 `AuthenticationEntryPoint`，在 `commence` 里 `response.getWriter().println(...)` 写回前端。（呼应 09-11 BASE 状态码条目：401/403 原生"挑战-响应"弹窗对全栈不友好。）
2. **登录方法不收 `request/response` 会写不进 Session**：`HttpSessionSecurityContextRepository` 要把 `SecurityContext` 持久化进 Session，需要从 `login` 方法把请求 / 响应传下去——所以 Controller 与 Service 的 `login` 签名都加了 `HttpServletRequest, HttpServletResponse`。
3. **密码明文入库 = 事故**：`BCryptPasswordEncoder` 必须注册成 Bean 并用于注册流程；它是不可逆哈希，"忘了密码只能重置"正是设计意图。
4. **Assert 校验链是重复代码**：`addUser` 里 notNull + 两条 hasText，`login` 也有一套——课堂重构方向：**重复性代码抽成方法**（草稿碎片原文），断言方法复用。
5. **一个配置类只留一个 `SecurityFilterChain` Bean**：截图 093954 的 `getChain` 与正式版并存会冲突 [?]（课堂口述，未展开）——配置以最终单链为准。

## 四、CSRF 两种处理（课堂结论）

草稿原文："处理办法：1.需_csrf 2.禁用csrf"。

- **带 `_csrf`**：传统表单场景，页面渲染时注入 `_csrf` token，表单提交随请求携带，过滤器校验通过才放行。
- **禁用 `csrf.disable()`**：REST 接口 + Apifox/Postman 联调期直接关掉（本课程项目的选择）。

权威对比表（含生产环境红线）以 BASE 为准：`![[Java服务端-知识-BASE#比较视角：CSRF 两种处理]]`。

## 五、非侵入式到底"非侵入"在哪

草稿原文："关于非侵入式：写的代码不用动。"

- Controller / Service / Mapper / Mapper.xml 全部保持上周形态；新增的只有：`SecurityConfig`（规则）、`SecurityUserDetailServiceImpl`（查库）、`AuthorizeExceptionPointImpl`（失败出口）。
- 本质与 AOP 同构：横切关注点（认证授权）从业务代码里抽出去，集中声明、由框架织入——只不过织入点是 Servlet Filter 链而不是方法代理。互链：`[[2026-09-16 Spring异常处理与AOP通知 课堂笔记整理]]`（AOP/拦截器之争）、BASE `比较视角：拦截器 vs AOP`。

## 六、课堂作业

- 草稿仅标 "week10"，未留明确作业条目 [?]。
- 延续主线：考试系统项目的登录模块改用 Spring Security 实现（认证流程 + CSRF 处理 + 非侵入式接入现有三层代码）；与 09-16 RuoYi 研读对照——RuoYi 用的是 Shiro 路线 + 自研 TokenService，本课是 Spring Security 路线，两种框架级方案可在考试系统里对比取舍。

## 附：截图转写清单（17/17）

| 截图 | 转写要点（一句） |
| :--- | :--- |
| 092520 | `loadUserByUsername` 查库 + `Assert.notNull("登录失败，请检查用户名和密码")` |
| 09203949 | 与 09203954 内容完全一致（重复粘贴），不另列 |
| 09203954 | `@Bean SecurityFilterChain getChain(...)`，从 `.exceptionHandling(exception` 起手，IDE 补全提示 `ExceptionHandlingConfigurer<HttpSecurity>` |
| 094003 | exceptionHandling + authorizeHttpRequests（`/api/user/login` permitAll，其余 authenticated）+ build |
| 094010 | 同上代码另一视角：exception 参数类型 `ExceptionHandlingConfigurer<HttpSecurity>` |
| 094213 | 无 exceptionHandling 的简化版（仅授权规则 + build） |
| 094349 | 094003 的近景重复确认（exception 变量高亮） |
| 095244 | `AuthorizeExceptionPointImpl implements Authentication[EntryPoint]`，`commence` 里 `println("登录失败异常处理在这里！")` |
| 095503 | 同类调试版：方法体 `authException.printStackTrace()` |
| 095753 | `SecurityConfig`：`@EnableMethodSecurity` + 注入异常点 + `getAuthenticationManager(AuthenticationConfiguration)` |
| 100252 | `commence` 正式版：`response.getWriter().println(...)` 直接写回前端 |
| 105237 | `UserService.login`：`UsernamePasswordAuthenticationToken` → `authenticationManager.authenticate` |
| 105857 | `UserService.addUser`：hasText/isNull 断言链 + insert + `OK("添加成功")` |
| 110142 | `UserController`：`/login`(POST 指定)、`/addUser` 转 service |
| 141111 | login 终版加 `SecurityContextHolder.getContext().setAuthentication(authentication)`；addUser 完整断言链 |
| 162024 | Controller 终版：`/api/user` 类级前缀，login 加 `request, response` 两参，旧签名注释 |
| 164724 | `SecurityConfig`：`BCryptPasswordEncoder` Bean + `HttpSessionSecurityContextRepository` Bean |
