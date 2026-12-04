---
title: Week-08 JAVA 服务端
date: 2026-09-08
category: 笔记
tags:
  - 课程
  - 服务端
  - spring
mastered:
---
> 本笔记将课程内容重构为 **“由底向上、层层递进”** 的架构认知模型，每个模块统一采用 **知识点→逻辑伪代码→实战代码→底层源码透视** 的结构，便于形成链条式记忆。  
> **记忆顺序**：通信基石 → IoC容器（地基）→ AOP切面（增强）→ MVC接入层（门户）→ MyBatis数据层（底座）→ Boot整合（集大成）→ 工程化交付。

 **前置知识地图**（缺哪块先回补，否则后面的表会"看得懂每个字，连不起来"）：

| 本模块用到的前置                                      | 来自                        | 用在哪                                    |
| :-------------------------------------------- | :------------------------ | :------------------------------------- |
| 异常体系：受检 vs 非受检（RuntimeException）              | [[Week-02 JAVA核心知识]] 异常处理 | 模块三事务回滚规则——"为什么默认只回滚 RuntimeException" |
| TCP/HTTP 基础                                   | [[Week-04-01 IO与网络]]      | 模块一全部、模块四 MVC                          |
| JDBC Connection、事务 commit/rollback、autocommit | [[Week-06 数据库BASE]] 事务章节  | 模块三传播特性与"裸跑"、模块五整合                     |
| 动态代理概念                                        | 模块三 知识点                   | 模块三全部（代理生成机制表）                         |
| Maven 坐标/依赖                                   | llll/ 项目实践                | 模块六 Boot                               |

---
## Spring 技术栈设计空间

Spring 全家桶不是随机堆积的 API，而是按 **关注点维度** 分层组织：对象生命周期由 IoC 接管，横切关注点由 AOP 统一，Web 请求由 MVC 接入，数据库交互由 MyBatis/Spring Data 持久化，最后由 Spring Boot 把这些能力快速组装起来。

#### ![[Java服务端-知识-BASE#Spring 技术栈设计空间]]

![[Week06-Spring 技术栈.canvas]]

> 看图记忆：Spring 技术栈按“关注点”横向分层。先理解 IoC/AOP 这两个地基与增强层，再看 MVC 和 MyBatis 如何分别处理入口和出口，最后 Spring Boot 负责把各层胶水式整合。
---
## 模块一：网络通信基石（HTTP 协议）

**核心职责**：定义前后端交互的“通用语言”与“快递单号规范”。

### 知识点
- HTTP 是无状态、基于 TCP/IP 的应用层协议。
- 常见方法：GET（查）、POST（增）、PUT（改）、DELETE（删）、PATCH（部分改）——对应 RESTful 风格。
- **HTTP 演进**：HTTP/1.1（持久连接、管线化）→ HTTP/2（二进制分帧、多路复用、头部压缩）→ HTTP/3（基于 QUIC/UDP，解决队头阻塞）。

#### ![[Java服务端-知识-BASE#比较视角：HTTP 请求 vs 响应]]

> 协同记忆：请求和响应的结构是对称的——都有“行 + 头 + 体”。区别只在第一行：请求告诉服务器“我要什么”，响应告诉客户端“结果怎样”。

**状态码分类**：

#### ![[Java服务端-知识-BASE#HTTP 状态码分类速查]]

**常见请求头**：

#### ![[Java服务端-知识-BASE#HTTP 常见请求头速查]]

**常见响应头**：

#### ![[Java服务端-知识-BASE#HTTP 常见响应头速查]]

### 逻辑伪代码
```text
客户端构建请求 
  -> DNS解析域名 
  -> 三次握手建立TCP连接 
  -> 发送数据包（GET /api/user HTTP/1.1 Host:xxx ...） 
  -> 服务端解析行/头/体 
  -> 路由匹配 
  -> 业务处理 
  -> 构建响应（200 OK + JSON） 
  -> 四次挥手关闭连接
```

#### HTTP 与 TCP 的关系（图表记忆）

HTTP 本身是无状态的文本协议，它的请求/响应必须依托一条可靠的 TCP 连接。下面的三次握手图是每次 HTTP 请求前的“预热动作”。关于图表记忆法的完整说明见 [[Map-11 网络协议图表记忆法]]。

![[assets/network/tcp-three-way-handshake.png]]

> **看图记忆**：HTTP 请求发出去之前，先走 `SYN → SYN+ACK → ACK` 把 TCP 连接建好；连接建好后才能发送 `GET/POST` 报文。

### 实战代码（Spring 拦截器视角，获取原始协议数据）
```java
public boolean preHandle(HttpServletRequest request) {
    String method = request.getMethod();          // 请求行：GET
    String uri = request.getRequestURI();         // /api/user
    String token = request.getHeader("Authorization"); // 请求头
    // 请求体通常在 Controller 中用 @RequestBody 自动解析
    return true;
}
```

### 底层源码透视
- Tomcat 中的 `CoyoteAdapter` 负责将 `Socket` 流解析为 `Request` 对象，再封装为 `ServletRequest` 交给 Servlet 容器。  
- `HttpServletRequest` 的所有 getter 方法最终都是从底层 `Socket` 输入流中按协议格式解析出来的。

### 课堂实操：一个网址的全旅程与开发者工具（2026-09-10 晚课）

> 课堂结论：输入网址的本质追问是"消息经历了什么"——**前 3 步是网络（DNS→TCP→HTTP 格式），后面全是服务端**（网关→微服务→鉴权→缓存→业务）。HTTP 无状态，登录态之类全部由应用层规定和维护。
> 课堂定位语：后台玩的就是数据，"怎么保证数据有效、怎么保证数据安全"是所有面试的实质；与数据无关的不是重点。

#### ![[Java服务端-知识-BASE#浏览器输入网址流程]]

#### ![[Java服务端-知识-BASE#比较视角：短连接 vs 伪长连接]]

#### ![[Java服务端-知识-BASE#Chrome 开发者工具四面板速查]]

#### ![[2026-09-10 HTTP 旅程与开发者工具.canvas]]

**课堂验证链路**：`ping baidu.com` 看 DNS 解析（TCP 只认 IP 的证据）→ F12 打开 Network 刷新页面 → 点开任一请求看 Headers 三段结构 → 观察 `User-Agent`（连客户端版本号都暴露）→ 找一条 `Provisional headers` 的请求（未真正发出）。

⚠️ **课堂要点与提醒**：
1. **ServerSocket 视角**：`new ServerSocket(8080).accept()` 拿到的是原始字节流，按 HTTP 格式才能读出"行+头+体"——TCP 只是搬运工，报文格式是应用层约定。
2. **截图可改**：预测帖诈骗用伪造截图行骗；做互联网技术要确认技术风险来源（课堂安全提醒）。
3. **课程预告**：spring-MVC 与 spring-boot-MVC（纯 boot-MVC 也很少用）；3 个核心理论收官——动态代理、对象生命周期、动态装载；架构师阶段关键词：多级缓存、消息队列、CDN、负载均衡。
4. **课堂练习（公告系统）**：表 = 标题-内容-时间（降序），前端触发查询 `SELECT ... ORDER BY time DESC LIMIT 9`——数据结构与查询语句设计。

### 课堂实操：HTTP 方法、跨域与状态码面试点（2026-09-11）

> 课堂结论：方法表不用死记——**实际工作 99% 是 GET+POST**（POST 替代 PUT/DELETE）；URI 回答"是谁"、URL 回答"在哪怎么去"；跨域放行与否**由服务器决定**，浏览器只执行服务器的决定。状态码是面试官重点。
> 课堂定位语：C/S 架构可以不用 HTTP 通讯，B/S（浏览器/服务器）一般必须用。

#### ![[Java服务端-知识-BASE#HTTP 请求方法速查]]

#### ![[Java服务端-知识-BASE#比较视角：URI vs URL]]

#### ![[Java服务端-知识-BASE#跨域 CORS 速查]]

**课堂验证链路**（全在浏览器 F12 Network 完成）：打开百度首页 → 任一接口看 **GET 请求行**（参数明文拼在 URL：`GET /api/login.do?username=...&pwd=... HTTP/1.1`）→ 逐行看请求头（`Host` / `Connection: keep-alive` / `sec-ch-ua` 客户端提示 / `User-Agent` / `Accept` / `Cookie`）→ 切到 Response headers 看**真实 CORS 四件套**（百度实例：`Access-Control-Allow-Origin: https://www.baidu.com` 是具体域名而非 `*`；`Access-Control-Max-Age: 86400`）→ 看 `Set-Cookie` 下发（`Domain/Expires/Secure/SameSite=None`）→ 刷新看 `200 OK (from disk cache)` 缓存命中。

⚠️ **踩坑与易错**：
1. **POST"较安全"是错觉**：仅指参数不在 URL/浏览器历史里，**不是加密**——HTTPS 才是加密。
2. **401/403 实战**：浏览器的挑战-响应会弹原生丑登录框，实际项目都回 200 再重定向登录页。
3. **Apifox 请求失败先看代理**：`read ECONNRESET` +「更换 Proxy」提示是工具代理问题，不是服务端问题。
4. **User-Agent 会说真话**：连客户端应用名和版本都暴露（36氪等 APP 要改 UA 才返回内容）；`sec-ch-ua`/`Sec-Fetch-*` 是新一代客户端提示头。
5. **Host 头必带**：HTTP/1.1 必需——一张网卡多域名靠它区分（堡垒机内外网按 IP 分发到不同路径）。

---
## 模块二：Spring IoC 容器（控制反转与依赖注入）

**核心职责**：接管对象的“生老病死”，解耦业务模块之间的硬编码依赖。

### 知识点
- **容器概念**：存放和管理 Bean 的场所（如 `ApplicationContext`），负责对象的创建、装配、生命周期管理。
- **IoC（控制反转）**：将对象的创建权交给容器，程序员不再 `new` 对象，而是从容器获取。
- **DI（依赖注入）**：容器在创建对象时，自动将其依赖的属性（如 Service 注入到 Controller）设置进去。
- **三大核心**：IoC、AOP、事务管理（声明式事务）。
- **Bean 作用域**：默认单例（Singleton），也可配置原型（Prototype）等。
#### ![[Java服务端-知识-BASE#Spring Bean 生命周期与三级缓存]]
#### ![[Java服务端-知识-BASE#比较视角：IoC vs DI vs DL]]
### 逻辑伪代码
```text
应用启动 
  -> 扫描包路径（ClassPath）或读取XML 
  -> 解析注解（@Component/@Service/@Controller）生成 BeanDefinition 
  -> 依据 BeanDefinition 通过反射实例化（构造器） 
  -> 填充属性（自动装配 @Autowired，按类型/名称查找） 
  -> 执行初始化回调（@PostConstruct） 
  -> 放入单例池（singletonObjects 一级缓存） 
  -> 应用运行 
  -> 销毁时执行 @PreDestroy
```

### 实战代码
```java
// 1. 定义 Bean
@Service
public class UserService {
    @Autowired  // 依赖注入
    private UserMapper userMapper;
}
// 2. 获取容器（Spring Boot 中已自动完成）
ApplicationContext ctx = new AnnotationConfigApplicationContext(AppConfig.class);
UserService service = ctx.getBean(UserService.class); // 从容器获取
```

### 底层源码透视
- **入口**：`AbstractApplicationContext.refresh()`，其中 `finishBeanFactoryInitialization()` 会实例化所有单例。
- **核心方法**：`doCreateBean()`（反射实例化）→ `populateBean()`（注入属性，处理 `@Autowired`）。  
- **三级缓存（解决循环依赖）**：
  - `singletonFactories`（三级）→ `earlySingletonObjects`（二级）→ `singletonObjects`（一级）。  
- `DefaultListableBeanFactory` 维护 `Map<String, Object> singletonObjects` 和 `Map<String, BeanDefinition> beanDefinitionMap`。

### 课堂实操：XML 配置方式（2026-09-08，week8/spring-test）

> 课堂对比结论：XML 配置直观、灵活，但过程繁琐、配置项多；注解方式是现代主流。两种方式都会，老项目维护离不开 XML。

#### ![[Java服务端-知识-BASE#比较视角：XML 配置 vs 注解配置]]
#### ![[Java服务端-知识-BASE#XML bean 配置属性速查]]
#### ![[Java服务端-知识-BASE#XML 配置头部声明速查]]

**课堂验证链路**（`com.lanou.Test`）：`ClassPathXmlApplicationContext("application.xml")` → `getBean("myperson")` 观察实例化时机（`lazy-init`）→ `init-method` 打印初始化 → 工厂方式 `getBean("sp")` → `FactoryBean` 方式 `getBean("springPerson")` → 构造器注入 `getBean("mydog", Dog.class)`。

⚠️ **踩坑记录（2026-09-08 已修复，3 个 bug）**：
1. **Lombok 构造器冲突**：`Person` 同时写 `@NoArgsConstructor` 和手写的 `public Person()` → 编译报"已在类中定义了构造器"。自己写了构造器就别加 `@NoArgsConstructor`。
2. **XML 属性名写错**：`<property name="sets">` 应为 `name="list"`——Spring 按 **setter 方法名**传参（去 set 首字母小写），没有 `setSets()` 就运行时才抛 `BeanCreationException`。
3. **Array vs Arrays**：`java.lang.reflect.Array`（反射类，无带参 toString）≠ `java.util.Arrays`（工具类，有 s）。打印数组用 `Arrays.toString()`。

---
## 模块三：Spring AOP（面向切面编程）

**核心职责**：在不入侵业务代码的情况下，统一处理“非业务”逻辑（事务、日志、鉴权、性能监控）。

### 知识点
- **概念**：将分散在各业务中的重复代码（横切关注点）抽取成独立的切面。
- **核心术语**：
  - **切面（@Aspect）**：包含通知和切点的类。
  - **通知（Advice）**：具体增强动作，如 `@Before`、`@After`、`@Around`（最强大）。
  - **切点（@Pointcut）**：定义拦截哪些方法（通过表达式匹配）。
- **动态代理**：有接口时用 **JDK 动态代理**，无接口时用 **CGLIB 字节码增强**。
#### ![[Java服务端-知识-BASE#AOP 核心术语速查]]

#### ![[Java服务端-知识-BASE#比较视角：JDK 动态代理 vs CGLIB]]

#### ![[Java服务端-知识-BASE#AOP 通知类型对照表]]

#### ![[Java服务端-知识-BASE#AOP 代理生成机制速查]]

### 逻辑伪代码
```text
容器初始化 
  -> 扫描切面类（@Aspect） 
  -> 解析 @Pointcut 表达式匹配目标方法 
  -> 为匹配的目标 Bean 生成代理对象（Proxy）替代原始 Bean 
  -> 调用目标方法时 -> 代理拦截 
  -> 执行前置通知 -> 执行目标方法（反射）-> 执行后置/环绕通知 
  -> 返回结果（或抛出异常）
```

### 实战代码
```java
@Aspect
@Component
public class LogAspect {
    // 切点：匹配 service 包下所有方法
    @Pointcut("execution(* com.demo.service.*.*(..))")
    public void serviceMethod() {}

    // 环绕通知（最强大，可控制是否执行原方法）
    @Around("serviceMethod()")
    public Object logExecution(ProceedingJoinPoint pjp) throws Throwable {
        long start = System.currentTimeMillis();
        System.out.println("前置方法：" + pjp.getSignature() + "，参数：" + Arrays.toString(pjp.getArgs()));
        Object result = pjp.proceed(); // 执行原方法
        long end = System.currentTimeMillis();
        System.out.println("后置耗时：" + (end - start) + "ms，结果：" + result);
        return result;
    }
}
```

### 底层源码透视
- **代理创建**：`AbstractAutoProxyCreator` 在 `postProcessAfterInitialization` 时判断是否生成代理。
- **代理实现**：
  - 有接口：`JdkDynamicAopProxy`（`invoke` 拦截）。
  - 无接口：`ObjenesisCglibAopProxy`（通过生成目标类的子类重写方法）。
- **调用链**：`ReflectiveMethodInvocation` 递归执行拦截器链（`List<Object> chain`）与目标方法。

### 课堂实操：三种 AOP 写法演进（2026-09-09，week8/spring-aop-test）

> 课堂结论：三种写法只是"通知和切点声明在哪"的区别，两两等价可互换。课堂评价：接口式太麻烦 → aspect 式是过渡 → **注解式是主流**。一个项目三套配置（`application-advisor.xml` / `application-aspect.xml` / `application-annotation.xml`），同一 `Main` 按参数切换，输出对照学习。

#### ![[Java服务端-知识-BASE#比较视角：三种 AOP 配置方式]]

#### ![[assets/canvas/2026-09-09 Spring AOP 课堂流程图.canvas]]

**课堂验证链路**（`com.lanou.Main` + 参数 `advisor` / `aspect` / `annotation`）：同一 `UserService` 依次跑 `logic()`（无返回值）、`logicWithReturn()`（有返回值）、`logicThrow()`（抛异常），三种方式各观察一次：

- **正常链**：`@Before` → [目标方法] → `@AfterReturning` → `@After`（⚠️ 后置在返回之后）。
- **环绕包裹**：`@Around` 前 → 上述整条链 → `@Around` 后，`pjp.proceed()` 放行。
- **异常链**：`@Before` → [目标方法抛异常] → `@AfterThrowing` → `@After`（⚠️ `@After` 类似 finally，照常执行；`@AfterReturning` 不执行）。

⚠️ **踩坑记录（2026-09-09 课堂真实踩坑）**：
1. **缺 `aspectjweaver` 依赖**：`spring-aop` 只负责代理，解析 `@Aspect`/`execution` 需要 AspectJ 织入器，缺了切面静默不生效。
2. **JoinPoint 选错包**：IDE 自动补全选 `org.aopalliance.intercept.Joinpoint`（AOP 联盟接口）→ 启动报 `BeanPostProcessor before instantiation of bean failed`；通知方法必须用 `org.aspectj.lang.JoinPoint`，环绕通知用 `ProceedingJoinPoint`。
3. **`@Around` 不调用 `proceed()`**：课堂演示 `around` 直接 `return null`，目标方法被阻断（控制台没有业务输出）——环绕通知是最大风险面，可替换目标方法执行与返回值，生产代码需重点 code review。

### 课堂实操：声明式事务与注解式改造（2026-09-10，week8/spring-mybatis-test）

> **前置**：本实操的"实验装置"是模块五的 Spring 整合 MyBatis（数据源 + SqlSessionFactory + Mapper 扫描三件套），事务概念本身只依赖模块三 AOP——读不懂配置可先跳模块五的课堂实操再回来。
> 课堂结论：声明式（XML）写得少但方法名固定，靠切点表达式圈定；注解式逐方法配置但命名灵活（`@Transactional` 标哪算哪）。事务本质是 **AOP 的环绕通知**：方法正常返回走 commit，抛异常走 rollback，回滚与否是业务判断不是技术默认。

#### ![[Java服务端-知识-BASE#声明式事务配置速查]]

#### ![[Java服务端-知识-BASE#七大传播特性速查]]

#### ![[assets/canvas/2026-09-10 事务注解式改造流程图.canvas]]

详见 [[2026-09-10 Spring 声明式事务 课堂笔记整理]]。

**课堂验证链路**（`com.lanou.Text` + 参数 `xml` / `anno`）：同一 `addUser`（插入 + 人为抛异常），两种模式各跑一次后查表记录数——

- **xml 模式**（声明式，`application.xml`）：无 `rollback-for`，默认只回滚 RuntimeException，受检异常**照样提交** → 记录数 **1** = 没回滚。
- **anno 模式**（注解式，`application-annotation.xml` + `UserServiceAnno`）：`@Transactional(rollbackFor = Exception.class)` → 记录数 **0** = 真回滚。

⚠️ **踩坑记录（2026-09-10 课堂真实踩坑）**：
1. **切点把类当包写**：`execution(* com.lanou.service.UserService..*.*)` 中 `UserService..` 是"包下递归"语法，`UserService` 是类 → 匹配不到任何方法，事务**静默失效**（启动不报错）。改 `execution(* com.lanou.service.UserService.*(..))` 后实证修复（记录数 1→0）。
2. **mybatis-spring 的"假回滚"**：无事务时 `SqlSessionTemplate` 执行完即 close，连接归还前触发 rollback——日志里能看到 rollback 字样但数据已提交，别被日志骗了，**以查表记录数为准**。
3. **缺 `aspectjweaver`**：事务代理和 AOP 切面共用同一套代理机制，缺依赖时同样静默失效。

---

## 模块四：Spring MVC（Web 接入层）

**核心职责**：接收 HTTP 请求，解析参数，调用业务层，返回 JSON/视图。

### 知识点
- **核心组件**：`DispatcherServlet`（前端控制器）统一拦截所有请求。
- **RESTful 风格**：URL 定位资源，HTTP 动词（GET/POST/PUT/DELETE）定义动作。
- **常用注解**：
  - `@RestController` = `@Controller` + `@ResponseBody`（返回 JSON）。
  - `@RequestMapping`、`@GetMapping`、`@PostMapping`、`@PathVariable`、`@RequestBody`。
- **全局单例**：`@Controller` 和 `@Service` 默认单例，避免在实例变量中保存请求状态。
- **异常处理**：`@RestControllerAdvice` + `@ExceptionHandler` 统一处理业务异常，返回统一格式。

#### ![[Java服务端-知识-BASE#Spring MVC 请求处理链速查]]

### 逻辑伪代码
```text
HTTP 请求 
  -> DispatcherServlet 拦截（doDispatch） 
  -> 根据 URL 找 HandlerMapping（定位到 Controller 的 Method） 
  -> HandlerAdapter 执行 Method 
  -> 参数解析器（ArgumentResolver）将 JSON/参数绑定到入参 
  -> 调用 Controller 方法（内部调用 Service） 
  -> 返回值处理器（ReturnValueHandler）利用 HttpMessageConverter 转为 JSON 
  -> 返回响应
```

### 实战代码
```java
// 1. Controller 层（接入层）
@RestController
@RequestMapping("/api/users")
public class UserController {
    @Autowired
    private UserService userService;

    @PostMapping("/login")
    public RestResult login(@Valid @RequestBody LoginReq req) {
        return RestResult.ok(userService.doLogin(req));
    }
}
// 2. Service 层（业务层）+ 异常处理
@Service
@Slf4j
public class UserService {
    public String doLogin(LoginReq req) {
        if ("admin".equals(req.getName())) {
            throw new BusinessException("10001", "账号已冻结");
        }
        return "token123";
    }
}
// 3. 全局异常处理（体现 AOP 思想）
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(BusinessException.class)
    public RestResult handle(BusinessException e) {
        return RestResult.fail(e.getCode(), e.getMessage());
    }
}
```

### 底层源码透视
- `DispatcherServlet.doDispatch()` 为核心入口。
- `RequestMappingHandlerAdapter` 利用 `HandlerMethodArgumentResolver` 解析参数，利用 `HandlerMethodReturnValueHandler` 处理返回值。
- `@ResponseBody` 由 `RequestResponseBodyMethodProcessor` 处理，内部使用 `HttpMessageConverter`（如 `MappingJackson2HttpMessageConverter`）将对象序列化为 JSON。

### 课堂实操：从原生 Servlet 到第一个 Spring Boot（2026-09-11，day-8-5-cgitest → myfirstspringboot）

> 课堂结论：**声明式和注解式是两个时代的产物**。原生 Servlet 时代，每加一个功能 = 一个新类 + doGet/doPost + 一条 web.xml mapping，最大文件会变成 web.xml；Spring MVC 让一个 DispatcherServlet 接住所有请求再分发；Spring Boot 内嵌 Tomcat + 全注解，连 web.xml 都删掉——**约定大于配置**。
> 教师强调：MyBatis 和 Spring 熟练度有点低了，**Spring Boot 课后作业要求写 5 遍**，真的非常重要。

#### ![[Java服务端-知识-BASE#Servlet 与 web.xml 最小配置速查]]

#### ![[2026-09-11 从 Servlet 到 Spring Boot.canvas]]

**演进验证链路**（三个时代各跑一次）：原生 Servlet（UserServlet + web.xml，Tomcat 9 外挂运行，`/user.do` 进 doGet）→ MVC 接管（web.xml 只配 DispatcherServlet + `contextConfigLocation`，`UserController` 用 `@RequestMapping` 分发）→ Boot 项目（myfirstspringboot，`start.spring.io` 生成，勾选 Web/Security/MyBatis/MySQL Driver，`/User/login?username=test&pwd=123` 直达方法，参数按名字自动装配，返回对象自动变 JSON）。

⚠️ **踩坑记录（2026-09-11 课堂真实踩坑）**：
1. **jakarta/javax 混用直接 500**：Tomcat 9 是 javax 世界，import 了 `jakarta.servlet.*` 就报「实例化 Servlet 类异常」。两条解法：换 javax import（配 Tomcat 9），或升级 Tomcat 10+。面试被问 Tomcat 版本必答此坑。
2. **版本不匹配三连**：Tomcat 9 配不上 Spring 7（基线 Jakarta EE 11，最低 Tomcat 11），报 `BeanDefinitionStoreException: Failed to read candidate component class`；Spring Boot 4.1.1 项目要用 JDK 17。⚠️ 版本问题不认识报错就查"基线要求"。
3. **`/login` 被 Spring Security 抢占**：加了 Security 依赖后所有请求进默认登录页（Please sign in）——不是代码错了，是安全框架拦的。路径换一层（如 `/User/login`）或配置放行。
4. **阿里云 Initializr 镜像连不上**：`start.aliyun.com` Connection refused，换成官方 `start.spring.io` 即可。
5. **Mapper 扫描两种姿势**：`@Repository` 不够稳，启动类加 `@MapperScan("com.lanou...mapper")` 或 `mybatis.mapper-locations` 配 XML 位置。

**课后作业**：MyBatis 项目自建库——用户表（id/phonenum/gender/email）+ 地址表（省/市/县/详细地址），两个 Mapper 各实现增删改查并测试；**Spring Boot 项目写 5 遍**。

---
## 模块五：MyBatis（ORM 数据持久层）

**核心职责**：将 Java 对象与数据库表字段互转，处理复杂的动态 SQL，简化 JDBC 操作。

### 知识点
- **ORM（对象关系映射）**：表 ↔ 实体类，字段 ↔ 属性。
- **核心对象**：
  - `SqlSessionFactory`（全局单例，生产 `SqlSession`）。
  - `SqlSession`（线程私有，代表一次数据库会话）。
- **Mapper 接口**：通过动态代理实现，无需实现类。
- **ResultMap vs ResultType**：
  - `resultType`：要求字段名与属性名完全一致（可配合驼峰映射）。
  - `resultMap`：可自定义映射（包括一对多、多对一关联）。
- **分页**：
  - **物理分页**：使用 `LIMIT` 语句，性能好，推荐。
  - **逻辑分页**：`RowBounds` 全部查出再截取，不推荐大数据量。
- **常用插件**：PageHelper（物理分页拦截器）。
#### ![[Java服务端-知识-BASE#比较视角：物理分页 vs 逻辑分页]]

### 逻辑伪代码
```text
加载配置（YAML/XML）-> 构建 SqlSessionFactory 
-> 获取 SqlSession 
-> 获取 Mapper 代理对象（JDK动态代理） 
-> 调用 Mapper 方法 
-> 代理解析 Mapper.xml 中的 SQL 
-> 动态拼接 SQL（if/where/foreach） 
-> 设置参数（PreparedStatement，防止 SQL 注入） 
-> 执行 SQL 
-> 根据 ResultMap/ResultType 反射填充实体 
-> 返回 List/对象
```

### 实战代码
```java
// 1. Mapper 接口
@Mapper
public interface UserMapper {
    List<User> pageQuery(@Param("name") String name, @Param("offset") int offset, @Param("size") int size);
}
```
```xml
<!-- 2. Mapper.xml：ResultMap + 动态 SQL + 物理分页 -->
<resultMap id="UserMap" type="com.demo.entity.User">
    <id column="user_id" property="userId"/>
    <result column="user_name" property="userName"/> <!-- 下划线转驼峰 -->
</resultMap>

<select id="pageQuery" resultMap="UserMap">
    SELECT * FROM t_user
    <where>
        <if test="name != null and name != ''">
            user_name like concat('%', #{name}, '%')
        </if>
    </where>
    limit #{offset}, #{size}  <!-- 物理分页 -->
</select>
```
```java
// 3. 使用 PageHelper 插件（更优雅）
@Service
public class UserService {
    public PageInfo<User> queryPage(int pageNum, int pageSize) {
        PageHelper.startPage(pageNum, pageSize); // 开启分页，拦截器会自动拼接 limit
        List<User> list = userMapper.findByCondition(null);
        return new PageInfo<>(list);
    }
}
```

### 底层源码透视
- **动态代理**：`MapperProxy` 的 `invoke` 拦截接口调用，最终执行 `MapperMethod.execute()`。
- **SQL 解析**：`Configuration` 缓存 `MappedStatement`（含 SQL 源码），`DefaultSqlSession` 执行查询时，`BoundSql` 解析 `#{}` 为 `?`（PreparedStatement 占位符）。
- **分页插件原理**：实现 `Interceptor`，在 `Executor` 执行前修改 `BoundSql`，自动拼接 `limit`，并执行 `count` 查询总条数。

### 课堂实操：Spring 整合 MyBatis（2026-09-08，week8/spring-mybatis-test）

> 把 MyBatis 的全部对象创建权交给 Spring：数据源、SqlSessionFactory、Mapper 代理都是容器里的 Bean，业务代码只写 Service。

#### ![[Java服务端-知识-BASE#Spring 整合 MyBatis 三步配置（XML 方式）]]

**入口代码**（`com.lanou.Main`）：
```java
ApplicationContext context = new ClassPathXmlApplicationContext("application.xml");
UserService service = (UserService) context.getBean("user"); // component-scan 扫入
service.hello();
```
对比记忆：纯 MyBatis 手动 `SqlSessionFactoryBuilder → SqlSessionFactory → SqlSession → getMapper`；Spring 整合后只需 `getBean` + `@Autowired`，SqlSession 生命周期由 `SqlSessionTemplate` 托管。

---

## 模块六：Spring Boot 与 SSM 整合（集大成者）

**核心职责**：约定优于配置，通过起步依赖和自动装配简化 SSM 整合的繁琐 XML。

### 知识点
- **SSM 劣势**：XML 配置繁琐（web.xml、spring.xml、mybatis-config.xml），依赖版本冲突，部署麻烦。
- **Spring Boot 核心**：
  - `@SpringBootApplication` = `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan`。
  - **自动配置**：基于 `META-INF/spring.factories`（或 `AutoConfiguration.imports`）和 `@Conditional` 条件注解（如 `@ConditionalOnClass`）决定是否加载配置。
  - **内嵌 Tomcat**：无需部署 WAR 包，直接运行 Jar。
- **配置简化**：`application.yml` 替代多个 XML，提供类型安全的属性绑定（`@ConfigurationProperties`）。

#### ![[Java服务端-知识-BASE#比较视角：常见 Spring Starter]]

#### ![[Java服务端-知识-BASE#Spring Boot 自动装配条件注解速查]]

#### ![[Java服务端-知识-BASE#比较视角：Maven Archetype vs Spring Initializr]]

### 逻辑伪代码
```text
main 方法运行 SpringApplication.run 
  -> 加载 spring.factories 中的 EnableAutoConfiguration 列表 
  -> 根据 @Conditional 条件过滤（如 classpath 存在 DataSource 才自动配置数据源） 
  -> 自动配置 DataSource、SqlSessionFactory、TransactionManager 
  -> 加载 application.yml 属性绑定到 @ConfigurationProperties 
  -> 将配置好的 Bean 注入容器 
  -> 应用启动完成（彻底告别 web.xml / applicationContext.xml）
```

### 实战代码
```yaml
# application.yml（替代繁琐 XML）
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/test
    username: root
    password: 123
mybatis:
  mapper-locations: classpath:mapper/*.xml
  configuration:
    map-underscore-to-camel-case: true  # 开启驼峰
```
```java
@SpringBootApplication
@MapperScan("com.demo.mapper")  // 整合 MyBatis
public class Application {
    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }
}
```

### 底层源码透视
- `@EnableAutoConfiguration` 通过 `AutoConfigurationImportSelector` 读取 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`（Spring Boot 2.7+）。
- 关键条件注解：`@ConditionalOnMissingBean`（允许用户自定义覆盖默认配置）、`@ConditionalOnClass`（确保依赖存在时才生效）。
- 例如 `DataSourceAutoConfiguration` 内部使用 `@ConditionalOnClass({ DataSource.class })`，只有引入 JDBC 驱动时才自动配置数据源。

---

### Spring Boot 分层架构与职责边界

```
Controller（边界层）
    ↓ 调用
Service（核心层 / 业务用例）
    ↓ 调用
Repository / Mapper（基础设施层）
    ↓ SQL
Database
```

**关键原则**：
- **Controller** 只做三件事：参数解析 → 调用 Service → 响应格式化。
- **Service** 方法名体现业务意图，如 `transferFunds`、`cancelOrder`，而非 `updateUser`。
- **Repository** 只负责对象映射与查询，不包含业务逻辑。
- **依赖方向必须外向内**：Controller → Service → Repository，禁止反向依赖。

#### ![[Java服务端-知识-BASE#Spring 分层架构职责速查]]

**构造器注入优于字段注入**：

```java
// 推荐
@RestController
public class UserController {
    private final UserService userService;
    public UserController(UserService userService) {
        this.userService = userService;
    }
}
// 不推荐（隐藏依赖、单元测试需反射）
@RestController
public class UserController {
    @Autowired
    private UserService userService;
}
```

#### ![[Java服务端-知识-BASE#比较视角：构造器注入 vs 字段注入]]

---

### 统一返回契约与全局异常

**统一返回对象 RestObject**：

```java
@Data
@AllArgsConstructor
@NoArgsConstructor
public class RestObject<T> {
    private String traceId;          // 链路追踪 ID
    private long timestamp;          // 响应时间戳
    private int code;                // 业务状态码
    private String msg;              // 用户友好提示
    private T data;                  // 实际载荷
}
```

**全局异常处理**：

```java
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BusinessException.class)
    public RestObject handleBusiness(BusinessException e) {
        return new RestObject(null, System.currentTimeMillis(), e.getCode(), e.getMessage(), null);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public RestObject handleValidation(MethodArgumentNotValidException e) {
        Map<String, String> errors = e.getBindingResult().getFieldErrors().stream()
            .collect(Collectors.toMap(FieldError::getField, FieldError::getDefaultMessage));
        return new RestObject(null, System.currentTimeMillis(), 400, "参数校验失败", errors);
    }

    @ExceptionHandler(Exception.class)
    public RestObject handleUnknown(Exception e) {
        log.error("未捕获异常", e);
        return new RestObject(null, System.currentTimeMillis(), 500, "系统繁忙，请稍后重试", null);
    }
}
```

**关键点**：
- 业务异常不需要打印堆栈，系统异常必须记录完整堆栈。
- 错误码建议用枚举统一管理，避免魔法数字散落。

#### ![[Java服务端-知识-BASE#统一返回契约设计点速查]]

---

### 依赖治理与版本避坑

**最小可运行 Web 项目依赖**：

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.3.0</version>
</parent>

<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
</dependencies>
```

**版本避坑**：
- 截至 2026 年，Spring Boot 官方长期支持版本为 **3.x**（Java 17/21），并不存在 4.x 正式版。
- `llll/` 和 `first/` 项目中配置的 `4.0.7`、`4.1.0` 需要回退到 3.x 才能正常构建。
- 常用 starter 区别：
  - `spring-boot-starter`：最基础，不含 Web。
  - `spring-boot-starter-web`：内嵌 Tomcat + Spring MVC。
  - `spring-boot-starter-webmvc`：与 `web` 类似，但 artifact 命名不同。

---

### 生产韧性

**优雅关闭与健康检查**：

```yaml
server:
  shutdown: graceful        # 开启优雅停机

spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s

management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus
```

**事务管理最佳实践**：
- `@Transactional` 放在 Service 层具体方法上。
- 显式声明 `rollbackFor = Exception.class`，默认只回滚 `RuntimeException`。
- 事务方法内部不要调用外部服务或发消息，避免“消息先发后回滚”。

---

## 模块七：注解式编程专题

**核心职责**：理解 Java 注解机制与 Spring 注解式编程体系，能把"贴标签 → 框架识别 → 代理/反射落地"的完整链条串起来。

### 知识点
- **注解本质**：给编译器 / 框架 / 运行时看的元数据标签，本身不直接改变程序逻辑。
- **Java 注解基础**：元注解（`@Retention`、`@Target`、`@Documented`、`@Inherited`、`@Repeatable`）、内置注解（`@Override`、`@Deprecated`、`@SuppressWarnings`、`@FunctionalInterface`）、自定义注解、反射读取。
- **Spring 注解体系**：
  - IoC/DI：`@Component` / `@Service` / `@Controller` / `@Repository`、`@Autowired`、`@Qualifier`、`@Value`、`@Configuration`、`@Bean`
  - AOP：`@Aspect`、`@Pointcut`、`@Before`、`@After`、`@Around`、`@AfterReturning`、`@AfterThrowing`、`@EnableAspectJAutoProxy`
  - 事务：`@Transactional`
  - MVC：`@RestController`、`@RequestMapping`、`@GetMapping`、`@PostMapping`、`@RequestBody`、`@PathVariable`、`@RequestParam`
  - Boot：`@SpringBootApplication`、`@ConditionalOnClass`、`@ConditionalOnMissingBean`、`@ConfigurationProperties`、`@MapperScan`

#### ![[Java服务端-知识-BASE#Java 注解基础速查]]

#### ![[Java服务端-知识-BASE#Spring 核心注解速查]]

#### ![[Java服务端-知识-BASE#比较视角：声明式配置 vs 注解式配置 vs 约定式配置]]

### 逻辑伪代码
```text
定义自定义注解（指定 @Target + @Retention(RUNTIME)）
  -> 运行时通过反射扫描类 / 方法 / 字段上的注解
  -> 框架（Spring / AOP）识别注解并生成代理或装配依赖
  -> 业务代码只贴标签，横切行为由框架统一处理
```

### 实战代码

#### 1. 自定义注解 + AOP 实现方法耗时统计
```java
// 1. 定义注解
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface LogExecutionTime {
    String value() default "";
}

// 2. 切面识别该注解
@Aspect
@Component
public class LogAspect {
    @Around("@annotation(logExecutionTime)")
    public Object around(ProceedingJoinPoint pjp, LogExecutionTime logExecutionTime) throws Throwable {
        long start = System.currentTimeMillis();
        Object result = pjp.proceed();
        long cost = System.currentTimeMillis() - start;
        System.out.println(pjp.getSignature() + " 耗时 " + cost + "ms");
        return result;
    }
}

// 3. 业务方法贴标签
@Service
public class OrderService {
    @LogExecutionTime
    public void createOrder() { ... }
}
```

#### 2. Spring Boot 常用注解组合
```java
@SpringBootApplication
@MapperScan("com.demo.mapper")
public class Application { ... }

@RestController
@RequestMapping("/api/users")
public class UserController {
    @Autowired
    private UserService userService;

    @PostMapping("/login")
    public RestResult login(@RequestBody LoginReq req) {
        return RestResult.ok(userService.doLogin(req));
    }
}

@Service
public class UserService {
    @Transactional(rollbackFor = Exception.class)
    public String doLogin(LoginReq req) { ... }
}
```

### 底层源码透视
- **注解解析入口**：Spring 通过 `AnnotatedElementUtils` 读取类 / 方法上的注解，决定如何装配或生成代理。
- **AOP 代理创建器**：`AnnotationAwareAspectJAutoProxyCreator` 识别 `@Aspect` 切面与 `@Transactional` 等事务注解，在 Bean 初始化之后包装代理。
- **Boot 自动配置**：`@EnableAutoConfiguration` 通过 `AutoConfigurationImportSelector` 读取 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`，再用 `@ConditionalOnClass` / `@ConditionalOnMissingBean` 等条件注解过滤。

### 课堂验证链路
1. 新建一个 `@LogExecutionTime` 自定义注解， retention 分别试 `SOURCE`、`CLASS`、`RUNTIME`，观察 AOP 切面是否生效——只有 `RUNTIME` 能读到。
2. 同一功能分别用 XML、注解、Spring Boot 三种方式实现，对比代码量与配置量。

### 踩坑与易错点
1. **自定义注解 retention 写错**：`SOURCE` / `CLASS` 在运行时不可见，AOP 切面会静默失效。
2. **`@Around` 忘记 `proceed()`**：业务方法被阻断，只执行前置逻辑。
3. **`@Transactional` 标在 private 方法 / 类内自调用**：均不走代理，事务失效。
4. **组件扫描包范围错误**：`@SpringBootApplication` 默认只扫启动类所在包，业务类放错包会报 `NoSuchBeanDefinitionException`。
5. **切面类没加 `@Component`**：只有 `@Aspect` 不会被 Spring 扫描，代理不会生成。

---

## 模块八：工程化项目交付（项目期）

**核心职责**：将技术落地为可协作、可测试、可追溯的企业级产物。

### 知识点
- **Git 协作**：Feature Branching 模型（从 develop 拉取 feature 分支，完成后合并）。
- **接口文档**：使用 Swagger/OpenAPI 3.0（`@Operation` 注解）生成可视化文档。
- **单元测试与回归测试**：
  - `@SpringBootTest` + `MockMvc`（模拟 HTTP 请求，不启动真实端口）。
  - 回归测试：每次修改后运行全量 JUnit 用例，确保旧功能未受影响。
- **文件管理**：统一文件上传下载路径，使用 `MultipartFile`。
- **项目规范**：需求文档、接口设计文档、功能测试文档、回归测试文档集中管理。

### 逻辑伪代码（Git + 测试流程）
```text
产品需求文档 
  -> 后端拆解接口设计（Swagger YAML） 
  -> 基于 develop 拉取 feature-login 分支 
  -> 编写代码（Controller/Service/Mapper） 
  -> 单元测试（@SpringBootTest + MockMvc） 
  -> 接口测试（Postman Newman 自动化） 
  -> 合并回 develop 
  -> 提测前回归测试（运行全量 JUnit） 
  -> 版本 Tag 发布
```

### 实战代码（测试与文档）
```java
// 1. 接口文档（Swagger 注解）
@Operation(summary = "用户登录接口", description = "返回 JWT Token")
@PostMapping("/login")
public RestResult login(@Valid @RequestBody LoginReq req) { ... }

// 2. 回归测试（JUnit + MockMvc）
@SpringBootTest
@AutoConfigureMockMvc
public class UserControllerTest {
    @Autowired
    private MockMvc mockMvc;

    @Test
    public void testLogin() throws Exception {
        mockMvc.perform(post("/api/users/login")
                .content("{\"name\":\"admin\"}")
                .contentType(MediaType.APPLICATION_JSON))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value("0000"));
    }
}
```

### 底层源码透视
- `spring-boot-starter-test` 中的 `MockMvc` 底层复用 `DispatcherServlet`，但未启动真实端口，加快测试执行速度。
- Git 合并冲突基于 `Git Merge` 或 `Rebase`，使用 `git diff` 解决冲突。

---

## 模块化记忆脑图（串连全貌）

```text
请求入口Postman/浏览器
    ↓
[模块四：Spring MVC] (DispatcherServlet 路由分发)
    ↓ (调用)
[模块二：IoC 容器] (从单例池获取 Service 实例，并注入 Mapper)
    ↓ (调用)
[模块五：MyBatis] (通过代理执行 SQL，返回实体)
    ↓ (返回)
[模块三：AOP] (环绕整个调用链，记录日志/处理事务)
    ↓
[模块七：注解式编程] (贴标签 → 框架识别 → 代理落地)
    ↓
返回 JSON 响应
```

**记忆口诀**：
> **MVC 接客找服务，IOC 容器管仓库；**<br>
> **MyBatis 下库拿数据，AOP 切面记日志；**<br>
> **注解贴标签省配置，Boot 一键全自动；**<br>
> **工程化收尾保交付，八块拼图连成线。**

---

以上八个模块涵盖了从网络通信到框架核心、数据持久化、自动装配、注解式编程直至工程化交付的完整链条，每个模块均以 **知识点→逻辑伪代码→实战代码→源码透视** 的固定节奏呈现，便于你反复记忆和面试时按模块展开。

---

## 课堂练习

- [[Spring Boot 入门练习-llll]]：一个最简三层架构 + 统一返回对象 `RestObject` 的入门项目。

---

## 延伸阅读

> 上文已将 HTTP/Spring Boot 的核心架构内容整合进主线。如需查看依赖解析、版本避坑与更完整的生产案例，可延伸阅读：

- [[专题复习/Spring Boot 入门项目依赖解析]]

### Gray 2026-08-24 问答索引

| 主题 | 入口 |
| :--- | :--- |
| 代码承重墙 | [[2026-08-24 问答主题索引\|Q15 代码承重墙]] |