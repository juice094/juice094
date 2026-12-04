---
title: "2026-09-23 PreAuthorize 与日志埋点 课堂笔记整理"
date: 2026-09-23
tags:
  - 课程
  - spring
  - 服务端
---

# 从 hasRole 到参数化权限表达式，再接到日志埋点

![[2026-09-23 PreAuthorize 与日志埋点 课堂笔记.canvas]]

> 原始材料：exam-system 仓 `未命名.md`（Week-10 课堂流水草稿 + 13 张截图，已逐张转写为下文文字 / 代码，转写不可辨处标 `[?]`，未作编造；草稿已移该仓 `archive/手写笔记/`，原图入回收站）。
> 表格知识上游：`[[Java服务端-知识-BASE]]`（PreAuthorize 表达式 / 日志埋点两表以 BASE 为唯一权威，见文末嵌入）。
> 前情：`[[2026-09-22 RBAC 与 Spring Security 授权 课堂笔记整理]]` 把角色装配进 `getAuthorities()`；本日继续：**权限点怎么用到方法上**——从写死角色走到参数化表达式，最后接全局异常处理与日志埋点的新要求。
> 本日主线：**hasRole 硬编码 → 自定义权限校验服务（@upas）→ 参数化 SpEL 表达式 → 日志埋点新要求**。

## 〇、面试入口：角色不够用了怎么办？

**Q：同一个接口，A 班的老师能出题、B 班的不能，`hasRole` 还够用吗？**

低分答：Controller 里拿到参数再 `if` 判断。（规则又漏回业务代码里，非侵入式破产。）

高分答：把"能不能"抽成一个 **Spring Bean 里的校验方法**，用 `@PreAuthorize` 的 SpEL 表达式调用它，把请求参数传进去——规则仍声明在方法上，粒度可以到字段级，业务代码依旧一行不动。

## 一、第一版：hasRole 写死角色（及它的天花板）

截图 142531 / 142632 / 142644：先在两个接口上写死角色——

```java
// UserController
@PreAuthorize("hasRole('ADMIN')")
public ResultObject addUser(User user) { ... }

// ChoiceQuestionController
@PreAuthorize("hasRole('JAVA_TEACHER')")
public ResultObject createChioceQuestion(ChoiceQuestion choiceQuestion) { ... }
```

够用，但天花板明显：角色是粗粒度标签，"哪个班、哪门课、哪个方向"这类**由请求参数决定的授权**表达不了。草稿原文："根据参数来配置权限，更动态。"

## 二、第二版：自定义权限校验服务 @upas

**权限点入库格式**（截图 143502，SQLyog）：`tb_perm.pkey` 用 `resource:action:scope` 三段——

```text
user:add                       → /api/user/add
question:create:java           → /api/question/choice/create
question:approve:java          → （审批 JAVA 题）
```

**校验服务**（截图 143142 / 143519 / 144106 / 144355 / 150439）：新建 `UserPermAuthorizeService`，Bean 起别名 `upas`，从 SecurityContext 取当前用户、遍历权限点匹配——

```java
@Service("upas")
public class UserPermAuthorizeService {

    public boolean hasClazzCreatQuestionPermission(String perm) {
        User u = (User) SecurityContextHolder.getContext().getAuthen[...]();
        List<UserPermission> up = u.getUserPermissions();
        for (UserPermission upp : up) {
            String permString = upp.getPkey();
            if (permString.contains("create") && permString.contains(perm)) {
                return true;
            }
        }
        return false;   // 截图被截断处，按语义补 [?]
    }
}
```

**Controller 侧**（截图 144438 → 144529 演进）：表达式从空到参数化——

```java
// 中间版：方法参数还没绑进来
@PreAuthorize("@upas.hasClazzCreatQuestionPermission()")

// 终版：把题目所属班级分类传进表达式
@PreAuthorize("@upas.hasClazzCreatQuestionPermission(cq.stage.clazzfy)")
public ResultObject createChioceQuestion(@P("cq") ChoiceQuestion choiceQuestion) { ... }
```

`@P("cq")` 给参数起名，SpEL 里用 `cq.stage.clazzfy` 取值——**权限粒度从"你是谁"细化到"你对你正在操作的这门课能不能出题"**。

## 三、⚠️ 真实踩坑（课堂实录）

1. **`contains` 匹配是粗粒度演示，别进生产**（截图 144355）：`contains("create") && contains("java")` 没有边界语义——`question:create:python` 不含 java 侥幸挡得住，但 `javaweb` 之类子串就能绕过；且 `scope` 为 null 或拼写变体都会误判。正规做法：拆分三段后 `equals` 比对，或白名单正则。
2. **`userPermissions` 可能为 null**：09-22 课堂只装配了角色（控制台 `userPermissions=null`），本日校验方法直接遍历会 NPE——登录装配没补全前，自定义校验先做好判空。
3. **println 当埋点，验证"到底调没调"**（截图 144641）：`System.out.println("hasClazzCreatQuestionPermission start")`——方法没生效时第一问永远是"表达式根本没执行"还是"执行了但返回 false"。正式埋点见第五节。
4. **Bean 别名就是表达式里的名字**：`@Service("upas")` ↔ `@upas.xxx()`，写错名字启动不报错、调用时才炸 [?]。
5. **方法必须 public**：SpEL 外部调用走代理，private/package 方法调不到 [?]（课堂未踩，作为约束记录）。

## 四、本日新要求：全局异常处理器 + 日志埋点（草稿文字，无现场代码）

草稿原文："昨天任务遗留未做：角色权限通过 Spring 处理；今天新要求：全局异常处理器、日志埋点。"

- **背景**："接收的可能不是自己的代码"——线上排障首先依赖日志，不是Debugger。
- **AOP 注解做日志**：切面在方法前后埋点，典型用途是记录业务超高耗时（前置记时间戳、后置算差值、超阈值告警）。
- **技术选型**：`SLF4J` 是日志门面（`log.info/error` 的 `log` 就是它），实现层 `Logback` / `Log4j2` 二选一先做打印；课堂遗留疑问"导什么包、log.e 是什么"——`log.error` 是 SLF4J 的 error 级方法，包导入 `org.slf4j.*`。

权威速查表（含坑点列）以 BASE 为唯一权威：`![[Java服务端-知识-BASE#PreAuthorize 表达式速查]]`、`![[Java服务端-知识-BASE#日志埋点方案比较]]`。

## 五、课堂作业

- 把 `hasClazzCreatQuestionPermission` 的 `contains` 匹配升级为三段 `equals` 比对（`resource:action:scope` 拆字段），并用 Apifox 验证：有 `question:create:java` 权限的账号能建 JAVA 题、只有 `question:approve:java` 的不能。
- 补全登录装配：`selectUserPermissions` 也装进 `getAuthorities()`（`new SimpleGrantedAuthority(upp.getPkey())`），消除第三节踩坑 2 的 NPE 面。
- 用 AOP 写一个 `@LogCost` 注解：前后通知计算耗时，超过 500ms 打 warn——接全局异常处理器同一套统一返回契约。

## 附：截图转写清单（13/13）

| 截图 | 转写要点（一句） |
| :--- | :--- |
| 142531 | `UserController.addUser`：`@PreAuthorize("hasRole('ADMIN')")` |
| 142632 | `ChoiceQuestionController.create`：注解中间态 `hasRole('JAVA_')` |
| 142644 | 注解补全 `hasRole('JAVA_TEACHER')` |
| 143052 | 项目包结构全景 + `@PreAuthorize("")` 清空待填 |
| 143142 | 新建 `UserPermAuthorizeService`（@Service） |
| 143502 | SQLyog：`tb_perm` 三条 resource:action:scope 权限 + 用户角色联查 |
| 143519 | 校验服务起手：SecurityContextHolder 取当前用户 |
| 144106 | 改名 `hasClazzCreatQuestionPermission`，遍历 userPermissions |
| 144355 | `@Service("upas")` + contains("create") && contains(perm) 粗匹配 |
| 144438 | Controller：`@PreAuthorize("@upas.hasClazzCreatQuestionPermission()")` |
| 144529 | 终版：表达式传参 `cq.stage.clazzfy` + `@P("cq")` |
| 144641 | 校验方法内 println 临时埋点验证调用 |
| 150439 | 终版服务（@Service("upas") 显示 1 usage）+ IDE 运行面板 |
