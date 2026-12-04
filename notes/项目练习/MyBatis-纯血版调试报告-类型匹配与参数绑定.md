---
title: "MyBatis 纯血版调试报告：从 ClassNotFound 到 Data truncation"
date: 2026-09-01
category: 项目练习
tags:
  - 项目
  - mybatis

---

# MyBatis 纯血版调试报告：从 ClassNotFound 到 Data truncation

> 目标项目：`week6/day-7-2`（MyBatis 纯血版练习）
> 调试场景：从 IDEA 直接运行 `com.lanou.Main`，依次出现三类错误，最终定位到 **Mapper XML 与接口契约不一致 + MySQL 类型隐式转换**。

---

## 一、问题总览

| 阶段 | 报错关键词 | 根因 | 修复位置 |
| :--- | :--- | :--- | :--- |
| 1 | `ClassNotFoundException: com.oulan.pojo.User` | XML 中 `resultType` 包名拼写错误（`oulan`/`lanou`） | `usermapper.xml` |
| 2 | `Communications link failure`<br>`Connection refused: connect` | MySQL Server 服务未启动 | 系统服务 / 手动启动 `mysqld` |
| 3 | `Data truncation: Truncated incorrect DOUBLE value: 'fayunyao'` | `delete` 接口按 `id` 删，XML 却按 `account` 删，导致 `varchar = int` 的隐式 DOUBLE 转换失败 | `UserMapper.java` + `usermapper.xml` |

---

## 二、阶段一：ClassNotFoundException —— 包名写错

### 2.1 报错信息

```text
Could not resolve type alias 'com.oulan.pojo.User'
Cause: java.lang.ClassNotFoundException: Cannot find class: com.oulan.pojo.User
```

### 2.2 根因

XML 中写的是 `com.oulan.pojo.User`，而实际源码包是 `com.lanou.mybatistest.pojo.User`。

> 注意：不只是 `oulan` 和 `lanou` 拼反了，实际项目结构里 `User` 还在 `mybatistest` 子包下。

### 2.3 修复

```xml
<!-- 错误 -->
<select id="selectOne" resultType="com.oulan.pojo.User">

<!-- 正确 -->
<select id="selectOne" resultType="com.lanou.mybatistest.pojo.User">
```

### 2.4 教学要点

- MyBatis 解析 XML 时，会把 `resultType` / `parameterType` / `typeAlias` 里的字符串交给 JVM 去 `Class.forName()`。
- 一旦包名、类名、大小写有一个不对，就报 `ClassNotFoundException`。
- 在 IDEA 中可以用 `Ctrl + 单击` 验证类是否能跳转到源码。

---

## 三、阶段二：Communications link failure —— MySQL 没启动

### 3.1 报错信息

```text
CommunicationsException: Communications link failure
...
Caused by: java.net.ConnectException: Connection refused: connect
```

### 3.2 根因

Java 程序能正常解析 MyBatis 配置，但连接 `localhost:3306` 时，MySQL 服务端没有进程在监听。

用客户端验证同样失败：

```powershell
mysql -h localhost -P 3306 -u root -p
# ERROR 2003 (HY000): Can't connect to MySQL server on 'localhost:3306' (10061)
```

### 3.3 修复

**方法 A：注册为 Windows 服务（推荐，持久化）**

管理员权限 PowerShell：

```powershell
& 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe' `
  --install MySQL80 `
  --defaults-file='C:\ProgramData\MySQL\MySQL Server 8.0\my.ini'
net start MySQL80
```

**方法 B：临时启动（不调试时关闭）**

```powershell
& 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe' `
  --defaults-file='C:\ProgramData\MySQL\MySQL Server 8.0\my.ini'
```

### 3.4 教学要点

- `Communications link failure` 100% 是网络/进程问题，和 Java/MyBatis 代码无关。
- 先拿 `mysql` 客户端连接测试，客户端连不上，程序一定也连不上。
- MySQL 8.0 安装后必须初始化数据目录并启动服务，只装客户端不行。

---

## 四、阶段三：Data truncation —— 接口与 XML 契约不一致

### 4.1 报错信息

```text
MysqlDataTruncation: Data truncation: Truncated incorrect DOUBLE value: 'fayunyao'
SQL: delete from tb_user where account = ?
```

### 4.2 当时的代码状态

**`UserMapper.java`**

```java
public interface UserMapper {
    int insert(String account, String pwd);
    int delete(Integer id);                 // 按 id 删除
    int update(Integer id, String account, String pwd);
    User selectOne(Integer id);
    List<User> selectAll();
}
```

**`usermapper.xml`**

```xml
<mapper namespace="com.lanou.mybatistest.mapper.UserMapper">
    <insert id="insert">
        insert into tb_user(account,pwd) values(#{arg0},#{arg1})
    </insert>
    <insert id="select">   <!-- 错：select 不该用 insert 标签 -->
        select * from tb_user where account = #{arg0} and pwd = #{arg1}
    </insert>
    <insert id="update">   <!-- 错：update 不该用 insert 标签 -->
        update tb_user set pwd = #{arg0} where account=#{arg1}
    </insert>
    <insert id="delete">   <!-- 错：delete 不该用 insert 标签 -->
        delete from tb_user where account = #{arg0}
    </insert>
    <select id="selectOneByAccount">
        select * from tb_user where account = #{account}
    </select>
    <select id="selectAll">
        select * from tb_user;
    </select>
</mapper>
```

**`Main.java`**

```java
userMapper.delete(1);                                    // 传 Integer
int i = userMapper.update(null, "liguocheng", "...");    // id 为 null
User u = userMapper.selectOne(1);
```

### 4.3 根因拆解

1. **XML 标签语义错误**：`select` / `update` / `delete` 语句全部被包在 `<insert>` 标签里。MyBatis 对 DML 语句的标签有明确语义，混用会导致底层走错的 StatementHandler。
2. **参数语义错误**：`delete(Integer id)` 按 id 删，XML 却按 `account` 删。
3. **类型隐式转换爆炸**：`Main` 调用 `delete(1)`，MyBatis 把 `1` 传给 SQL 的 `account = ?`。MySQL 看到 `varchar(32) = int`，会尝试把两边转成 DOUBLE 做比较；当 `account` 列中存在 `'fayunyao'` 这类非数字字符串时，转换失败，报 `Truncated incorrect DOUBLE value`。
4. **`update` 参数顺序错误**：XML 里 `#{arg0}` 对应 `id`，`#{arg1}` 对应 `account`，结果把 `id` 设进了 `pwd` 字段。
5. **列名与字段名不一致**：表列叫 `pwd`，Java 字段叫 `password`，查询返回时需要显式映射。

### 4.4 修复后代码

**`UserMapper.java`**

```java
package com.lanou.mybatistest.mapper;

import com.lanou.mybatistest.pojo.User;
import org.apache.ibatis.annotations.Param;

import java.util.List;

public interface UserMapper {

    int insert(@Param("account") String account, @Param("pwd") String pwd);

    int delete(@Param("id") Integer id);

    int update(@Param("id") Integer id,
               @Param("account") String account,
               @Param("pwd") String pwd);

    User selectOne(@Param("id") Integer id);

    List<User> selectAll();
}
```

**`usermapper.xml`**

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE mapper
        PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.lanou.mybatistest.mapper.UserMapper">

    <!-- 数据库 pwd 列映射到 User.password 字段 -->
    <resultMap id="userResultMap" type="com.lanou.mybatistest.pojo.User">
        <id property="id" column="id"/>
        <result property="account" column="account"/>
        <result property="password" column="pwd"/>
    </resultMap>

    <insert id="insert">
        insert into tb_user(account, pwd) values(#{account}, #{pwd})
    </insert>

    <delete id="delete">
        delete from tb_user where id = #{id}
    </delete>

    <update id="update">
        update tb_user
        set account = #{account}, pwd = #{pwd}
        where id = #{id}
    </update>

    <select id="selectOne" resultMap="userResultMap">
        select id, account, pwd from tb_user where id = #{id}
    </select>

    <select id="selectAll" resultMap="userResultMap">
        select id, account, pwd from tb_user
    </select>

</mapper>
```

**`Main.java`**

```java
public class Main {
    public static void main(String[] args) throws IOException {
        String configPath = "mybatis-config.xml";
        InputStream is = Resources.getResourceAsStream(configPath);
        SqlSessionFactory ssf = new SqlSessionFactoryBuilder().build(is);
        SqlSession ss = ssf.openSession(true);
        UserMapper userMapper = ss.getMapper(UserMapper.class);

        // userMapper.insert("fdsa", "1234567890"); // 重复主键会报 Duplicate entry
        userMapper.delete(1);
        int i = userMapper.update(1, "liguocheng", "1234567890");
        System.out.println(i);

        userMapper.update(1, "liguocheng", "112233");

        User u = userMapper.selectOne(1);
        List<User> us = userMapper.selectAll();
    }
}
```

### 4.5 验证结果

```text
0
```

程序正常退出，无异常。输出 `0` 是因为当前数据库中 `id=1` 的记录不存在，`update` 影响行数为 0。

---

## 五、核心知识点总结

### 5.1 Mapper XML 标签语义

| 标签 | 用途 | 返回值 |
| :--- | :--- | :--- |
| `<insert>` | 插入 | `int`（影响行数） |
| `<delete>` | 删除 | `int`（影响行数） |
| `<update>` | 更新 | `int`（影响行数） |
| `<select>` | 查询 | 必须指定 `resultType` 或 `resultMap` |

> ⚠️ 不要把所有语句都塞到 `<insert>` 里。

### 5.2 多参数绑定：为什么需要 `@Param`

MyBatis 3.5+ 在编译时默认**不会保留方法参数名**（除非显式开启 `-parameters`）。

- 不加 `@Param`：MyBatis 只能用 `arg0`、`arg1`、`arg2`… 或 `param1`、`param2`…
- 加了 `@Param("id")`：XML 里可以直接写 `#{id}`，语义清晰，不易错位。

### 5.3 MySQL 隐式类型转换陷阱

当比较运算符两侧类型不一致时，MySQL 会按规则隐式转换。常见危险组合：

| 表达式 | MySQL 行为 | 风险 |
| :--- | :--- | :--- |
| `varchar = int` | 两边转 DOUBLE | 非数字字符串会报 `Truncated incorrect DOUBLE value` |
| `int = '123'` | 字符串转 int | 通常安全 |
| `datetime = '2026-09-01'` | 字符串转 datetime | 格式错误会报 warning |

**规避方法**：

1. Java 传参类型与数据库列类型一致。
2. SQL 中避免混用类型，必要时用 `CAST(column AS CHAR)` 或 `CAST(column AS SIGNED)`。
3. 设计表时列类型与业务语义严格对应。

### 5.4 列名与 Java 字段名不一致的处理

本例中数据库列是 `pwd`，Java 字段是 `password`，必须在 XML 中显式映射：

```xml
<resultMap id="userResultMap" type="com.lanou.mybatistest.pojo.User">
    <id property="id" column="id"/>
    <result property="account" column="account"/>
    <result property="password" column="pwd"/>
</resultMap>

<select id="selectOne" resultMap="userResultMap">
    select id, account, pwd from tb_user where id = #{id}
</select>
```

如果不映射，`password` 字段将为 `null`。

---

## 六、调试流程 checklist

运行 MyBatis 程序前按顺序检查：

1. **数据库服务**
   - [ ] `mysql -h localhost -P 3306 -u root -p` 能连上
   - [ ] 目标数据库和表已存在

2. **Mapper 接口与 XML 契约**
   - [ ] `namespace` 与接口全限定名一致
   - [ ] 方法名与 XML 的 `id` 一致
   - [ ] 参数数量、类型、顺序一致
   - [ ] 多参数方法加了 `@Param`

3. **XML 标签与 SQL 语义**
   - [ ] 增删改查分别用 `<insert>` / `<delete>` / `<update>` / `<select>`
   - [ ] `<select>` 有 `resultType` 或 `resultMap`

4. **类型与列名**
   - [ ] Java 传参类型与数据库列类型一致
   - [ ] 查询列名与 Java 字段名不一致时，使用 `resultMap` 或 `AS` 别名

5. **构建刷新**
   - [ ] IDEA 中执行 `Build → Rebuild Project`
   - [ ] 确认 `target/classes` 下的 `.class` 和 `.xml` 都是最新版本

---

## 七、常见错误速查表

| 错误 | 最可能原因 |
| :--- | :--- |
| `ClassNotFoundException: Cannot find class: xxx` | XML 中类全限定名写错，或类未编译 |
| `Communications link failure` | MySQL 服务没启动，或端口/地址错误 |
| `Truncated incorrect DOUBLE value` | `varchar` 与 `int` 混用比较 |
| `Parameter 'xxx' not found` | 多参数未加 `@Param`，或名字不匹配 |
| `Duplicate entry 'xxx' for key` | 插入重复主键/唯一键 |
| `There is no getter for property named 'xxx'` | Java 字段没有对应 getter |
| `Invalid bound statement (not found)` | XML 的 `namespace` 或 `id` 与接口不匹配 |

---

## 八、参考资料

- 本次调试项目：`week6/day-7-2`
- 相关课程笔记：`[[Week-06 数据库BASE]]`、`[[Week-XX JAVA服务端]]`
- MyBatis 官方文档映射器 XML 章节：https://mybatis.org/mybatis-3/sqlmap-xml.html
- MySQL 隐式类型转换规则：https://dev.mysql.com/doc/refman/8.0/en/type-conversion.html

---

*报告生成时间：2026-09-01*
*对应代码版本：week6/day-7-2 MyBatis 纯血版练习*
