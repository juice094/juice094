---
title: Week-06 JDBC-MyBatis 操练代码
date: 2026-08-28
category: 项目练习
tags:
  - 项目
  - mybatis

---

> 本文件整理自 `week6/jdbctest` 操练项目，按“JDBC 基础 → JDBC 工具封装 → MyBatis 入门”分层，便于对照 `Week-06 数据库BASE.md` 复习。

## 一、JDBC 基础查询

```java
package com.lanou;

import java.sql.*;

public class Main {
    public static void main(String[] args) throws ClassNotFoundException, SQLException {
        // 口诀：贾琏欲执事（加载→连接→预编译→执行→释放）
        Class.forName("com.mysql.cj.jdbc.Driver");
        try (Connection conn = DriverManager.getConnection(
                "jdbc:mysql://localhost:3306/db_test", "root", "你的密码");
             PreparedStatement ps = conn.prepareStatement(
                     "select * from tb_user where id = ?")) {
            ps.setInt(1, 1);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    System.out.println("id = " + rs.getInt(1));
                    System.out.println("account = " + rs.getString("account"));
                }
            }
        }
    }
}
```

> **要点**：`PreparedStatement` 防注入、支持预编译；`try-with-resources` 自动关闭；列索引从 1 开始。

## 二、JDBC 工具类 + 单例 + ThreadLocal

```java
package com.lanou.util;

import java.sql.*;

public class JDBCUtil {
    static {
        try {
            Class.forName("com.mysql.cj.jdbc.Driver");
        } catch (ClassNotFoundException e) {
            throw new RuntimeException(e);
        }
    }

    private final String url;
    private final String user;
    private final String pwd;
    private final ThreadLocal<Connection> local = new ThreadLocal<>();
    private static JDBCUtil instance;

    private JDBCUtil(String url, String user, String pwd) {
        this.url = url;
        this.user = user;
        this.pwd = pwd;
    }

    public static JDBCUtil getInstance(String url, String user, String pwd) {
        if (instance == null) {
            instance = new JDBCUtil(url, user, pwd);
        }
        return instance;
    }

    public Connection getConnection() throws SQLException {
        Connection conn = local.get();
        if (conn == null) {
            conn = DriverManager.getConnection(url, user, pwd);
            local.set(conn);
        }
        return conn;
    }

    public int update(String sql, Object... args) throws SQLException {
        try (PreparedStatement ps = getConnection().prepareStatement(sql)) {
            for (int i = 0; i < args.length; i++) {
                ps.setObject(i + 1, args[i]);
            }
            return ps.executeUpdate();
        }
    }

    public ResultSet select(String sql, Object... args) throws SQLException {
        PreparedStatement ps = getConnection().prepareStatement(sql);
        for (int i = 0; i < args.length; i++) {
            ps.setObject(i + 1, args[i]);
        }
        return ps.executeQuery(); // 注意：调用方需关闭
    }

    public void remove() {
        local.remove();
    }
}
```

> **注意**：`getInstance` 当前写法非线程安全，生产请用双重检查锁或静态内部类；`ThreadLocal` 用完必须 `remove()`，否则线程池场景下内存泄漏。

### 单例模式（双重检查锁）

```java
package com.lanou.util;

public class Singleton {
    private static volatile Singleton instance;

    private Singleton() {}

    public static Singleton getInstance() {
        if (instance == null) {
            synchronized (Singleton.class) {
                if (instance == null) {
                    instance = new Singleton();
                }
            }
        }
        return instance;
    }
}
```

> **面试点**：`volatile` 防止指令重排；`synchronized` 块减小粒度；双重检查既延迟加载又保证线程安全。

## 三、MyBatis 快速入门

### 1. 实体类 POJO

```java
package com.oulan.pojo;

public class User {
    private int id;
    private String account;
    private String pwd;

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getAccount() { return account; }
    public void setAccount(String account) { this.account = account; }
    public String getPwd() { return pwd; }
    public void setPwd(String pwd) { this.pwd = pwd; }
}
```

### 2. Mapper 接口

```java
package com.oulan.mapper;

import com.oulan.pojo.User;
import org.apache.ibatis.annotations.Param;

public interface UserMapper {
    User selectOne(@Param("account") String account,
                   @Param("pwd") String pwd);
}
```

### 3. Mapper XML

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE mapper
        PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.oulan.mapper.UserMapper">
    <select id="selectOne" resultType="com.oulan.pojo.User">
        select * from tb_user
        where account = #{account} and pwd = #{pwd}
    </select>
</mapper>
```

### 4. MyBatis 全局配置

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE configuration
        PUBLIC "-//mybatis.org//DTD Config 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-config.dtd">
<configuration>
    <environments default="dev">
        <environment id="dev">
            <transactionManager type="JDBC"/>
            <dataSource type="POOLED">
                <property name="driver" value="com.mysql.cj.jdbc.Driver"/>
                <property name="url" value="jdbc:mysql://localhost:3306/db_test"/>
                <property name="username" value="root"/>
                <property name="password" value="你的密码"/>
            </dataSource>
        </environment>
    </environments>
    <mappers>
        <mapper resource="mapper/usermapper.xml"/>
    </mappers>
</configuration>
```

### 5. 执行入口

```java
package com.oulan;

import com.oulan.mapper.UserMapper;
import com.oulan.pojo.User;
import org.apache.ibatis.io.Resources;
import org.apache.ibatis.session.SqlSession;
import org.apache.ibatis.session.SqlSessionFactory;
import org.apache.ibatis.session.SqlSessionFactoryBuilder;

import java.io.InputStream;

public class Main {
    public static void main(String[] args) throws Exception {
        String resource = "mybatis-config.xml";
        try (InputStream is = Resources.getResourceAsStream(resource)) {
            SqlSessionFactory factory = new SqlSessionFactoryBuilder().build(is);
            try (SqlSession session = factory.openSession()) {
                UserMapper mapper = session.getMapper(UserMapper.class);
                User user = mapper.selectOne("liguocheng", "666666");
                System.out.println(user);
            }
        }
    }
}
```

> **要点**：`SqlSessionFactory` 应用级单例；`SqlSession` 线程不安全，方法级使用；Mapper 接口由 MyBatis 动态代理实现。

## 四、易错点速查

| 项目 | 正确做法 | 常见错误 |
| :--- | :--- | :--- |
| 资源关闭 | `try-with-resources` 关闭 Connection/Statement/ResultSet | 只关 Connection，遗漏 ResultSet |
| 参数绑定 | `ps.setObject(i + 1, args[i])` | 索引从 0 开始 |
| ThreadLocal | 线程池场景 finally 中 `remove()` | 不 remove 导致连接泄漏/内存泄漏 |
| MyBatis 命名空间 | Mapper XML namespace 必须等于接口全限定名 | 写错导致绑定失败 |
| `#{}` vs `${}` | `#{}` 预编译防注入；`${}` 直接拼接，有注入风险 | 动态表名/列名误用 `#{}` |
| SqlSession 作用域 | 方法级，不能放在静态字段 | 多个线程共享同一会话 |

> **练习建议**：把 `JDBCUtil` 改成线程安全单例，并把 `select` 返回的 `ResultSet` 也封装成 `List<User>`，体会“从字段到对象”的 ORM 思想。
