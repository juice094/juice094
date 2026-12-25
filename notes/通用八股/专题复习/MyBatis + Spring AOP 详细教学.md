---
title: "MyBatis + Spring AOP 详细教学"
date: 2026-09-11
category: 专题复习
tags:
  - 专题
  - mybatis
  - spring

aliases:
---

# MyBatis + Spring AOP 详细教学资料

> **适用对象**：已掌握 Java 基础、JDBC、Maven 的学员
> **学习目标**：掌握 MyBatis 的增删改查、关联映射（一对多），以及 Spring AOP 基于注解的切面编程
> **建议课时**：8 课时（理论 3 + 实操 5）

---

## 目录

- [第一章 课程总览](#第一章-课程总览)
- [第二章 MyBatis 核心概念](#第二章-mybatis-核心概念)
- [第三章 MyBatis 项目实战](#第三章-mybatis-项目实战)
- [第四章 MyBatis 关联映射深入](#第四章-mybatis-关联映射深入)
- [第五章 Spring AOP 核心概念](#第五章-spring-aop-核心概念)
- [第六章 Spring AOP 项目实战](#第六章-spring-aop-项目实战)
- [第七章 常见错误与调试技巧](#第七章-常见错误与调试技巧)
- [第八章 课后练习与拓展](#第八章-课后练习与拓展)

---

# 第一章 课程总览

## 1.1 学习路线图

```
JDBC 基础
   ↓
MyBatis（持久层框架）—— 解决 SQL 与 Java 对象的映射
   ↓
Spring IoC（控制反转）—— 管理对象生命周期
   ↓
Spring AOP（面向切面编程）—— 解决横切关注点
```

## 1.2 本课程要完成的两个项目

| 项目 | 技术栈 | 核心能力 |
|---|---|---|
| 项目一 | MyBatis + MySQL | 单表 CRUD、多表关联查询、resultMap 映射 |
| 项目二 | Spring + AspectJ | 注解式 AOP、切点表达式、前置通知 |

## 1.3 环境准备清单

| 软件 | 版本要求 | 用途 |
|---|---|---|
| JDK | 8 或以上 | 编译运行 |
| Maven | 3.6+ | 依赖管理 |
| MySQL | 5.7 / 8.0 | 数据库 |
| IDEA | 2021+ | 开发工具 |
| Navicat / DataGrip | 任意 | 数据库可视化 |

---

# 第二章 MyBatis 核心概念

## 2.1 什么是 MyBatis？

**官方定义**：MyBatis 是一款优秀的**持久层框架**，它支持自定义 SQL、存储过程以及高级映射。

**通俗理解**：
- 传统 JDBC 需要手动写 `Connection`、`PreparedStatement`、`ResultSet`，代码繁琐；
- MyBatis 帮你把 **SQL 语句** 和 **Java 方法** 绑定，把 **结果集** 和 **Java 对象** 自动映射。

**JDBC vs MyBatis 对比**：

| 对比项 | JDBC | MyBatis |
|---|---|---|
| SQL 位置 | Java 代码中拼接 | XML / 注解中配置 |
| 参数设置 | `ps.setXxx()` 逐个设置 | `#{属性名}` 自动映射 |
| 结果封装 | 手动遍历 ResultSet | 自动映射到对象 |
| 连接管理 | 手动关闭 | 框架自动管理 |
| 关联查询 | 手动嵌套 | resultMap 自动注入 |

## 2.2 MyBatis 三大核心组件

```
┌─────────────────────────────────────────────┐
│  1. SqlSessionFactory（工厂，全局唯一）        │
│         ↓                                    │
│  2. SqlSession（会话，一次请求一个）           │
│         ↓                                    │
│  3. Mapper 接口（代理对象，执行 SQL）          │
└─────────────────────────────────────────────┘
```

## 2.3 核心配置文件 mybatis-config.xml

MyBatis 的全局配置文件，主要配置以下内容：

```xml
<configuration>
    <!-- 1. settings：全局行为设置 -->
    <settings>
        <setting name="mapUnderscoreToCamelCase" value="true"/>
        <!-- user_name (数据库) → userName (Java) 自动转换 -->
    </settings>

    <!-- 2. typeAliases：类型别名 -->
    <typeAliases>
        <package name="com.lanou.entity"/>
        <!-- 之后 XML 中可以直接写 User 代替 com.lanou.entity.User -->
    </typeAliases>

    <!-- 3. environments：数据库环境 -->
    <environments default="dev">
        <environment id="dev">
            <transactionManager type="JDBC"/>
            <dataSource type="POOLED">
                <property name="driver" value="com.mysql.cj.jdbc.Driver"/>
                <property name="url" value="jdbc:mysql://localhost:3306/mybatis_demo"/>
                <property name="username" value="root"/>
                <property name="password" value="密码"/>
            </dataSource>
        </environment>
    </environments>

    <!-- 4. mappers：注册映射文件 -->
    <mappers>
        <mapper resource="mapper/UserMapper.xml"/>
    </mappers>
</configuration>
```

### 关键配置说明

| 配置项 | 作用 | 常用值 |
|---|---|---|
| `mapUnderscoreToCamelCase` | 下划线转驼峰 | `true` |
| `type`（数据源） | 连接池类型 | `POOLED` / `UNPOOLED` / `JNDI` |
| `transactionManager` | 事务管理方式 | `JDBC` / `MANAGED` |

## 2.4 Mapper 接口 + XML 的对应关系

```
UserMapper.java（接口）
    ↓ namespace 全限定名绑定
UserMapper.xml
    ↓ id = 方法名绑定
<select id="selectUserById">  ←→  User selectUserById(Integer id);
```

**核心规则**：
1. XML 的 `namespace` = 接口的**全限定类名**；
2. XML 标签的 `id` = 接口的**方法名**；
3. `parameterType` = 方法**参数类型**；
4. `resultType` / `resultMap` = 方法**返回类型**。

## 2.5 `#{}` 与 `${}` 的区别

| 符号 | 原理 | 用途 | 安全性 |
|---|---|---|---|
| `#{}` | 预编译占位符（`?`） | 传参数值 | 防 SQL 注入 ✅ |
| `${}` | 字符串直接拼接 | 表名、列名、排序字段 | 有注入风险 ⚠️ |

**示例**：

```xml
<!-- 正确：参数用 #{} -->
SELECT * FROM user WHERE id = #{id}

<!-- 表名/排序用 ${} -->
SELECT * FROM ${tableName} ORDER BY ${orderColumn}
```

## 2.6 常用返回值类型

| 场景 | 标签/属性 |
|---|---|
| 单条记录 → 对象 | `resultType="User"` |
| 多条记录 → List | `resultType="User"`（自动封装 List） |
| 单值（count/sum） | `resultType="int"` / `"double"` |
| 多表复杂映射 | `resultMap` 自定义映射 |

---

# 第三章 MyBatis 项目实战

## 3.1 项目需求分析

**数据库设计**：

- 用户表 `user`：id、phonenum、gender、email
- 地址表 `address`：id、user_id、province、city、county、detail

**功能需求**：
1. 用户表 CRUD
2. 根据 userId 查询所有地址
3. 用户对象中嵌套地址 List（resultMap 自动注入）

## 3.2 数据库建表脚本

```sql
CREATE DATABASE IF NOT EXISTS mybatis_demo DEFAULT CHARSET utf8mb4;
USE mybatis_demo;

DROP TABLE IF EXISTS address;
DROP TABLE IF EXISTS user;

CREATE TABLE user (
    id       INT PRIMARY KEY AUTO_INCREMENT,
    phonenum VARCHAR(20),
    gender   VARCHAR(10),
    email    VARCHAR(50)
);

CREATE TABLE address (
    id       INT PRIMARY KEY AUTO_INCREMENT,
    user_id  INT,
    province VARCHAR(50),
    city     VARCHAR(50),
    county   VARCHAR(50),
    detail   VARCHAR(200),
    CONSTRAINT fk_address_user FOREIGN KEY (user_id) REFERENCES user(id)
);

INSERT INTO user (phonenum, gender, email) VALUES
('13800138001', '男', 'zhangsan@qq.com'),
('13800138002', '女', 'lisi@qq.com');

INSERT INTO address (user_id, province, city, county, detail) VALUES
(1, '陕西省', '西安市', '雁塔区', '科技路1号'),
(1, '陕西省', '西安市', '碑林区', '文艺路2号'),
(2, '北京市', '北京市', '海淀区', '中关村3号');
```

## 3.3 Maven 依赖配置

```xml
<properties>
    <maven.compiler.source>8</maven.compiler.source>
    <maven.compiler.target>8</maven.compiler.target>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
</properties>

<dependencies>
    <dependency>
        <groupId>org.mybatis</groupId>
        <artifactId>mybatis</artifactId>
        <version>3.5.13</version>
    </dependency>
    <dependency>
        <groupId>mysql</groupId>
        <artifactId>mysql-connector-java</artifactId>
        <version>8.0.33</version>
    </dependency>
    <dependency>
        <groupId>org.projectlombok</groupId>
        <artifactId>lombok</artifactId>
        <version>1.18.30</version>
        <scope>provided</scope>
    </dependency>
    <dependency>
        <groupId>log4j</groupId>
        <artifactId>log4j</artifactId>
        <version>1.2.17</version>
    </dependency>
    <dependency>
        <groupId>junit</groupId>
        <artifactId>junit</artifactId>
        <version>4.13.2</version>
        <scope>test</scope>
    </dependency>
</dependencies>
```

## 3.4 项目目录结构

```
mybatis-demo
├── src
│   ├── main
│   │   ├── java
│   │   │   └── com.lanou
│   │   │       ├── entity
│   │   │       │   ├── User.java
│   │   │       │   └── Address.java
│   │   │       ├── mapper
│   │   │       │   ├── UserMapper.java
│   │   │       │   └── AddressMapper.java
│   │   │       └── util
│   │   │           └── MyBatisUtil.java
│   │   └── resources
│   │       ├── mybatis-config.xml
│   │       ├── log4j.properties
│   │       └── mapper
│   │           ├── UserMapper.xml
│   │           └── AddressMapper.xml
│   └── test
│       └── java
│           └── com.lanou.test.MyBatisTest.java
└── pom.xml
```

## 3.5 实体类编写

### User.java（含地址列表）

```java
package com.lanou.entity;

import lombok.Data;
import java.util.List;

@Data
public class User {
    private Integer id;
    private String phonenum;
    private String gender;
    private String email;

    // 关键：一个用户包含多个地址
    private List<Address> addressList;
}
```

> **教学提示**：`@Data` 是 Lombok 注解，自动生成 getter/setter/toString/equals/hashCode。若不用 Lombok，请手写。

### Address.java

```java
package com.lanou.entity;

import lombok.Data;

@Data
public class Address {
    private Integer id;
    private Integer userId;
    private String province;
    private String city;
    private String county;
    private String detail;
}
```

## 3.6 MyBatis 工具类

**作用**：SqlSessionFactory 只需构建一次，全局共享。

```java
package com.lanou.util;

import org.apache.ibatis.io.Resources;
import org.apache.ibatis.session.SqlSession;
import org.apache.ibatis.session.SqlSessionFactory;
import org.apache.ibatis.session.SqlSessionFactoryBuilder;

import java.io.InputStream;

public class MyBatisUtil {
    private static final SqlSessionFactory FACTORY;

    static {
        try (InputStream in = Resources.getResourceAsStream("mybatis-config.xml")) {
            FACTORY = new SqlSessionFactoryBuilder().build(in);
        } catch (Exception e) {
            throw new RuntimeException("MyBatis 初始化失败", e);
        }
    }

    /**
     * @param autoCommit true 自动提交，便于测试
     */
    public static SqlSession getSession(boolean autoCommit) {
        return FACTORY.openSession(autoCommit);
    }

    public static SqlSession getSession() {
        return FACTORY.openSession(true);
    }
}
```

## 3.7 用户 Mapper —— 完整 CRUD

### 接口 UserMapper.java

```java
package com.lanou.mapper;

import com.lanou.entity.User;
import java.util.List;

public interface UserMapper {
    int insertUser(User user);
    int deleteUser(Integer id);
    int updateUser(User user);
    User selectUserById(Integer id);
    List<User> selectAllUsers();
}
```

### UserMapper.xml

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.lanou.mapper.UserMapper">

    <!-- 新增：useGeneratedKeys 回填自增主键 -->
    <insert id="insertUser" parameterType="User"
            useGeneratedKeys="true" keyProperty="id">
        INSERT INTO user (phonenum, gender, email)
        VALUES (#{phonenum}, #{gender}, #{email})
    </insert>

    <!-- 删除 -->
    <delete id="deleteUser">
        DELETE FROM user WHERE id = #{id}
    </delete>

    <!-- 修改 -->
    <update id="updateUser" parameterType="User">
        UPDATE user
        SET phonenum = #{phonenum},
            gender   = #{gender},
            email    = #{email}
        WHERE id = #{id}
    </update>

    <!-- 单查 -->
    <select id="selectUserById" resultType="User">
        SELECT * FROM user WHERE id = #{id}
    </select>

    <!-- 全查 -->
    <select id="selectAllUsers" resultType="User">
        SELECT * FROM user
    </select>

</mapper>
```

### 关键属性解释

| 属性 | 作用 |
|---|---|
| `useGeneratedKeys="true"` | 使用数据库自增主键 |
| `keyProperty="id"` | 将生成的主键值回填到对象的 id 属性 |

## 3.8 地址 Mapper —— 按用户 id 查询

### 接口 AddressMapper.java

```java
package com.lanou.mapper;

import com.lanou.entity.Address;
import java.util.List;

public interface AddressMapper {
    List<Address> selectAddressByUserId(Integer userId);
}
```

### AddressMapper.xml

```xml
<mapper namespace="com.lanou.mapper.AddressMapper">

    <select id="selectAddressByUserId" resultType="Address">
        SELECT * FROM address WHERE user_id = #{userId}
    </select>

</mapper>
```

## 3.9 完整测试用例

```java
package com.lanou.test;

import com.lanou.entity.Address;
import com.lanou.entity.User;
import com.lanou.mapper.AddressMapper;
import com.lanou.mapper.UserMapper;
import com.lanou.util.MyBatisUtil;
import org.apache.ibatis.session.SqlSession;
import org.junit.Test;

import java.util.List;

public class MyBatisTest {

    /** 1. 测试新增 */
    @Test
    public void testInsert() {
        try (SqlSession session = MyBatisUtil.getSession()) {
            UserMapper mapper = session.getMapper(UserMapper.class);
            User user = new User();
            user.setPhonenum("13900139000");
            user.setGender("男");
            user.setEmail("wangwu@qq.com");

            int rows = mapper.insertUser(user);
            System.out.println("影响行数 = " + rows);
            System.out.println("回填的主键 id = " + user.getId()); // 关键验证点
        }
    }

    /** 2. 测试删除 */
    @Test
    public void testDelete() {
        try (SqlSession session = MyBatisUtil.getSession()) {
            int rows = session.getMapper(UserMapper.class).deleteUser(3);
            System.out.println("删除行数 = " + rows);
        }
    }

    /** 3. 测试修改 */
    @Test
    public void testUpdate() {
        try (SqlSession session = MyBatisUtil.getSession()) {
            UserMapper mapper = session.getMapper(UserMapper.class);
            User user = mapper.selectUserById(1);
            user.setEmail("updated@qq.com");
            mapper.updateUser(user);
            System.out.println("修改后 = " + mapper.selectUserById(1));
        }
    }

    /** 4. 测试单查 + 全查 */
    @Test
    public void testSelect() {
        try (SqlSession session = MyBatisUtil.getSession()) {
            UserMapper mapper = session.getMapper(UserMapper.class);

            System.out.println("单查：" + mapper.selectUserById(1));

            List<User> list = mapper.selectAllUsers();
            System.out.println("全查总数 = " + list.size());
            list.forEach(System.out::println);
        }
    }

    /** 5. 按 userId 查询地址列表 */
    @Test
    public void testAddressByUserId() {
        try (SqlSession session = MyBatisUtil.getSession()) {
            List<Address> list = session.getMapper(AddressMapper.class)
                                        .selectAddressByUserId(1);
            System.out.println("用户1的地址数 = " + list.size());
            list.forEach(a -> System.out.println(
                    a.getProvince() + a.getCity() + a.getCounty() + a.getDetail()));
        }
    }
}
```

### 运行效果示例

```
影响行数 = 1
回填的主键 id = 4
删除行数 = 1
单查：User(id=1, phonenum=13800138001, gender=男, email=zhangsan@qq.com)
全查总数 = 2
用户1的地址数 = 2
陕西省西安市雁塔区科技路1号
陕西省西安市碑林区文艺路2号
```

---

# 第四章 MyBatis 关联映射深入

## 4.1 为什么需要 resultMap？

**问题场景**：当 SQL 查询结果的**列名**与 Java 对象的**属性名**不一致，或需要将结果映射为**嵌套对象/集合**时，`resultType` 就无法满足，必须用 `resultMap`。

| 场景 | 使用 |
|---|---|
| 列名与属性名一致（或驼峰匹配） | `resultType` |
| 列名与属性名不一致（无驼峰规律） | `resultMap` |
| 一对多 / 多对一 / 多对多 | `resultMap` + `association` / `collection` |

## 4.2 resultMap 基本结构

```xml
<resultMap id="唯一标识" type="返回的Java类型">
    <id     column="主键列" property="主键属性"/>
    <result column="普通列" property="普通属性"/>
    <!-- 关联部分 -->
    <association .../> 或 <collection .../>
</resultMap>
```

- `<id>`：主键列，MyBatis 用它区分不同对象；
- `<result>`：普通列映射；
- `column`：数据库列名；
- `property`：Java 属性名。

## 4.3 一对多映射（本课重点）

**关系**：一个 User 对应多个 Address。

**关键标签**：`<collection>`

```xml
<resultMap id="userWithAddressMap" type="User">
    <!-- 用户自身字段 -->
    <id     column="id"       property="id"/>
    <result column="phonenum" property="phonenum"/>
    <result column="gender"   property="gender"/>
    <result column="email"    property="email"/>

    <!-- 集合映射：property=集合属性名，ofType=集合中元素类型 -->
    <collection property="addressList" ofType="Address">
        <id     column="aid"       property="id"/>
        <result column="user_id"   property="userId"/>
        <result column="province"  property="province"/>
        <result column="city"      property="city"/>
        <result column="county"    property="county"/>
        <result column="detail"    property="detail"/>
    </collection>
</resultMap>

<select id="selectUserWithAddress" resultMap="userWithAddressMap">
    SELECT u.*,
           a.id       AS aid,
           a.user_id  AS user_id,
           a.province, a.city, a.county, a.detail
    FROM user u
    LEFT JOIN address a ON u.id = a.user_id
    WHERE u.id = #{id}
</select>
```

## 4.4 为什么主键要用别名 `aid`？

**原因**：`user` 表和 `address` 表都有 `id` 字段，若不取别名，结果集中会出现**两个同名的 `id` 列**，MyBatis 无法区分。

**解决**：给 address 的主键起别名 `aid`，并在 `<collection>` 中用 `column="aid"` 绑定。

## 4.5 关联映射类型对比

| 标签 | 关系 | 示例 |
|---|---|---|
| `<association>` | 一对一 / 多对一 | 一个地址属于一个用户 |
| `<collection>` | 一对多 | 一个用户有多个地址 |

## 4.6 测试代码

```java
@Test
public void testUserWithAddress() {
    try (SqlSession session = MyBatisUtil.getSession()) {
        User user = session.getMapper(UserMapper.class).selectUserWithAddress(1);
        System.out.println("用户：" + user.getPhonenum());
        user.getAddressList().forEach(a ->
                System.out.println("  地址：" + a.getProvince() + a.getCity()
                        + a.getCounty() + a.getDetail()));
    }
}
```

**输出**：

```
用户：13800138001
  地址：陕西省西安市雁塔区科技路1号
  地址：陕西省西安市碑林区文艺路2号
```

---

# 第五章 Spring AOP 核心概念

## 5.1 什么是 AOP？

**AOP（Aspect Oriented Programming，面向切面编程）**：在不修改原有业务代码的前提下，动态地为方法**增强功能**。

**典型应用场景**：
- 日志记录
- 权限校验
- 事务管理
- 性能监控
- 缓存处理

## 5.2 AOP 核心术语

| 术语 | 英文 | 含义 | 生活类比 |
|---|---|---|---|
| 切面 | Aspect | 横切关注点的模块化 | 安检流程 |
| 通知 | Advice | 增强的具体动作 | 安检动作 |
| 连接点 | JoinPoint | 可被增强的点（方法） | 每个登机口 |
| 切点 | Pointcut | 实际被选中的连接点 | 国际航班登机口 |
| 目标对象 | Target | 被代理的业务对象 | 乘客 |
| 代理对象 | Proxy | 增强后的对象 | 通过安检的乘客 |
| 织入 | Weaving | 把切面应用到目标的过程 | 安检过程 |

## 5.3 五种通知类型

| 注解 | 通知类型 | 执行时机 |
|---|---|---|
| `@Before` | 前置通知 | 目标方法执行**前** |
| `@After` | 后置通知 | 目标方法执行**后**（无论异常） |
| `@AfterReturning` | 返回通知 | 目标方法**正常返回后** |
| `@AfterThrowing` | 异常通知 | 目标方法**抛异常后** |
| `@Around` | 环绕通知 | 包住目标方法（最强） |

## 5.4 切点表达式语法

```
execution(修饰符? 返回类型 包.类.方法(参数) 异常?)
```

| 通配符 | 含义 |
|---|---|
| `*` | 任意一个字符/任意返回类型 |
| `..` | 任意层级包 / 任意参数 |
| `+` | 子类 |

**示例**：

```java
// com.lanou.service 包下任意类的任意方法
"execution(* com.lanou.service.*.*(..))"

// com.lanou.service 包及其子包下所有类的所有方法
"execution(* com.lanou.service..*.*(..))"

// 所有返回 String 的 public 方法
"execution(public String *(..))"
```

## 5.5 Spring AOP 实现原理（了解）

- **JDK 动态代理**：目标类实现了接口时使用；
- **CGLIB 代理**：目标类未实现接口时使用（Spring 5 默认）。

---

# 第六章 Spring AOP 项目实战

## 6.1 项目需求

**目标**：通过注解式 AOP，在 `com.lanou.service` 包下**所有方法执行前**打印 `Hello World`。

## 6.2 Maven 依赖

```xml
<dependencies>
    <dependency>
        <groupId>org.springframework</groupId>
        <artifactId>spring-context</artifactId>
        <version>5.3.30</version>
    </dependency>
    <dependency>
        <groupId>org.springframework</groupId>
        <artifactId>spring-aspects</artifactId>
        <version>5.3.30</version>
    </dependency>
    <dependency>
        <groupId>org.aspectj</groupId>
        <artifactId>aspectjweaver</artifactId>
        <version>1.9.20</version>
    </dependency>
</dependencies>
```

> **注意**：`aspectjweaver` 必须引入，否则 `@Aspect` 注解无效。

## 6.3 项目目录结构

```
spring-aop-demo
├── src/main/java/com/lanou
│   ├── config
│   │   └── SpringConfig.java
│   ├── service
│   │   ├── UserService.java
│   │   └── OrderService.java
│   └── aspect
│       └── LogAspect.java
└── pom.xml
```

## 6.4 业务类

### UserService.java

```java
package com.lanou.service;

import org.springframework.stereotype.Service;

@Service
public class UserService {
    public void addUser() {
        System.out.println("执行 addUser 方法");
    }

    public void deleteUser() {
        System.out.println("执行 deleteUser 方法");
    }
}
```

### OrderService.java

```java
package com.lanou.service;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    public void createOrder() {
        System.out.println("执行 createOrder 方法");
    }
}
```

## 6.5 配置类（开启注解 AOP）

```java
package com.lanou.config;

import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.EnableAspectJAutoProxy;

@Configuration
@ComponentScan("com.lanou")
@EnableAspectJAutoProxy  // 关键：开启 AspectJ 自动代理
public class SpringConfig {
}
```

> **重点讲解**：`@EnableAspectJAutoProxy` 会向容器注册 `AnnotationAwareAspectJAutoProxyCreator`，它负责识别 `@Aspect` 并生成代理对象。

## 6.6 切面类

```java
package com.lanou.aspect;

import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.springframework.stereotype.Component;

@Aspect      // 声明这是一个切面
@Component   // 交给 Spring 管理
public class LogAspect {

    /**
     * 切入点：com.lanou.service 包及子包下所有类的所有方法
     */
    @Before("execution(* com.lanou.service..*(..))")
    public void beforeAdvice() {
        System.out.println("Hello World");
    }
}
```

## 6.7 测试类

```java
package com.lanou.test;

import com.lanou.config.SpringConfig;
import com.lanou.service.OrderService;
import com.lanou.service.UserService;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class SpringAopTest {
    public static void main(String[] args) {
        AnnotationConfigApplicationContext ctx =
                new AnnotationConfigApplicationContext(SpringConfig.class);

        UserService userService = ctx.getBean(UserService.class);
        OrderService orderService = ctx.getBean(OrderService.class);

        userService.addUser();
        userService.deleteUser();
        orderService.createOrder();

        ctx.close();
    }
}
```

## 6.8 预期输出

```
Hello World
执行 addUser 方法
Hello World
执行 deleteUser 方法
Hello World
执行 createOrder 方法
```

## 6.9 AOP 增强：五种通知完整演示

```java
package com.lanou.aspect;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.*;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class LogAspect {

    @Pointcut("execution(* com.lanou.service..*(..))")
    public void pointcut() {}

    @Before("pointcut()")
    public void before() {
        System.out.println("【前置】Hello World");
    }

    @AfterReturning("pointcut()")
    public void afterReturning() {
        System.out.println("【返回后】方法正常执行完毕");
    }

    @After("pointcut()")
    public void after() {
        System.out.println("【后置】方法执行结束（无论是否异常）");
    }

    @AfterThrowing("pointcut()")
    public void afterThrowing() {
        System.out.println("【异常】方法抛出异常");
    }

    @Around("pointcut()")
    public Object around(ProceedingJoinPoint pjp) throws Throwable {
        System.out.println("【环绕-前】");
        Object result = pjp.proceed();
        System.out.println("【环绕-后】");
        return result;
    }
}
```

---

# 第七章 常见错误与调试技巧

## 7.1 MyBatis 常见错误

| 错误信息 | 原因 | 解决方案 |
|---|---|---|
| `Invalid bound statement (not found)` | XML 的 namespace/id 与接口不一致 | 检查 namespace=全限定名，id=方法名 |
| `Cause: java.sql.SQLException: Access denied` | 数据库用户名/密码错误 | 检查 mybatis-config.xml |
| `The error may exist in mapper/xxx.xml` | XML 文件未打包到 target | 检查 resources 目录结构 |
| `Cause: java.lang.ClassNotFoundException: com.mysql.cj.jdbc.Driver` | 缺少 MySQL 驱动依赖 | 添加 mysql-connector-java |
| 主键未回填 | 忘了 `useGeneratedKeys` | 添加该属性 |
| 一对多结果重复 | 主键列未用 `<id>` 或未取别名 | 用 `<id>`，别名区分 |
| 中文乱码 | URL 未指定编码 | URL 加 `?useUnicode=true&characterEncoding=utf8` |

## 7.2 开启 MyBatis 日志

**log4j.properties**：

```properties
log4j.rootLogger=DEBUG, console
log4j.appender.console=org.apache.log4j.ConsoleAppender
log4j.appender.console.layout=org.apache.log4j.PatternLayout
log4j.appender.console.layout.ConversionPattern=%d{HH:mm:ss} [%p] %c - %m%n

# 打印 SQL
log4j.logger.com.lanou.mapper=DEBUG
```

开启后控制台会打印**执行的 SQL、参数、结果**，是排查问题的利器。

## 7.3 Spring AOP 常见问题

| 问题 | 原因 | 解决 |
|---|---|---|
| 切面不生效 | 忘加 `@EnableAspectJAutoProxy` | 加上注解 |
| 切面不生效 | 缺 `aspectjweaver` 依赖 | 补依赖 |
| 切面不生效 | 目标对象非 Spring Bean | 加 `@Service` 等注解 |
| 自身方法调用不走切面 | AOP 基于代理，内部 `this` 调用不过代理 | 从容器获取代理对象调用 |
| 切点未匹配 | 表达式错误 | 用 `execution(* com.lanou.service..*(..))` |

## 7.4 调试三板斧

1. **看日志**：MyBatis 开 DEBUG，Spring 开 DEBUG；
2. **断点验证**：在 Mapper 方法、切面方法上打断点；
3. **分步排查**：先确认数据库连接通 → 再确认 SQL 执行 → 最后看映射结果。

---

# 第八章 课后练习与拓展

## 8.1 基础练习

1. **MyBatis 练习**
   - 给 `user` 表增加 `create_time` 字段，并在实体中映射；
   - 编写一个模糊查询接口 `selectByEmailLike(String keyword)`。

2. **AOP 练习**
   - 修改切点，仅匹配 `UserService` 中的方法；
   - 使用 `@Around` 实现方法耗时统计。

## 8.2 进阶练习

1. **MyBatis 动态 SQL**
   ```xml
   <select id="search" resultType="User">
       SELECT * FROM user
       <where>
           <if test="gender != null">AND gender = #{gender}</if>
           <if test="email != null">AND email LIKE CONCAT('%', #{email}, '%')</if>
       </where>
   </select>
   ```

2. **AOP + 自定义注解**
   ```java
   @Target(ElementType.METHOD)
   @Retention(RetentionPolicy.RUNTIME)
   public @interface Log {
       String value() default "";
   }
   ```
   写一个切面，只对标注了 `@Log` 的方法生效。

## 8.3 拓展方向

| 方向 | 内容 |
|---|---|
| MyBatis-Plus | 免写 SQL 的增强工具 |
| Spring Boot | 自动配置，简化整合 |
| Spring 事务 | `@Transactional` + AOP |
| Spring Security | AOP 实现权限控制 |

## 8.4 学习检验清单

学完本课程后，你应该能够：

- [ ] 独立搭建 MyBatis 项目并跑通 CRUD
- [ ] 手写 resultMap 实现一对多映射
- [ ] 解释 `#{}` 和 `${}` 的区别
- [ ] 说出 AOP 五大核心术语
- [ ] 用注解方式实现切面并匹配指定包
- [ ] 根据错误信息快速定位问题

---

## 附录 A：完整依赖清单（pom.xml 汇总）

```xml
<dependencies>
    <!-- MyBatis -->
    <dependency>
        <groupId>org.mybatis</groupId>
        <artifactId>mybatis</artifactId>
        <version>3.5.13</version>
    </dependency>
    <!-- MySQL -->
    <dependency>
        <groupId>mysql</groupId>
        <artifactId>mysql-connector-java</artifactId>
        <version>8.0.33</version>
    </dependency>
    <!-- Spring 核心 -->
    <dependency>
        <groupId>org.springframework</groupId>
        <artifactId>spring-context</artifactId>
        <version>5.3.30</version>
    </dependency>
    <!-- Spring AOP -->
    <dependency>
        <groupId>org.springframework</groupId>
        <artifactId>spring-aspects</artifactId>
        <version>5.3.30</version>
    </dependency>
    <!-- AspectJ -->
    <dependency>
        <groupId>org.aspectj</groupId>
        <artifactId>aspectjweaver</artifactId>
        <version>1.9.20</version>
    </dependency>
    <!-- Lombok -->
    <dependency>
        <groupId>org.projectlombok</groupId>
        <artifactId>lombok</artifactId>
        <version>1.18.30</version>
        <scope>provided</scope>
    </dependency>
    <!-- 日志 -->
    <dependency>
        <groupId>log4j</groupId>
        <artifactId>log4j</artifactId>
        <version>1.2.17</version>
    </dependency>
    <!-- 测试 -->
    <dependency>
        <groupId>junit</groupId>
        <artifactId>junit</artifactId>
        <version>4.13.2</version>
        <scope>test</scope>
    </dependency>
</dependencies>
```

---

## 附录 B：核心知识点速查表

| 知识点 | 关键代码 |
|---|---|
| 主键回填 | `useGeneratedKeys="true" keyProperty="id"` |
| 下划线转驼峰 | `<setting name="mapUnderscoreToCamelCase" value="true"/>` |
| 参数占位 | `#{属性名}`（预编译，防注入） |
| 一对多映射 | `<collection property="list" ofType="Address">` |
| 开启 AOP | `@EnableAspectJAutoProxy` |
| 声明切面 | `@Aspect` + `@Component` |
| 前置通知 | `@Before("execution(...)")` |
| 切点表达式 | `execution(* com.lanou.service..*(..))` |

---

**教学建议**：
- 每章结束后让学生**独立复现**项目，而不是复制代码；
- 遇到错误先让学生**读日志、看堆栈**，培养排错思维；
- 关联映射是难点，建议用**画图 + 断点**的方式帮助学生理解 SQL 结果到对象的过程。
