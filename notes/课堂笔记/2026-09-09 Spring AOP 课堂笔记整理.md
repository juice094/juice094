---
title: "Spring AOP 课堂笔记整理（2026-09-09）"
date: 2026-09-09
tags: ["课程", "spring"]
source: 手写笔记/2026-09-09 手写笔记.md（42 张课堂截图转写整理）
---

# Spring AOP 课堂笔记整理

## 课堂流程图 Canvas

![[assets/canvas/2026-09-09 Spring AOP 课堂流程图.canvas]]

> 原始材料：`2026-09-09 手写笔记`（已归档 .archive/手写笔记/）（42 张课堂截图，本文已全部转写为文字/代码，图片可不再翻阅）。
> 课堂项目：`week8/spring-aop-test`，目标类 `com.lanou.service.UserService`。

## 一、开场：Spring 面试四大题（老师预告）

1. **生命周期**（Bean 的创建 → 属性填充 → 初始化 → 销毁）
2. **循环依赖**（三级缓存，是可解决的"已被处理问题"）
3. **动态代理**（JDK / CGLIB，AOP 的底层）
4. **事务失效**（Spring 能管理事务，但有些场景和期望不一样，会产生失效）

> 术语补充：`SPI`（Service Provider Interface，服务提供者接口），MyBatis 对 Spring 核心对象的支持就是通过 SPI 提供的。

## 二、为什么需要 AOP

- OOP（面向对象）解决不了"分散在所有方法里的同一件事"——比如每个方法的出入口都要打日志。
- 工程经验：**定位日志在出入口位置用二分法**；**一个类最多 300 多行代码，超过在工业上被称为灾难**。
- AOP（面向切面编程）：按方法切开，在每个方法前后统一执行横切逻辑（日志、事务、鉴权、性能监控），**不入侵业务代码**。

### 核心概念与比喻

| 术语 | 含义 | 果酱吐司比喻 |
|:---|:---|:---|
| 切点 Pointcut | 哪些方法符合条件、要被拦截 | 切点：哪些位置适合涂果酱 |
| 切面 Aspect | 切点 + 通知所在的类 | 吐司面包（正面背面） |
| 通知/增强 Advice | 具体在拦截位置做什么 | 果酱 |
| 织入 Weaving | 把切面应用到目标对象的过程 | 把果酱涂到面包上 |

## 三、环境准备

```xml
<!-- pom.xml：注解解析需要 aspectjweaver，没有它切面不生效 -->
<dependency>
    <groupId>org.aspectj</groupId>
    <artifactId>aspectjweaver</artifactId>
    <version>1.9.25.1</version>
    <scope>runtime</scope>
</dependency>
```

```java
// 目标类
@Component
public class UserService {
    public void logic() {
        System.out.println("LGC:这个是业务逻辑");
    }
    public String logicWithReturn() {
        System.out.println("LGC: 目标方法已经执行");
        return "李国成";
    }
}
```

## 四、方式一：接口式通知 + `<aop:advisor>`（最早的方式）

实现 Spring 提供的 Advice 接口，再用 `<aop:advisor>` 绑定到切点。

```java
@Component("before")
public class MyBeforeAdvisor implements MethodBeforeAdvice {
    @Override
    public void before(Method method, @Nullable Object[] args, @Nullable Object target) throws Throwable {
        // method  : 目标方法
        // args    : 目标方法的参数
        // target  : 实际执行这个方法的对象
        System.out.print(target.getClass().getName() + "." + method.getName());
        System.out.print("(");
        for (int i = 0; i < args.length; i++) {
            System.out.print(args[i]);
        }
        System.out.println(")");
    }
}
```

```xml
<aop:config>
    <aop:pointcut id="logpc" expression="execution(* com.lanou.service..*.*(..))"/>
    <aop:advisor advice-ref="before" pointcut-ref="logpc"/>
</aop:config>
```

特点：通知类要实现固定接口、方法签名被框架限定，**麻烦但灵活度低**；老师评价"继承又配置"，作为历史演进的第一阶段。

## 五、方式二：切面类 + `<aop:aspect>`（声明式，比 advisor 简单、比注解难）

### 1. 切面类：一个类里写多种通知方法

```java
@Component("logadvisor")
public class LogAdvisor {

    public void before(JoinPoint jp) {
        System.out.println(jp.toLongString());
        System.out.println(jp.toShortString());
        System.out.println(jp.getArgs());
        System.out.println(jp.getTarget());
        System.out.println("这个是前置通知");
    }

    public void after(JoinPoint jp) {
        System.out.println(jp.getSignature().getName());
        System.out.println("这个是后置通知");
    }

    public void afterReturn() {
        System.out.println("这个是返回通知");
    }

    public void afterThrow() {
        System.out.println("这个是异常通知");
    }

    public Object around(ProceedingJoinPoint pjp) {
        System.out.println("这个是环绕通知");
        return null;
    }
}
```

### 2. XML 装配：五种通知挂到同一个切点

```xml
<aop:config>
    <aop:aspect id="log" ref="logadvisor">
        <aop:before           method="before"     pointcut-ref="logpc"/>
        <aop:after            method="after"      pointcut-ref="logpc"/>
        <aop:after-returning  method="afterReturn" pointcut-ref="logpc"/>
        <aop:after-throwing   method="afterThrow" pointcut-ref="logpc"/>
        <aop:around           method="around"     pointcut-ref="logpc"/>
        <aop:pointcut id="logpc" expression="execution(* com.lanou.service..*.*(..))"/>
    </aop:aspect>
</aop:config>
```

### 3. 执行顺序（运行 Main 验证）

正常流程（目标方法无异常）：

```
execution(public void com.lanou.service.UserService.logic())   ← jp.toLongString()
这个是前置通知
LGC:这个是业务逻辑          ← 目标方法本身
这个是后置通知
这个是返回通知
```

⚠️ **环绕通知的特殊性**：上面的 `around` 直接 `return null`，没有调用 `pjp.proceed()`，会**阻断目标方法的执行**——控制台没有"LGC:这个是业务逻辑"。去掉 `<aop:around>` 业务逻辑才正常执行。说明环绕通知是五种通知里权力最大的：目标方法执不执行、返回值是什么，都由它决定。

### 4. 切点表达式

```
execution(* com.lanou.service..*.*(..))
```

- 返回值任意（第一个 `*`）
- `com.lanou.service` 包**及子包**（`..`）
- 任意类的任意方法（`*.*`），任意参数（`(..)`）

## 六、JoinPoint：连接点信息

前置/后置/异常/返回通知都可以声明 `JoinPoint jp` 参数获取被拦截方法的信息：

| 调用 | 输出（以 `logic()` 为例） |
|:---|:---|
| `jp.toLongString()` | `execution(public void com.lanou.service.UserService.logic())` |
| `jp.toShortString()` | 缩写形式签名 |
| `jp.getArgs()` | 目标方法实参数组 `[Ljava.lang.Object;@xxxx` |
| `jp.getTarget()` | 目标对象（代理） `com.lanou.service.UserService@xxxx` |
| `jp.getSignature().getName()` | 方法名 `logic` |

⚠️ **本课踩过的坑**：IDE 自动补全选错包——
- ❌ `org.aopalliance.intercept.Joinpoint`（AOP 联盟的接口）→ 启动报错 `BeanPostProcessor before instantiation of bean failed`
- ✅ `org.aspectj.lang.JoinPoint`（Spring 通知方法要求这个）

⚠️ **环绕通知的参数类型不同**：必须是 `ProceedingJoinPoint pjp`（多了 `proceed()` 方法，用于放行目标方法），且方法返回 `Object`、声明 `throws Throwable`。

## 七、方式三：注解式 AOP

### 1. 三步走

```java
@Aspect                  // ① 声明这是切面
@Component               // ② 交给 Spring 容器管理（两个注解缺一不可）
public class LogAdvisor {

    @Pointcut("execution(* com.lanou.service..*.*(..))")   // ③ 抽取切点
    public void pointCut(){};   // 空方法体，仅作为切入点的"载体/引用名"

    @Before("pointCut()")
    public void before(JoinPoint jp) {
        System.out.println(jp.toLongString());
        System.out.println(jp.toString());
        System.out.println(jp.toShortString());
        System.out.println("这个是前置通知");
    }

    @After("pointCut()")
    public void after(JoinPoint jp) {
        System.out.println("这个是后置通知");
    }

    @AfterThrowing("pointCut()")
    public void afterThrow() {
        System.out.println("这个是异常通知");
    }

    @Around("pointCut()")
    public Object around(ProceedingJoinPoint pjp) throws Throwable {
        System.out.println("这个是环绕通知");
        return "法云耀";   // 甚至可以替换目标方法的返回值
    }
}
```

```xml
<!-- application.xml：纯注解方式也必须开自动代理开关 -->
<aop:aspectj-autoproxy/>
```

运行验证：前置通知的打印出现在目标方法输出之前，织入生效。

### 2. 注解式 vs 声明式对照

| 声明式（XML） | 注解式 |
|:---|:---|
| `<aop:pointcut expression="...">` | `@Pointcut("...")` 空方法 |
| `<aop:before method="before" pointcut-ref="logpc">` | `@Before("pointCut()")` |
| `<aop:after ...>` | `@After("pointCut()")` |
| `<aop:after-throwing ...>` | `@AfterThrowing("pointCut()")` |
| `<aop:around ...>` | `@Around("pointCut()")` |
| 切点改表达式要动 XML | 改一处 `@Pointcut` 即可 |

## 八、课堂总结与作业

**AOP 核心职责**：在不入侵业务代码的情况下，统一处理"非业务"逻辑（事务、日志、鉴权、性能监控）。

- **概念**：把分散在各业务中的重复代码（横切关注点）抽取成独立的切面。
- **核心术语**：切面（@Aspect）、通知（Advice：@Before / @After / @Around 最强大）、切点（@Pointcut，表达式匹配）。
- **动态代理**：有接口用 **JDK 动态代理**，无接口用 **CGLIB 字节码增强**。
- **安全提醒**：环绕通知是最大的风险面——如果环绕通知的字节码被改动，目标方法可以被完全替换，发生严重的代码泄露/篡改事件。生产代码中 `proceed()` 的调用链要重点 code review。

### 课下待办（老师布置）

1. 整理今天的**流程图**与**代码示例**，梳理多种代理/通知格式的**相互替代操作**（三种方式两两等价替换）。
2. 今日知识体系闭环：① 注解生成对象的两种办法（IOC / DI）② AOP 的两种代理使用方式（声明式 / 注解式）。
3. 开始刷**力扣和牛客**的题。
4. **预告：Spring 控制事务**（对应面试题"事务失效"）。
5. 远期：Spring MVC 前端（要求能看得懂、调样式、加密 JS）；两个项目：单节点服务器开发 → 分布式。

---

## 附：三种 AOP 写法速查

| 维度 | 接口 + advisor | 切面类 + aop:aspect | @Aspect 注解 |
|:---|:---|:---|:---|
| 通知写法 | 实现 MethodBeforeAdvice 等接口 | 普通方法 + XML 指定 | 普通方法 + 注解指定 |
| 切点 | `<aop:pointcut>` | `<aop:pointcut>` | `@Pointcut` |
| 绑定方式 | `<aop:advisor advice-ref>` | `<aop:aspect ref>` + 子标签 | 注解 value 引用 |
| 灵活度 | 低（签名被接口限定） | 中 | 高（改注解即可） |
| 课堂评价 | 太麻烦 | 过渡方案 | 主流用法 |
