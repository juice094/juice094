---
title: "Spring Boot 入门项目依赖解析"
date: 2026-08-11
category: 专题复习
tags:
  - 专题
  - spring
aliases:
---

> 本文档基于 `first/`（Gradle）与 `llll/`（Maven）两个入门项目的真实依赖整理，面向想把 Spring Boot 用明白的开发者。

---

## 一、两个项目的依赖总览

### 1.1 first（Gradle）

```groovy
plugins {
    id 'java'
    id 'org.springframework.boot' version '4.1.0'
    id 'io.spring.dependency-management' version '1.1.7'
}

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter'
    testImplementation 'org.springframework.boot:spring-boot-starter-test'
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}
```

### 1.2 llll（Maven）

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.0.7</version>
</parent>

<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webmvc</artifactId>
    </dependency>
    <dependency>
        <groupId>org.mybatis.spring.boot</groupId>
        <artifactId>mybatis-spring-boot-starter</artifactId>
        <version>4.0.1</version>
    </dependency>
    <dependency>
        <groupId>org.projectlombok</groupId>
        <artifactId>lombok</artifactId>
        <optional>true</optional>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webmvc-test</artifactId>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.mybatis.spring.boot</groupId>
        <artifactId>mybatis-spring-boot-starter-test</artifactId>
        <version>4.0.1</version>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>com.mysql</groupId>
        <artifactId>mysql-connector-j</artifactId>
        <scope>runtime</scope>
    </dependency>
</dependencies>
```

---

## 二、核心依赖逐个讲

### 2.1 spring-boot-starter

- **作用**：Spring Boot 最基础的启动器，提供自动配置、日志（SLF4J + Logback）、核心注解支持。
- **适用场景**：命令行应用、不需要 Web 容器的后台任务、最小化 Spring Boot 项目。
- **注意**：它**不包含** Web 功能。如果要写接口，需要换成 `spring-boot-starter-web` 或 `spring-boot-starter-webmvc`。

### 2.2 spring-boot-starter-webmvc

- **作用**：构建基于 Servlet 的 Web 应用，内嵌 Tomcat，提供 `@RestController`、`@RequestMapping` 等 Spring MVC 能力。
- **适用场景**：RESTful API、传统 MVC 项目。
- **与 webflux 区别**：`webmvc` 是同步阻塞模型，`webflux` 是响应式模型。初学者先掌握 `webmvc`。

### 2.3 spring-boot-starter-test

- **作用**：集成 JUnit 5、Mockito、AssertJ、Spring Test 等测试框架。
- **适用场景**：写单元测试、集成测试、`@SpringBootTest` 启动完整上下文测试。
- **注意**：测试类写在 `src/test/java`，测试资源放在 `src/test/resources`。

### 2.4 spring-boot-starter-webmvc-test

- **作用**：Spring Boot 4.x 中对 Web MVC 测试的专项 starter，通常包含 `MockMvc` 相关依赖。
- **适用场景**：只测 Controller 层，不启动完整容器，使用 `@WebMvcTest`。
- **注意**：该依赖仅在 Spring Boot 4.x 概念中存在，实际 3.x 版本里这些能力已经合并到 `spring-boot-starter-test`。

### 2.5 mybatis-spring-boot-starter

- **作用**：把 MyBatis 与 Spring Boot 整合，自动配置 `SqlSessionFactory`、`MapperScannerConfigurer`。
- **适用场景**：用 MyBatis 做数据持久层。
- **需要配合**：数据库驱动（如 `mysql-connector-j`）和连接池（Spring Boot 默认提供 HikariCP）。

### 2.6 mybatis-spring-boot-starter-test

- **作用**：为 MyBatis 提供测试支持，例如 `@MybatisTest`，只加载 MyBatis 相关 Bean。
- **适用场景**：对 Mapper 接口做切片测试，不启动整个 Spring 上下文。

### 2.7 lombok

- **作用**：编译期生成样板代码（getter / setter / toString / equals / hashCode / 构造器等）。
- **常用注解**：
  - `@Data`：生成 getter、setter、toString、equals、hashCode
  - `@Getter` / `@Setter`：只生成 getter 或 setter
  - `@NoArgsConstructor` / `@AllArgsConstructor`：生成构造器
  - `@Slf4j`：生成日志对象 `log`
- **注意**：
  - IDEA 需要安装 Lombok 插件并开启注解处理器。
  - 生产项目慎用 `@Data`，容易暴露过多方法。

### 2.8 mysql-connector-j

- **作用**：MySQL 数据库 JDBC 驱动，运行期连接 MySQL。
- **scope=runtime**：编译时不需要，运行时才加载。
- **注意**：
  - 老版本叫 `mysql-connector-java`，新版本统一为 `mysql-connector-j`。
  - 需要与 MySQL 服务器版本、连接字符串参数匹配。

### 2.9 junit-platform-launcher

- **作用**：JUnit 5 平台的启动器，Gradle 测试任务需要它来发现和执行测试。
- **适用场景**：Gradle + JUnit 5 项目。
- **注意**：Maven 项目通常不需要显式引入，由 `spring-boot-starter-test` 间接带来。

---

## 三、Maven 与 Gradle 的依赖声明区别

| 概念 | Maven | Gradle |
|---|---|---|
| 引入依赖 | `<dependency>` | `implementation` / `testImplementation` |
| 版本管理 | `<parent>` 或 `<dependencyManagement>` | `io.spring.dependency-management` 插件 |
| 测试依赖 | `<scope>test</scope>` | `testImplementation` |
| 运行时依赖 | `<scope>runtime</scope>` | `runtimeOnly` |
| 可选依赖 | `<optional>true</optional>` | 需要借助 `compileOnly` 或自定义配置 |

---

## 四、版本号里的坑

当前两个项目配置的 Spring Boot 版本分别为 `4.1.0`（Gradle）和 `4.0.7`（Maven）。

截至 2026 年，Spring Boot 官方最新稳定版为 **3.x 系列**，并不存在 4.x 正式版。如果构建时大量依赖无法下载，首先检查：

1. Spring Boot 版本是否写错。
2. `spring-boot-starter-webmvc` / `spring-boot-starter-webmvc-test` 等 artifact 在当前版本中是否存在。
3. MyBatis Spring Boot Starter 版本是否与 Spring Boot 版本兼容。

建议先统一到当前官方长期支持版本，例如：

```text
Spring Boot 3.2.x 或 3.3.x
Java 17 或 21
```

---

## 五、一个最小可运行的 Web 项目需要什么

如果你是初学者，想先跑通一个 Web 接口，最小依赖组合是：

### Maven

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

### Gradle

```groovy
plugins {
    id 'java'
    id 'org.springframework.boot' version '3.3.0'
    id 'io.spring.dependency-management' version '1.1.5'
}

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-web'
}
```

然后写一个 `@SpringBootApplication` + `@RestController` 即可启动内嵌 Tomcat。

---

## 六、学习检查清单

理解一份 Spring Boot 项目的依赖，问自己：

1. 这个项目是命令行应用、Web 应用还是数据服务？
2. 每个 starter 解决了什么问题？去掉它会不会编译失败或运行失败？
3. 依赖的 `scope` 是 compile、test 还是 runtime？分别影响哪些阶段？
4. 版本号是否合理？是否与 Spring Boot 主版本兼容？
5. Lombok 这类编译期工具，IDEA 是否开启了注解处理？

---

## 七、相关链接

- [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>)
- [Week-08 JAVA服务端](<../../课程BASE/Week-08 JAVA服务端.md>)（Spring Boot 核心架构已整合进模块六）
- [Spring Boot 入门练习-llll](<../../项目练习/Spring Boot 入门练习-llll.md>)
