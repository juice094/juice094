---
title: "Spring Boot 入门练习：llll 项目"
date: 2026-08-11
category: 笔记
tags:
  - 项目
  - spring
aliases:
---

> 本笔记对应项目目录 `dev/projects/llll`，记录一个最精简的 Spring Boot Web 项目分层与统一返回对象设计。

---

## 项目结构

```
llll/
├── src/main/java/com/example/demo/
│   ├── controller/          # 控制层
│   ├── service/             # 业务层
│   ├── dto/                 # 数据传输对象
│   └── FirstApplication.java # 启动入口
├── pom.xml
└── ...
```

---

## 三层职责

| 层次 | 职责 | 典型注解/类 |
| :--- | :--- | :--- |
| 控制层 Controller | 接收请求、解析参数、调用业务层、返回响应 | `@RestController`、`@RequestMapping` |
| 业务层 Service | 封装业务逻辑、事务边界 | `@Service` |
| 模型层 Model / DAO | 与数据库交互，进行 CRUD | `@Repository` / Mapper |

---

## 控制层示例

```java
package com.example.demo.controller;

import com.example.demo.dto.RestObject;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/user")   // 类级别基础路由
public class UserController {

    // 完整路径：/api/user/login
    @RequestMapping("/login")
    public RestObject login() {
        String data = "hello";
        return new RestObject(200, "成功", data);
    }
}
```

---

## 统一返回对象 RestObject

```java
package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class RestObject {
    private Integer code;   // 状态码
    private String msg;     // 提示信息
    private Object data;    // 业务数据
}
```

---

## 启动配置要点

```yaml
server:
  port: 8080
spring:
  application:
    name: llll
  datasource:
    url: jdbc:mysql://localhost:3306/db_first
```

---

## 易错点

- `@Data`、`@AllArgsConstructor`、`@NoArgsConstructor` 来自 Lombok，需确保 IDE 已启用注解处理。
- `private` 拼写不要写成 `praivate`。
- 统一返回对象让前端拿到一致的 JSON 结构，便于全局拦截处理。
