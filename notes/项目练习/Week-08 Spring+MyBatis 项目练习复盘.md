---
title: "Week-08 Spring+MyBatis 项目练习复盘"
date: 2026-09-14
category: 项目
tags:
  - 项目
  - mybatis
  - spring
aliases:
  - week8 项目复盘
---

# Week-08 Spring+MyBatis 项目练习复盘

> 对应代码目录：`week8/`（11 个练习版本）。本文记录题目要求、每个版本的定位与跑法、以及本轮"检查→修复→跑通"中修掉的问题。所有项目已于 2026-09-14 全部跑通。

## 题目要求

1. **MyBatis 项目**：自建数据库，用户表（id, phonenum, gender, email）+ 地址表（省、市、县、详细地址）。
	1. UserMapper 增删改查并测试；
	2. AddressMapper 关联两表，按用户 id 查其所有地址；
	3. User 对象内含 `List<Address>`，用 **resultMap** 自动注入（一对多 `<collection>`）。
2. **Spring AOP 项目**：用**注解方式**的 AOP，对 `com.lanou.service` 包每个方法执行前打印 Hello World。

## 环境事实（⚠️ 跑之前必看）

| 项 | 实际情况 |
| :--- | :--- |
| JDK | PATH 里是 JDK 26，但 **JAVA_HOME 指向 JDK 17**，Maven 编译用 JAVA_HOME → pom 编译目标一律写 **17** |
| Maven | 无全局 `mvn`，各项目用 `./mvnw`（部分项目的 mvnw 是从兄弟项目复制的） |
| MySQL | 8.0 在本机 3306，账号 root/root |
| Spring Boot 4 | `spring-boot-starter-aop` 已改名 `spring-boot-starter-aspectj`；web 是 `spring-boot-starter-webmvc`；父 POM 管理的依赖**不要手写 version** |
| 组件扫描 | `@SpringBootApplication` 默认只扫启动类**所在包及其子包**，业务包在平级时要加 `scanBasePackages` |
| MyBatis-Plus | 实体里非数据库字段（如 `List<Address> addressList`）必须 `@TableField(exist = false)`，否则 SQL 会查出不存在的列 |

## 版本清单与跑法

> 目录命名约定：`NN-英文角色名`，编号即推荐学习顺序；原始目录名见 git 历史。

| 目录 | 定位 | 状态 | 跑法 |
| :--- | :--- | :--- | :--- |
| `00-maven-skeleton` | Maven archetype 空壳（Hello World） | ✅ 骨架跑通 | `./mvnw test` |
| `01-spring-ioc` | Spring IoC 基础（作用域/继承/工厂/FactoryBean/注入） | ✅ 主类输出全对 | `./mvnw test` 后跑 `com.lanou.Test` |
| `02-annotation-wiring` | 注解装配练习（`@Component`/`@Bean`/`@Value`/`@Autowired`） | ✅ 修掉循环 toString 后跑通 | `./mvnw test` 后跑 `com.lanou.Test` |
| `03-servlet-springmvc` | Servlet + Spring MVC 入门（war 包） | ✅ 打 war 成功、两端点 curl 验证 | `./mvnw clean package` |
| `04-aop-annotation` | 题目2 **注解 AOP 版**（`@Aspect`+`@EnableAspectJAutoProxy`） | ✅ 每个方法前打印 Hello World | `./mvnw test` 后跑 `com.lanou.test.SpringAopTest` |
| `05-aop-three-styles` | 题目2 **三种配置对比**（`<aop:advisor>` / `<aop:aspect>` / `@Aspect` 注解） | ✅ 三种模式均验证 | 跑 `com.lanou.Main` 加参数 `annotation`/`advisor`/`aspect` |
| `06-mybatis-crud` | 题目1**纯 MyBatis 版**（mybayis-config.xml + JUnit 测试） | ✅ 6 测试全绿 | `./mvnw test`（库 `week8_week-08-test`） |
| `07-mybatis-spring` | 题目1+2 **Spring 整合版**（Java Config + AOP 打印 Hello World） | ✅ 主类跑通 | `./mvnw test` 后跑 `com.lanou.App`（主类在 test 源集） |
| `08-declarative-transaction` | Spring+MyBatis **声明式事务对照实验**（默认规则 vs rollbackFor） | ✅ 两版行为符合设计 | 跑 `com.lanou.Text` / `Text anno`（库 `db_test`） |
| `09-mybatis-plus-boot` | 题目1+2 **Spring Boot + MyBatis-Plus 版** | ✅ 4 测试全绿 | `./mvnw test`（库 `mybatis_demo`） |
| `10-first-springboot` | 第一个 Spring Boot + MyBatis（/User/login 查库） | ✅ curl 实测登录成功 | `./mvnw spring-boot:run`（库 `week8_myfirstspringboot`） |

## 本轮修复记录（按项目）

### 09-mybatis-plus-boot（重点修复对象）

| 文件 | 问题 | 修法 |
| :--- | :--- | :--- |
| `pom.xml` | 重复声明 lombok（optional + provided）；aop/test/aspectjweaver/junit 手写 version 且版本错乱 | 删重复，受管依赖去 version，`starter-aop`→`starter-aspectj`；`java.version` 26→17 |
| 启动类 | 重复 import；默认扫描只覆盖 `com.lanou.mybatisspringbootdemo` 子包，扫不到 `com.lanou.service` | 去重 import；`@SpringBootApplication(scanBasePackages = "com.lanou")` |
| `UserServiceTest.java` | 放在 `src/main/java` 且包是 `com.lanou`，找不到启动类 | 移到 `src/test/java/com/lanou/mybatisspringbootdemo/` |
| `UserService.java` | 测试调用的 `listAll()` 不存在 | 补 `selectList(null)` |
| `User.java` | `addressList` 被 MyBatis-Plus 当成数据库列 → BadSqlGrammar | `@TableField(exist = false)` |
| `resources/schema.sql` | 缺建表脚本 | 新增（用户表+地址表+种子数据） |

### 其余项目（均为最小修复）

- **04/00/01/02**：pom 补 `maven.compiler.release=17`；junit 3.8.1 → 4.13.2（本地有 surefire-junit4 provider）；缺 mvnw 的从兄弟项目复制。
- **02-annotation-wiring**：`Animal`↔`Person` 互相注入 + Lombok `@Data` toString 循环递归 → `StackOverflowError`；给 `Animal.person` 加 `@ToString.Exclude`。
- **03-servlet-springmvc**：web.xml 的 `<url-pattern>*.*</url-pattern>` 非法 → `/`；DispatcherServlet 补 `contextConfigLocation` 指向 `applicationContext.xml`；`login()` 补 `@RequestMapping("/login")` + `@RequestParam`。
- **08-declarative-transaction**：`uermapper.xml` 的 `selectAll` 缺 `resultType`；`UserService.addUser` 误写 `rollbackFor=Exception.class` 导致对照实验两版行为相同 → 去掉（默认只回滚 RuntimeException/Error，这正是实验要展示的差异）。
- **10-first-springboot**：`db_test` 没有 `tb_user` → 数据源改指向新建库 `week8_myfirstspringboot`。
- **05/06/07**：代码本身正确，零改动，仅验证跑通。

## 数据库一览

| 库 | 用途 | 归属 |
| :--- | :--- | :--- |
| `mybatis_demo` | Boot 版用户/地址表 + 种子数据 | mybatis-spring-boot-demo |
| `week8_mybatis-spring-demo` | Spring 整合版用户/地址表 | mybatis-spring-demo |
| `week8_week-08-test` | 纯 MyBatis 版用户/地址表 | week-08-test |
| `db_test` | 事务实验 `tb_user` | spring-mybatis-test |
| `week8_myfirstspringboot` | `tb_user`（admin/123456） | myfirstspringboot |

## 经验口诀

- ⚠️ Maven 认 JAVA_HOME，不认 PATH —— 编译报错"不支持发行版本"先查 `./mvnw -v`。
- ⚠️ Boot 4 starter 大改名：aop→aspectj、web→webmvc；写旧名报错 "version is missing" 就是父 POM 里没有这个 artifact。
- ⚠️ 测试类找不到 `@SpringBootConfiguration`：要么测试包放在启动类同包/子包，要么 `@SpringBootTest(classes=...)`。
- ⚠️ MP 实体里"装关系"的集合字段一律 `@TableField(exist = false)`。
- ⚠️ `@Transactional` 默认只回滚 RuntimeException/Error，受检异常要显式 `rollbackFor`。
- 老项目 `junit 3.8.1` 会触发 surefire-junit3 provider，离线环境必失败，升 4.13.2 即可。
