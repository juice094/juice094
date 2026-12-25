---
title: "Spring Security 6 配置知识点报告"
date: 2026-09-20
tags:
  - 专题
  - spring
aliases:
---
# Spring Security 6 配置知识点报告

> 基于你提供的 `SecurityConfig.java` 及其注释、历史存档整理。  
> 重点：**原先代码知识点修正 + 注释线索知识点修正 + 推荐最终写法**。

---

## 一、文件现状与核心问题

你的配置类里有 **两个 `SecurityFilterChain` Bean**：

| Bean 方法 | 状态 | 主要问题 |
|---|---|---|
| `filterChain(HttpSecurity)` | 基本可用 | 缺少异常处理、未禁用默认登录方式，规则可更清晰 |
| `getChain(HttpSecurity)` | **编译不通过** | 语法错误、API 不存在、与 `filterChain` 冲突 |

**结论：删除 `getChain`，保留并增强 `filterChain`。**

---

## 二、原先代码逐项修正

### 1. `filterChain` 原代码

```java
@Bean
public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
    http.csrf(csrf -> csrf.disable())
        .authorizeHttpRequests(auth -> auth
            .requestMatchers("/api/user/login", "/", "/index.html").permitAll()
            .anyRequest().authenticated());
    return http.build();
}
```

**知识点：**

- `@Bean` + `SecurityFilterChain` 是 Spring Security 5.7+/6.x 的标准写法。
- `csrf(csrf -> csrf.disable())`：关闭 CSRF，方便 Apifox/Postman 调试 REST 接口。**生产环境若用 Cookie/Session 认证，应谨慎关闭。**
- `authorizeHttpRequests`：新版授权 API，替代旧版 `authorizeRequests`。
- `requestMatchers`：新版路径匹配，替代旧版 `antMatchers`。
- `permitAll()`：放行。
- `anyRequest().authenticated()`：其余请求需认证。
- `throws Exception`：`http.build()` 会抛异常，必须声明。

**可增强点：**

- 显式禁用 `formLogin`、`httpBasic`，避免默认登录页和 401 弹窗干扰前后端分离。
- 添加 `exceptionHandling`，未认证时返回 401，而不是重定向到登录页。

---

### 2. `getChain` 原代码（应删除）

```java
@Bean
public SecurityFilterChain getChain(HttpSecurity security){
    return security
        .exceptionHandling(ExceptionHandlingConfigurer exception ->) //
        .authenticated(auth -> auth.anyRequest().authenticated())
        .formLogin(formLogin -> formLogin.loginPage("/api/user/login"))
        .httpBasic(httpBasic -> httpBasic.disable())
        .build();
}
```

**逐项错误：**

| 原写法 | 问题 | 正确写法 |
|---|---|---|
| `exceptionHandling(ExceptionHandlingConfigurer exception ->)` | 语法错误：箭头后无表达式；类型不应这样显式写 | `exceptionHandling(ex -> ex.authenticationEntryPoint(...))` |
| `.authenticated(auth -> ...)` | `HttpSecurity` 没有 `authenticated` 方法 | `.authorizeHttpRequests(auth -> auth.anyRequest().authenticated())` |
| `formLogin(...).loginPage("/api/user/login")` | 若 `/api/user/login` 是 REST 登录接口，不应使用 `formLogin`；且登录页必须放行 | 前后端分离建议 `formLogin(AbstractHttpConfigurer::disable)` |
| 方法签名无 `throws Exception` | `build()` 抛异常，编译不过 | 加 `throws Exception` |
| 两个 `SecurityFilterChain` Bean | Bean 冲突/顺序不确定 | 删除 `getChain`，或加 `@Order` + `securityMatcher` 区分 |

---

## 三、注释与历史存档知识点修正

### 1. 注释中的业务线索

| 注释内容 | 知识点修正 |
|---|---|
| “/api/user/login、静态首页放行” | 正确。登录接口、首页、静态资源应 `permitAll()` |
| “其余请求需登录” | 正确。`anyRequest().authenticated()` |
| “REST 接口调试用：csrf 关闭” | 正确但仅限调试。生产环境应评估 CSRF 防护 |
| “Apifox POST 报 403” | 常见原因就是 CSRF 未关闭。关闭后 POST 可通 |
| “课堂鉴权细化（角色/权限键匹配 r_role_perm）随后续迭代补” | 后续可用 `hasRole`、`hasAuthority`、`@PreAuthorize` 实现 |
| “Security 6 的 AuthenticationConfiguration 在此工程里未注册，故手工装配” | 手工装配 `AuthenticationManager` 可行；也可用 `AuthenticationConfiguration` 获取 |

---

### 2. 历史存档反面教材修正

#### ① `ConversionService` Bean

```java
@Bean
public ConversionService conversionService() {
    return configurableConversionService; // ✗ 未定义
}
```

**修正：** `configurableConversionService` 从未定义，不能返回未初始化变量。与 Security 无关，应删除或正确注入。

---

#### ② `Configuration` Bean

```java
@Bean
public Configuration configuration(AuthenticationManager authenticationManager) {
    this.configuration = new Configuration(authenticationManager); // ✗
    return this.configuration;
}
```

**修正：**

- `Configuration` 是 `org.springframework.context.annotation.Configuration` **注解**，不能 `new`。
- `@Bean` 方法不能嵌套在另一个方法体内，这是非法语法。
- `this.configuration` 未定义。

---

#### ③ `DefaultSecurityFilterChain`

```java
@Bean
public DefaultSecurityFilterChain getChain(HttpSecurity security) throws Exception {
    security.authorizeRequests(request ->
            request.antMatchers("/api/user/login").permitAll())
        .anyRequest().permitAll();
    return security.build();
}
```

**修正：**

- `DefaultSecurityFilterChain` 是内部实现类，通常不直接作为 Bean 返回，应返回 `SecurityFilterChain`。
- `authorizeRequests` 是旧 API，已移除，应改为 `authorizeHttpRequests`。
- `antMatchers` 是旧 API，已移除，应改为 `requestMatchers`。
- `.anyRequest().permitAll()` 会放行所有请求，与登录放行规则冲突，实际等于不鉴权。

---

#### ④ `HttpSession` Bean

```java
@Bean
public HttpSession getSession(HttpSecurity http) {
    return http.sessionManagement()
        .sessionCreationPolicy(SessionCreationPolicy.ALWAYS)
}
```

**修正：**

- `HttpSession` 是**请求级对象**，不能做成全局 Bean。
- 会话策略应写在 `filterChain` 内：

```java
http.sessionManagement(session -> session
    .sessionCreationPolicy(SessionCreationPolicy.ALWAYS));
```

- 原代码还缺少分号，语法错误。

---

## 四、最终推荐代码（纯 REST API 版）

```java
package com.lanou.lanouexam.config;

import jakarta.servlet.http.HttpServletResponse;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.ProviderManager;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http
            // 调试 REST 接口：关闭 CSRF
            .csrf(csrf -> csrf.disable())

            // 授权规则
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/user/login", "/", "/index.html").permitAll()
                .anyRequest().authenticated()
            )

            // 未认证返回 401，而不是重定向到登录页
            .exceptionHandling(ex -> ex
                .authenticationEntryPoint((req, res, e) ->
                    res.sendError(HttpServletResponse.SC_UNAUTHORIZED))
            )

            // 前后端分离：禁用默认表单登录和 HTTP Basic
            .formLogin(AbstractHttpConfigurer::disable)
            .httpBasic(AbstractHttpConfigurer::disable);

        return http.build();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    public AuthenticationManager authenticationManager(
            UserDetailsService userDetailsService,
            PasswordEncoder passwordEncoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider();
        provider.setUserDetailsService(userDetailsService);
        provider.setPasswordEncoder(passwordEncoder);
        return new ProviderManager(provider);
    }
}
```

> 若你的 `UserDetailsService` 实现类未加 `@Service`/`@Component`，需要补上，否则无法注入。

---

## 五、旧版 → 新版 API 对照表

| 旧版 API（5.7 前） | 新版 API（5.7+/6.x） |
|---|---|
| `WebSecurityConfigurerAdapter` | `SecurityFilterChain` Bean |
| `authorizeRequests()` | `authorizeHttpRequests()` |
| `antMatchers("/x")` | `requestMatchers("/x")` |
| `.and()` | 不再需要，lambda 链式直连 |
| `httpBasic().disable()` | `httpBasic(AbstractHttpConfigurer::disable)` |
| `ExceptionHandlingConfigurer` 显式类型 | `exceptionHandling(ex -> ex.xxx())` |
| `javax.servlet.*` | `jakarta.servlet.*`（Spring Boot 3） |

---

## 六、易错点与建议

1. **多个 `SecurityFilterChain` 必须用 `@Order` + `securityMatcher` 区分**，否则顺序不确定。  
2. **`loginPage` 是页面地址，不是登录处理接口**。JSON 登录不要用 `formLogin`。  
3. **`permitAll()` 的路径要放在 `anyRequest()` 之前**，顺序不能反。  
4. **`BCryptPasswordEncoder` 每次加密结果不同**，但 `matches()` 可验证。  
5. **CSRF 关闭仅用于调试**，生产环境若使用 Cookie/Session，应开启或使用 Token。  
6. **`AuthenticationManager` 手工装配可行**，但 `UserDetailsService` 必须由 Spring 管理。  
7. **历史存档中的 `HttpSession` Bean 是典型错误**：请求级对象不能做全局 Bean。  
8. **`@Bean` 方法不能嵌套**，也不能返回未定义变量。  
9. **Spring Boot 3 使用 `jakarta.servlet`**，不是 `javax.servlet`。  
10. **如果后续要做角色/权限控制**，可在 `authorizeHttpRequests` 中加：
   ```java
   .requestMatchers("/api/admin/**").hasRole("ADMIN")
   .requestMatchers("/api/user/**").hasAuthority("r_role_perm")
   ```

---

## 七、总结

| 类别 | 修正要点 |
|---|---|
| 原先代码 | 删除 `getChain`，保留并增强 `filterChain` |
| 语法错误 | `exceptionHandling` lambda 补全；加 `throws Exception` |
| 方法错误 | `.authenticated()` → `.authorizeHttpRequests(...).anyRequest().authenticated()` |
| Bean 冲突 | 两个 `SecurityFilterChain` 只留一个，或 `@Order` 区分 |
| 注释线索 | CSRF 调试关闭、权限细化、手工装配 `AuthenticationManager` 均正确，需注意生产环境 |
| 历史存档 | 全部为反面教材，核心是旧 API、非法 Bean、请求级对象做 Bean、未定义变量 |

按推荐代码调整后，配置可编译、可启动，且符合 Spring Security 6 / Spring Boot 3 规范。
