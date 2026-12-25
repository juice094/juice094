---
title: "MyBatis+Spring+AOP 合并项目搭建步骤"
date: 2026-09-11
category: 项目练习
tags:
  - 项目
  - mybatis
  - spring

aliases:
---

# MyBatis + Spring + AOP 合并项目 完整搭建步骤

> **最终目标**：一个 Maven 项目，同时具备 MyBatis 持久层能力和 Spring AOP 切面能力。
> **验证标准**：调用 `UserService` 方法时，控制台先打印 `Hello World`（AOP），再执行数据库操作（MyBatis）。

---

## 第 0 步：环境确认

| 软件 | 版本 |
|---|---|
| JDK | 8+ |
| Maven | 3.6+ |
| MySQL | 5.7 / 8.0 |
| IDEA | 任意 |

---

## 第 1 步：创建 Maven 项目

1. IDEA → `New Project` → `Maven` → 填写：
   - GroupId：`com.lanou`
   - ArtifactId：`mybatis-spring-demo`
2. 项目创建完成后，目录结构如下：

```
mybatis-spring-demo
├── pom.xml
└── src
    ├── main
    │   ├── java
    │   └── resources
    └── test
        └── java
```

---

## 第 2 步：创建数据库和表

在 MySQL 中执行以下 SQL：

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

**验证**：

```sql
SELECT * FROM user;
SELECT * FROM address;
```

---

## 第 3 步：配置 pom.xml

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.lanou</groupId>
    <artifactId>mybatis-spring-demo</artifactId>
    <version>1.0-SNAPSHOT</version>

    <properties>
        <maven.compiler.source>8</maven.compiler.source>
        <maven.compiler.target>8</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <dependencies>
        <!-- ========== Spring 核心 ========== -->
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-context</artifactId>
            <version>5.3.30</version>
        </dependency>
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-jdbc</artifactId>
            <version>5.3.30</version>
        </dependency>

        <!-- ========== Spring AOP ========== -->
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

        <!-- ========== MyBatis ========== -->
        <dependency>
            <groupId>org.mybatis</groupId>
            <artifactId>mybatis</artifactId>
            <version>3.5.13</version>
        </dependency>
        <!-- MyBatis 与 Spring 整合包（关键） -->
        <dependency>
            <groupId>org.mybatis</groupId>
            <artifactId>mybatis-spring</artifactId>
            <version>2.1.1</version>
        </dependency>

        <!-- ========== MySQL 驱动 ========== -->
        <dependency>
            <groupId>mysql</groupId>
            <artifactId>mysql-connector-java</artifactId>
            <version>8.0.33</version>
        </dependency>

        <!-- ========== Lombok ========== -->
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <version>1.18.30</version>
            <scope>provided</scope>
        </dependency>
    </dependencies>

    <!-- 保证 resources 下的 xml 被打包 -->
    <build>
        <resources>
            <resource>
                <directory>src/main/resources</directory>
                <includes>
                    <include>**/*.xml</include>
                    <include>**/*.properties</include>
                </includes>
            </resource>
        </resources>
    </build>
</project>
```

**操作**：右键 `pom.xml` → `Maven` → `Reload Project`，等待依赖下载完成。

---

## 第 4 步：创建完整目录结构

在 `src/main` 下依次创建以下包和目录：

```
src/main
├── java/com/lanou
│   ├── config
│   │   └── AppConfig.java
│   ├── entity
│   │   ├── User.java
│   │   └── Address.java
│   ├── mapper
│   │   ├── UserMapper.java
│   │   └── AddressMapper.java
│   ├── service
│   │   └── UserService.java
│   ├── aspect
│   │   └── LogAspect.java
│   └── App.java
└── resources
    ├── mybatis-config.xml
    └── mapper
        ├── UserMapper.xml
        └── AddressMapper.xml
```

---

## 第 5 步：编写实体类

### 5.1 User.java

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

    /** 一对多：一个用户包含多个地址 */
    private List<Address> addressList;
}
```

### 5.2 Address.java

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

---

## 第 6 步：编写 Mapper 接口

### 6.1 UserMapper.java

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

    /** 关联查询：用户 + 地址列表 */
    User selectUserWithAddress(Integer id);
}
```

### 6.2 AddressMapper.java

```java
package com.lanou.mapper;

import com.lanou.entity.Address;
import java.util.List;

public interface AddressMapper {
    List<Address> selectAddressByUserId(Integer userId);
}
```

---

## 第 7 步：编写 Mapper XML

### 7.1 UserMapper.xml

路径：`src/main/resources/mapper/UserMapper.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.lanou.mapper.UserMapper">

    <!-- 新增 -->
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

    <!-- ========== 一对多 resultMap ========== -->
    <resultMap id="userWithAddressMap" type="User">
        <id     column="id"       property="id"/>
        <result column="phonenum" property="phonenum"/>
        <result column="gender"   property="gender"/>
        <result column="email"    property="email"/>

        <collection property="addressList" ofType="Address">
            <id     column="aid"      property="id"/>
            <result column="user_id"  property="userId"/>
            <result column="province" property="province"/>
            <result column="city"     property="city"/>
            <result column="county"   property="county"/>
            <result column="detail"   property="detail"/>
        </collection>
    </resultMap>

    <select id="selectUserWithAddress" resultMap="userWithAddressMap">
        SELECT u.*,
               a.id      AS aid,
               a.user_id AS user_id,
               a.province, a.city, a.county, a.detail
        FROM user u
        LEFT JOIN address a ON u.id = a.user_id
        WHERE u.id = #{id}
    </select>

</mapper>
```

### 7.2 AddressMapper.xml

路径：`src/main/resources/mapper/AddressMapper.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.lanou.mapper.AddressMapper">

    <select id="selectAddressByUserId" resultType="Address">
        SELECT * FROM address WHERE user_id = #{userId}
    </select>

</mapper>
```

---

## 第 8 步：编写 mybatis-config.xml

路径：`src/main/resources/mybatis-config.xml`

> **注意**：这里**不配置数据源**，数据源由 Spring 提供。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE configuration PUBLIC "-//mybatis.org//DTD Config 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-config.dtd">
<configuration>

    <settings>
        <!-- 下划线转驼峰 -->
        <setting name="mapUnderscoreToCamelCase" value="true"/>
        <!-- 控制台打印 SQL -->
        <setting name="logImpl" value="STDOUT_LOGGING"/>
    </settings>

    <typeAliases>
        <package name="com.lanou.entity"/>
    </typeAliases>

</configuration>
```

---

## 第 9 步：编写 Spring 配置类（核心）

路径：`src/main/java/com/lanou/config/AppConfig.java`

```java
package com.lanou.config;

import org.mybatis.spring.SqlSessionFactoryBean;
import org.mybatis.spring.annotation.MapperScan;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.EnableAspectJAutoProxy;
import org.springframework.core.io.ClassPathResource;
import org.springframework.core.io.support.PathMatchingResourcePatternResolver;
import org.springframework.jdbc.datasource.DriverManagerDataSource;

import javax.sql.DataSource;

@Configuration
@ComponentScan("com.lanou")                 // 扫描 service、aspect
@MapperScan("com.lanou.mapper")             // 扫描 MyBatis 接口，自动生成代理 Bean
@EnableAspectJAutoProxy                     // 开启 AOP 注解支持
public class AppConfig {

    /** 1. 数据源 */
    @Bean
    public DataSource dataSource() {
        DriverManagerDataSource ds = new DriverManagerDataSource();
        ds.setDriverClassName("com.mysql.cj.jdbc.Driver");
        ds.setUrl("jdbc:mysql://localhost:3306/mybatis_demo"
                + "?serverTimezone=UTC&useUnicode=true&characterEncoding=utf8");
        ds.setUsername("root");
        ds.setPassword("你的密码");   // ← 改成自己的密码
        return ds;
    }

    /** 2. SqlSessionFactory：绑定数据源 + XML + 全局配置 */
    @Bean
    public SqlSessionFactoryBean sqlSessionFactory(DataSource dataSource) throws Exception {
        SqlSessionFactoryBean factory = new SqlSessionFactoryBean();
        factory.setDataSource(dataSource);

        // 绑定 mapper XML
        factory.setMapperLocations(
                new PathMatchingResourcePatternResolver()
                        .getResources("classpath:mapper/*.xml"));

        // 绑定 mybatis 全局配置
        factory.setConfigLocation(new ClassPathResource("mybatis-config.xml"));

        return factory;
    }
}
```

---

## 第 10 步：编写 Service 层

路径：`src/main/java/com/lanou/service/UserService.java`

```java
package com.lanou.service;

import com.lanou.entity.User;
import com.lanou.mapper.UserMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class UserService {

    @Autowired
    private UserMapper userMapper;

    public void addUser(User user) {
        userMapper.insertUser(user);
    }

    public void deleteUser(Integer id) {
        userMapper.deleteUser(id);
    }

    public void updateUser(User user) {
        userMapper.updateUser(user);
    }

    public User getUserById(Integer id) {
        return userMapper.selectUserById(id);
    }

    public List<User> listAll() {
        return userMapper.selectAllUsers();
    }

    /** 关联查询：用户 + 地址列表 */
    public User getUserWithAddress(Integer id) {
        return userMapper.selectUserWithAddress(id);
    }
}
```

---

## 第 11 步：编写 AOP 切面

路径：`src/main/java/com/lanou/aspect/LogAspect.java`

```java
package com.lanou.aspect;

import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class LogAspect {

    /**
     * 切入点：com.lanou.service 包及子包下所有类的所有方法
     */
    @Before("execution(* com.lanou.service..*(..))")
    public void before() {
        System.out.println("Hello World");
    }
}
```

---

## 第 12 步：编写启动入口

路径：`src/main/java/com/lanou/App.java`

```java
package com.lanou;

import com.lanou.config.AppConfig;
import com.lanou.entity.User;
import com.lanou.service.UserService;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class App {

    public static void main(String[] args) {
        // 1. 启动 Spring 容器
        AnnotationConfigApplicationContext ctx =
                new AnnotationConfigApplicationContext(AppConfig.class);

        // 2. 从容器中获取 Service
        UserService userService = ctx.getBean(UserService.class);

        System.out.println("========== 1. 新增用户 ==========");
        User u = new User();
        u.setPhonenum("13700137000");
        u.setGender("女");
        u.setEmail("newuser@qq.com");
        userService.addUser(u);
        System.out.println("新增用户回填 id = " + u.getId());

        System.out.println("\n========== 2. 查询单个用户 ==========");
        User one = userService.getUserById(1);
        System.out.println(one);

        System.out.println("\n========== 3. 查询全部用户 ==========");
        userService.listAll().forEach(System.out::println);

        System.out.println("\n========== 4. 修改用户 ==========");
        one.setEmail("modified@qq.com");
        userService.updateUser(one);
        System.out.println("修改后：" + userService.getUserById(1));

        System.out.println("\n========== 5. 关联查询：用户 + 地址 ==========");
        User userWithAddr = userService.getUserWithAddress(1);
        System.out.println("用户：" + userWithAddr.getPhonenum());
        userWithAddr.getAddressList().forEach(a ->
                System.out.println("  地址：" + a.getProvince() + a.getCity()
                        + a.getCounty() + a.getDetail()));

        System.out.println("\n========== 6. 删除用户 ==========");
        userService.deleteUser(2);
        System.out.println("删除后总数 = " + userService.listAll().size());

        // 3. 关闭容器
        ctx.close();
    }
}
```

---

## 第 13 步：运行验证

右键 `App.java` → `Run 'App.main()'`。

### 预期输出

```
========== 1. 新增用户 ==========
Hello World
新增用户回填 id = 3

========== 2. 查询单个用户 ==========
Hello World
User(id=1, phonenum=13800138001, gender=男, email=zhangsan@qq.com, addressList=null)

========== 3. 查询全部用户 ==========
Hello World
User(id=1, ...)
User(id=2, ...)

========== 4. 修改用户 ==========
Hello World
Hello World
修改后：User(id=1, ..., email=modified@qq.com, ...)

========== 5. 关联查询：用户 + 地址 ==========
Hello World
用户：13800138001
  地址：陕西省西安市雁塔区科技路1号
  地址：陕西省西安市碑林区文艺路2号

========== 6. 删除用户 ==========
Hello World
Hello World
删除后总数 = 1
```

### 验证要点

| 验证项 | 表现 |
|---|---|
| AOP 生效 | 每次调用 service 方法前打印 `Hello World` |
| MyBatis 生效 | 控制台打印 SQL（`==> Preparing:`） |
| 主键回填 | 新增后 id 不为 null |
| 一对多映射 | `addressList` 含 2 条地址 |
| Spring 注入 | Service 中可直接使用 `userMapper` |

---

## 第 14 步：最终目录结构核对

```
mybatis-spring-demo
├── pom.xml
└── src
    └── main
        ├── java
        │   └── com
        │       └── lanou
        │           ├── App.java                      ✅
        │           ├── aspect
        │           │   └── LogAspect.java            ✅
        │           ├── config
        │           │   └── AppConfig.java            ✅
        │           ├── entity
        │           │   ├── Address.java              ✅
        │           │   └── User.java                 ✅
        │           ├── mapper
        │           │   ├── AddressMapper.java        ✅
        │           │   └── UserMapper.java           ✅
        │           └── service
        │               └── UserService.java          ✅
        └── resources
            ├── mybatis-config.xml                    ✅
            └── mapper
                ├── AddressMapper.xml                 ✅
                └── UserMapper.xml                    ✅
```

---

## 第 15 步：常见问题排查

| 问题现象 | 原因 | 解决方案 |
|---|---|---|
| `Invalid bound statement (not found)` | XML namespace 或 id 不匹配 | 检查 namespace=全限定接口名、id=方法名 |
| `Property 'sqlSessionFactory' are required` | 未配置 SqlSessionFactoryBean | 检查 AppConfig 中该 Bean |
| Mapper 注入失败 | 未加 `@MapperScan` | 补注解，包名写对 |
| AOP 不打印 | 未加 `@EnableAspectJAutoProxy` | 补注解 |
| AOP 不打印 | 缺 `aspectjweaver` 依赖 | 检查 pom.xml |
| 数据库连接失败 | 密码错误 / URL 错误 | 检查 AppConfig 数据源 |
| 中文乱码 | URL 未加编码参数 | URL 加 `useUnicode=true&characterEncoding=utf8` |
| target 下无 XML | resources 未打包 | pom 中配置 `<resources>`（已配） |
| 找不到 `ClassPathResource` | 导错包 | 用 `org.springframework.core.io.ClassPathResource` |

---

## 第 16 步：合并前后对比总结

| 对比项 | 分开（两个项目） | 合并（一个项目） |
|---|---|---|
| 项目数量 | 2 | **1** |
| SqlSession 管理 | `MyBatisUtil` 手动 | Spring 自动注入 |
| Mapper 获取 | `session.getMapper()` | `@Autowired` |
| 数据源配置 | mybatis-config.xml | Java Config `@Bean` |
| AOP 是否可用 | ❌ | **✅** |
| 启动方式 | main / JUnit | Spring 容器 |
| 事务支持 | 手动 commit | `@Transactional` 即可 |

---

## 核心要点速记

> **合并三件套**：
> 1. **加依赖**：`mybatis-spring` + `spring-jdbc`
> 2. **加配置类**：`@MapperScan` + `SqlSessionFactoryBean` + `@EnableAspectJAutoProxy`
> 3. **改 Service**：`@Autowired UserMapper`，不再用 SqlSession
>
> **Mapper XML、实体类、切面写法完全不用改**，只是把「谁创建 SqlSession」「谁管理 Mapper」的职责，从手动代码交给 Spring。

---

按以上 16 步操作即可得到一个**完整可运行**的 MyBatis + Spring + AOP 整合项目，同时满足原两个项目的所有要求。
