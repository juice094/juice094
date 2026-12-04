---
title: "Week-07 MyBatis持久层"
date: 2026-09-02
category: 课程笔记
tags:
  - 课程
  - mybatis
---
> 前置知识：[[Week-06 数据库BASE]]（SQL）· [[Week-08 JAVA服务端]]（服务端整合）
> 配套代码：`week7/day-7-2/` · 比较表与速查表集中在 [[MyBatis-知识-BASE]]

## 0. 总览：MyBatis 是什么

MyBatis 是半自动 ORM 框架：SQL 由开发者自己写（保留 SQL 可控性），Java 对象与结果集之间的映射由框架完成（免除 JDBC 样板代码）。

### 执行流程（必须背下来）

```text
mybatis-config.xml 读取配置
    → SqlSessionFactoryBuilder.build() 创建 SqlSessionFactory（全局唯一，线程安全）
    → SqlSessionFactory.openSession() 创建 SqlSession（非线程安全，用完即关）
    → sqlSession.getMapper(XxxMapper.class) 拿到 Mapper 接口的动态代理
    → 调用代理方法 → 框架按 namespace + id 定位 XML 中的 SQL → 执行 → 按 resultMap/resultType 组装对象
```

口诀：**工厂建会话，会话取代理，代理调方法，XML 配语句**。

#### ![[SQL数据库知识-BASE#MyBatis 核心对象生命周期]]

### 最小骨架

```java
InputStream is = Resources.getResourceAsStream("mybatis-config.xml");
SqlSessionFactory ssf = new SqlSessionFactoryBuilder().build(is);
SqlSession ss = ssf.openSession(true);   // true = 自动提交事务
UserMapper mapper = ss.getMapper(UserMapper.class);
User user = mapper.selectOne(1);
ss.close();
```

⚠️ `openSession(true)` 只是学习时偷懒，生产环境应手动管理事务（`ss.commit()` / `ss.rollback()`）。

### 课堂版上手 7 步（`Main.java` 注释整理）

1. 创建参与业务的对象（pojo）
2. 创建 Java Mapper 映射器——一般**一表一对象一映射器**
3. 创建 XML 映射器
4. 通过 config 文件把 XML 映射器与 Java 映射器绑定（namespace 对齐 + `<mappers>` 注册）
5. Java Mapper 里写方法声明
6. XML Mapper 里写方法被调用时执行的具体 SQL
7. 业务层调用 Java Mapper 方法，MyBatis 自动把结果整理成对象

---

## 1. 配置文件层：mybatis-config.xml

### 1.1 元素顺序是强约束（DTD 校验）

MyBatis 启动时会用 DTD 校验配置文件，子元素**必须按固定顺序出现，且最多出现一次**：

```text
(properties?, settings?, typeAliases?, typeHandlers?, objectFactory?,
 objectWrapperFactory?, reflectorFactory?, plugins?, environments?,
 databaseIdProvider?, mappers?)
```

⚠️ 踩坑实录：写了两个 `<mappers>` 标签，直接启动失败——所有 `<mapper>` 必须放进同一个 `<mappers>`：

```xml
<!-- ✅ 正确 -->
<mappers>
    <mapper resource="mapper/usermapper.xml"/>
    <mapper resource="mapper/addressmapper.xml"/>
    <mapper resource="mapper/employeemapper.xml"/>
</mappers>
```

### 1.2 environments 与数据源

```xml
<environments default="dev">
    <environment id="dev">
        <transactionManager type="JDBC"/>       <!-- 事务交给 JDBC 管理 -->
        <dataSource type="POOLED">              <!-- POOLED = 连接池 -->
            <property name="driver" value="com.mysql.cj.jdbc.Driver"/>
            <property name="url" value="jdbc:mysql://localhost:3306/db_test"/>
            <property name="username" value="root"/>
            <property name="password" value="***"/>
        </dataSource>
    </environment>
</environments>
```

`environments` 可以配多套（dev / prod），`default` 指定用哪套；`POOLED` 表示使用 MyBatis 自带连接池（复用连接，避免每次新建 TCP）。

#### ![[SQL数据库知识-BASE#MyBatis XML 配置标签速查]]

---

## 2. 映射文件层：XxxMapper.xml

### 2.1 三条铁律

| 铁律 | 说明 |
|---|---|
| namespace = 接口全限定名 | 一个 XML 对应一个 Mapper 接口，**逐字符一致** |
| statement id = 接口方法名 | 框架按 `namespace.id` 唯一定位 SQL |
| 注册了才生效 | XML 必须在 `mybatis-config.xml` 的 `<mappers>` 中登记 |

⚠️ 踩坑实录：namespace 写成 `EmployeeMapper`，接口叫 `EmployeesMapper`（差一个 s），报 `not known to the MapperRegistry`。

⚠️ 踩坑实录：接口方法叫 `selectOne`，XML 里写成 `selectById`，报 `Invalid bound statement (not found)`。

### 2.2 resultType 与 resultMap

- `resultType`：结果集**列名**与 Java **属性名**一致时用（框架自动映射）。
- `resultMap`：列名与属性名不一致、或有关联对象时用，需先 `<resultMap>` 定义再引用。

```xml
<!-- 列名 pwd → 属性 password：靠 resultMap 桥接 -->
<resultMap id="userResultMap" type="com.lanou.mybatistest.pojo.User">
    <id property="id" column="id"/>
    <result property="account" column="account"/>
    <result property="password" column="pwd"/>
</resultMap>

<select id="selectOne" resultMap="userResultMap">
    select id, account, pwd from tb_user where id = #{id}
</select>
```

⚠️ 踩坑实录：`select` 既不写 `resultType` 也不写 `resultMap`——编译能过，运行查询结果全为 `null`，因为框架不知道把结果组装成什么对象。

#### ![[MyBatis-知识-BASE#比较视角：resultType vs resultMap]]

### 2.3 as 别名：另一条桥

也可以在 SQL 里用 `as` 把列名改成属性名，让 `resultType` 自动映射生效：

```sql
select a.id as id, u.pwd as password from ...
```

实际项目里 `pwd as password` 就是这么做的。**两种手段选一种即可**，复杂场景（关联映射）必须走 resultMap。

---

## 3. 关联映射

### 3.1 一对一：association

场景：地址（Address）属于一个用户（User），`Address` 类里有 `private User uid;`。

```xml
<resultMap id="AddressMap" type="com.lanou.mybatistest.pojo.Address">
    <id property="id" column="id"/>
    <result property="contries" column="contries"/>
    <result property="province" column="province"/>
    <result property="city" column="city"/>
    <result property="detile" column="detile"/>

    <!-- 一对一：javaType 指定关联对象的类型 -->
    <association property="uid" javaType="com.lanou.mybatistest.pojo.User">
        <id column="uid" property="id"/>            <!-- 查询列别名 uid → User.id -->
        <result property="account" column="account"/>
        <result property="password" column="password"/>
    </association>
</resultMap>

<select id="selectOne" resultMap="AddressMap">
    select a.id, a.contries, a.province, a.city, a.detile,
           u.id as uid, u.account, u.pwd as password
    from tb_address a, tb_user u
    where a.uid = u.id and a.id = #{id}
</select>
```

要点：

- `association` 的 `property` 对应 Java 字段名；`javaType` 对应字段类型。
- 列别名 `uid` 同时用于关联外键值和映射给 `User.id`，所以 SQL 必须 `u.id as uid`。
- 一对一联查只返回 1 条记录，`selectOne` 安全。

### 3.2 一对多：collection（基础）

场景：用户（User）有多个地址，`User` 类里有 `private List<Address> addresses;`。

```xml
<collection property="addresses"
            ofType="com.lanou.mybatistest.pojo.Address">
    <id property="id" column="bid"/>
    <result property="contries" column="contries"/>
    <result property="province" column="province"/>
    <result property="city" column="city"/>
    <result property="detile" column="detile"/>
</collection>
```

要点：

- `property` 必须**逐字符**等于 Java 字段名（`addresses`，不是 `address`）。
- `ofType` 指定集合**元素**类型，必填——报 `Ambiguous collection type` 就是缺它。
- 此片段不是独立文件，放在 `type="...User"` 的 `<resultMap>` 内部使用（完整骨架见 §4.2）。

#### ![[MyBatis-知识-BASE#resultMap 关联映射元素速查]]

---

## 4. 一对多的两种实现（重点）

### 4.1 路线一：一条 SQL 联查

JOIN 出 N 行，靠 resultMap 的 collection **按主键合并**成 1 个 User + N 个 Address。

以下是 `week7/day-7-2` 项目中**当前生效**的写法（`usermapper.xml`）：

```xml
<resultMap id="userWithAddress" type="com.lanou.mybatistest.pojo.User">
    <id column="aid" property="id"/>
    <result column="account" property="account"/>
    <result column="password" property="password"/>
    <collection property="addresses" ofType="com.lanou.mybatistest.pojo.Address" autoMapping="true">
        <id column="bid" property="id"></id>
    </collection>
</resultMap>

<select id="selectOneById" resultMap="userWithAddress">
    select a.id as aid, a.account as account, b.*
    from tb_user as a, tb_address as b
    where a.id = b.uid and a.id = #{id}
</select>
```

两个值得研究的细节：

- `autoMapping="true"`：collection 内**未显式声明**的列（`b.*` 带出的 `contries`、`province`、`city`、`detile`）按列名与属性名自动匹配，省掉一串 `<result>`。两表联查时总有一边要起别名（`a.id as aid`），就是为了给自动映射腾出不冲突的列名。
- ⚠️ `<id column="bid">` 是个瑕疵：SQL 里是 `b.*`，结果集中只有 `id` 列、**没有 `bid` 列**，所以 Address 的 id 映射不到——实际运行输出里正是 `Address(id=null, contries=中国, ...)`。想修复就把 SQL 改成 `b.id as bid`，或把 column 改成 `id`。

⚠️ **致命限制**：`selectOne()` 内部先取完整 List，只要 `size > 1` 就抛 `TooManyResultsException`——条数校验发生在 collection 合并**之前**。Java 方法返回类型是单个 `User` 时，联查路线必然失败（项目里 `selectOneById` 返回单个 `User`，所以这份生效代码跑 `id=2` 会直接抛异常，是课堂留的待改作业）。

适用条件：Java 方法返回 `List<User>`（如"查出所有用户及其地址"）。

### 4.2 路线二：嵌套子查询（推荐）

主查询返回 1 条用户，collection 用 `select` 触发子查询，把 `column` 指定的列值作为参数传进去：

```xml
<!-- Address 基础映射：子查询的返回目标，必须自己定义一份 -->
<resultMap id="addressResultMap" type="com.lanou.mybatistest.pojo.Address">
    <id property="id" column="id"/>
    <result property="contries" column="contries"/>
    <result property="province" column="province"/>
    <result property="city" column="city"/>
    <result property="detile" column="detile"/>
</resultMap>

<resultMap id="userWithAddress" type="com.lanou.mybatistest.pojo.User">
    <id property="id" column="id"/>
    <result property="account" column="account"/>
    <result property="password" column="pwd"/>
    <!-- column="id"：把主查询的 id 列值传给子查询 -->
    <collection property="addresses" ofType="com.lanou.mybatistest.pojo.Address"
                column="id" select="selectAddressesByUserId"/>
</resultMap>

<select id="selectOneById" resultMap="userWithAddress">
    select id, account, pwd from tb_user where id = #{id}
</select>

<select id="selectAddressesByUserId" resultMap="addressResultMap">
    select id, contries, province, city, detile
    from tb_address where uid = #{id}
</select>
```

执行顺序：先执行主查询（1 行）→ 对每行执行 `selectAddressesByUserId`（N 行）→ 组装。

⚠️ 项目状态说明：这套写法在 `usermapper.xml` 里以**整段注释**的形式保留（文件顶部注释块），当前生效的是 §4.1 的联查版。自己动手时，把注释块启用、生效版注释掉即可。

#### ![[MyBatis-知识-BASE#比较视角：联查 JOIN vs 嵌套子查询]]

---

## 5. 参数传递规则

### 5.1 四种形态速查

⚠️ 单参数的两条规则不要混：

- **单参 + 基本类型**（int / String 等）：`#{}` 里写什么都行，框架不校验名字；
- **单参 + 自定义对象**（Address 等）：`#{}` 里必须写**属性名**（如 `#{contries}`），框架会按属性取值——若想用 `#{address.contries}` 这种带前缀的写法，必须加 `@Param("address")` 给参数命名。

多参数时规则简单：有 `@Param` 按注解名，没有则只能用 `param1` / `param2` 或 `arg0` / `arg1`——所以多参数建议一律加 `@Param`。

#### ![[MyBatis-知识-BASE#参数传递四形态速查]]

### 5.2 踩坑实录

```java
int updateAddress(Address address);   // 无 @Param
```

```xml
set contries = #{address.contries}   <!-- ❌ 报错：no getter for property 'address' -->
```

单参数无注解时，参数对象本身直接暴露，不存在名为 `address` 的属性。两种修法：

```java
int updateAddress(@Param("address") Address address);   // 修法一：加注解，XML 保持 #{address.xxx}
```

```xml
set contries = #{contries}          <!-- 修法二：去掉前缀，直接引用属性 -->
```

报错 `Parameter 'xxx' not found. Available parameters are [emp, param1]` 时，看 **Available parameters** 列表——它告诉你此刻能用的名字有哪些。

---

## 6. 动态 SQL

### 6.1 if：条件片段

```xml
<if test="address.contries != null">
    contries = #{address.contries},
</if>
```

`test` 里是 OGNL 表达式，直接访问参数对象的属性。

### 6.2 set：解决动态更新的逗号难题

需求：只更新非空字段。手写 `set` 的隐患——最后一个成立的 `<if>` 后面**不能**有逗号，但不同字段组合下"最后一个"不固定：

```xml
<!-- ❌ 当 detile 为 null 时，SQL 末尾残留逗号 → 语法错误 -->
update tb_address
set
<if test="address.contries != null">contries = #{address.contries},</if>
<if test="address.detile != null">detile = #{address.detile},</if>
where id = #{address.id}
```

`<set>` 标签的职责：把每个 `<if>` 片段都带上逗号写，它自动**剔除末尾多余逗号**：

```xml
<!-- ✅ -->
update tb_address
<set>
    <if test="address.contries != null">contries = #{address.contries},</if>
    <if test="address.province != null">province = #{address.province},</if>
    <if test="address.city != null">city = #{address.city},</if>
    <if test="address.detile != null">detile = #{address.detile},</if>
</set>
where id = #{address.id}
```

### 6.3 foreach：批量操作

遍历集合生成 IN 子句或批量 VALUES，项目里的批量插入（`addressmapper.xml` 的 `insertBath`）就是它的应用：

```xml
<insert id="insertBath">
    insert into tb_address (uid, contries, province, city, detile) values
    <foreach collection="list" index="i" item="item" open="(" separator="),(" close=")">
        #{item.id}, #{item.contries}, '${item.province}', #{item.city}, #{item.detile}
    </foreach>
</insert>
```

| 属性 | 含义 |
|---|---|
| `collection` | 要遍历的集合名（单参数 List 时可用 `list` / `collection`，加 `@Param` 后用注解名） |
| `item` | 元素别名，`#{}` 里通过别名引用 |
| `index` | 元素下标别名（本例未用到，一般可省略） |
| `open` / `close` | 整个循环体的包裹符——本例 `open="(" close=")"` 配合 `separator="),("`，让每个元素自带括号，等价于拼出 `values (...),(...)` |
| `separator` | 元素之间的分隔符 |

⚠️ 注意 `'${item.province}'`：这里用的是 `${}` **字符串拼接**（课堂演示"把字符串扔进来"的写法），不是预编译占位。实际项目里**值一律用 `#{}`**；`${}` 仅用于表名、列名等无法预编译的位置，否则就是 SQL 注入敞口（见 §11 Q2）。

### 6.4 where：动态条件的 AND 难题

与 `<set>` 解决逗号同理：多个 `<if>` 拼 `where` 条件时，第一个条件前多出来的 `AND` 由 `<where>` 自动剔除（末尾多余的 `AND` / `OR` 也一并处理）。

#### ![[MyBatis-知识-BASE#动态 SQL 标签速查]]

---

## 7. 主键回填：selectKey

场景：主键由数据库生成（uuid、自增），insert 时不知道值，插入后需要回填到实体对象中。

```xml
<insert id="insert">
    <selectKey keyProperty="emp.emp_no" keyColumn="emp_no"
               order="AFTER" resultType="java.lang.String">
        select emp_no from tb_emp
        where account = #{emp.account} and pwd = #{emp.pwd}
    </selectKey>
    insert into tb_emp values(replace(uuid(),'-',''), #{emp.account}, #{emp.pwd})
</insert>
```

⚠️ 踩坑实录：`resultType` 误写成实体类全名。selectKey 查的是**主键值**，类型是主键的 Java 类型，不是实体类型。

#### ![[MyBatis-知识-BASE#selectKey 主键回填属性速查]]

> 三种回填方式（useGeneratedKeys / AFTER / BEFORE）的选型对比见 §16.2。

---

## 8. 注解式 SQL

简单语句（无动态 SQL、无复杂映射）可以直接写在接口上：

```java
@Select("select * from tb_address where uid = #{uid}")
List<Address> selectMy(@Param("uid") Integer uid);
```

口诀：**简单注解，复杂 XML**。需要 `<if>` / `<set>` / resultMap 关联映射时，注解力不从心。

#### ![[MyBatis-知识-BASE#比较视角：XML 映射 vs 注解式]]

---

## 9. 对象组装层：Lombok 与构造器

MyBatis 反射创建对象依赖**无参构造器**，所以实体类常备：

```java
@Data
@AllArgsConstructor
@NoArgsConstructor
public class User { ... }
```

⚠️ 踩坑实录：`User` 新增 `addresses` 字段后，`new User(777, null, null)` 编译报错——构造器参数已变成 4 个。给关联属性传值的稳妥写法：

```java
User u = new User();
u.setId(777);           // 只要 id，其余字段留给 MyBatis 后续填充
Address a = new Address(7, "国家", "省份", "城市", "街道", u);
```

类型红线：`Address.uid` 是 `User` 类型，构造时传 `int` 报"不兼容的类型"——**实体里放的是对象，不是外键值**。

---

## 10. 异常速查

以下异常表全部来自 `day-7-2` 实战，按"异常 → 根因 → 排查方向"三列组织：

#### ![[MyBatis-知识-BASE#MyBatis 异常速查表]]

排查总纲：**先看 Caused by 最底层一行，它才是真根因**；SQL 类错误一律先拷到 MySQL 客户端验证。

---

## 11. 面试问答块

**Q：resultType 和 resultMap 的区别？**
A：resultType 是自动映射，要求列名与属性名一致，适合简单查询；resultMap 手工指定列→属性映射，支持关联（association / collection），适合列名不一致和联查场景。二者只能选一个。

**Q：#{} 和 ${} 的区别？**
A：`#{}` 是预编译占位符，参数以 PreparedStatement 方式绑定，防 SQL 注入；`${}` 是字符串直接拼接，有注入风险，仅用于表名、列名等无法预编译的位置。

**Q：MyBatis 的一对多怎么实现？**
A：两种方式。一是 JOIN 联查 + collection 按主键合并，适合返回 List，单条 SQL；二是嵌套子查询，主查询单条 + collection 的 select 触发子查询，适合返回单个对象，但有 N+1 问题。

**Q：MyBatis 执行一个查询的完整流程？**
A：SqlSessionFactoryBuilder 读取配置构建 SqlSessionFactory → openSession 得到 SqlSession → getMapper 获得接口动态代理 → 方法调用按 namespace + id 定位 MappedStatement → Executor 执行 SQL → 按 resultMap / resultType 做结果集映射 → 返回对象。

**Q：mapper 接口没有实现类，为什么能调用？**
A：MyBatis 使用 JDK 动态代理，为接口生成代理对象，invoke 时按"接口全限定名.方法名"到 Configuration 中找 MappedStatement，转而执行 SQL。

---

## 12. 完整工作示例（day-7-2 项目结构）

```text
week7/day-7-2/
├── src/main/resources/
│   ├── mybatis-config.xml          # 环境 + 数据源 + mappers 注册
│   └── mapper/
│       ├── usermapper.xml          # User 单表 CRUD + 一对多（联查版生效中，嵌套子查询正确版在注释块里）
│       ├── addressmapper.xml       # Address CRUD + 一对一 association + 批量插入 foreach
│       └── employeemapper.xml      # uuid 主键回填 selectKey
└── src/main/java/com/lanou/mybatistest/
    ├── pojo/                       # User / Address / Employees（@Data + 双构造）
    └── mapper/                     # 接口（方法名与 XML id 一一对应）
```

学习路径建议：先跑通单表 CRUD（usermapper）→ 再攻一对一（addressmapper）→ 最后一对多（usermapper 的 selectOneById）→ 动态 SQL 与 selectKey 作为进阶。后续练手项目见 §13（分布式 ID 与分页）与 §14（学生管理系统）。

---

## 13. 分布式 ID 与分页（2026-09-03）

### 13.1 雪花算法：分布式下的全局唯一 ID

单机自增 ID 在分布式业务（多台服务器一起对外提供服务）下会冲突，且无法从 ID 本身定位问题来源。雪花算法把 ID **编码**后生成：41 位时间戳（含时间、可排序）+ 10 位服务器编号（哪台机器生成，出错可定位那台服务器的日志）+ 12 位序列号（同一毫秒内自增，防冲突）。

> **面试一句话**：自增快但分布式不可用；UUID 全局唯一但无序、占空间大；雪花算法用"时间戳 + 机器号 + 序列号"编码，兼得唯一、有序、可定位。

#### ![[SQL数据库知识-BASE#比较视角：分布式 ID 方案]]

### 13.2 selectKey 的另一种用法：BEFORE 生成式

day-7-2 员工表用的是 uuid 主键：insert 里 `replace(uuid())` 生成主键，selectKey AFTER 再按业务字段（account + pwd）回查；课堂还演示了 BEFORE 生成式——insert **之前**先执行 selectKey 的 SQL 生成 uuid，insert 里直接引用它：

```xml
<insert id="insertEmployee">
    <selectKey keyProperty="empNo" resultType="java.lang.String" order="BEFORE">
        select replace(uuid(),'-','')
    </selectKey>
    insert into employees(emp_no, name) values(#{empNo}, #{name})
</insert>
```

#### ![[MyBatis-知识-BASE#比较视角：selectKey BEFORE 生成 vs AFTER 回查]]

### 13.3 物理分页 vs 逻辑分页

- **逻辑分页**：一条 SQL 查全部，内存里裁剪（`RowBounds(0,20)`）。数据量大时内存与网络传输都扛不住。
- **物理分页**：SQL 层只查一页（`limit`，或 PageHelper 拦截器改写 SQL）。大表性能依赖索引，⚠️ 深分页会使索引下推失效（没法 push down）。
- 分库分表后的分页是老大难（PageHelper 也绕不开），多为遗留项目问题。
- **课程结论：以后使用物理分页。**

#### ![[SQL数据库知识-BASE#比较视角：物理分页 vs 逻辑分页]]

> 课程预告（延后学习，暂不进复习资料）：redis 消息队列（导入二级缓存）→ Spring 微服务 → SPI（少问但需知，见 SQL BASE 现有表）→ 拦截器。

---

## 14. 学生管理系统（2026-09-04 mybatis-test）

day-7-2 是"单文件面向过程"写法；本项目从头做一个练手系统，完成"面向过程 → 三层职责"的过渡。配套代码：`week7/mybatis-test/`。

### 14.1 建表先写数据字典

> 建表是非常重要的工作。**先写数据字典、再建表**——"java generator 不推荐使用，mysql 大于业务的重要性"，靠工具反向生成、创建顺序反了是本末倒置。

**数据字典：学生表（tb_stu）**

| 列名 | 数据类型 | 主键 | 自增 | 可空 | 唯一 | 含义 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| id | int | ✅ | ✅ | 否 | ✅ | 该表主键 |
| account | varchar(32) | - | - | 否 | ✅ | 学生登录用账号 |
| pwd | varchar(32) | - | - | 否 | - | 学生登录用密码 |
| realname | varchar(32) | - | - | 是 | - | 学生的真实姓名 |

**数据字典：学生个人信息表（tb_stu_info）**

| 列名 | 数据类型 | 主键 | 自增 | 可空 | 唯一 | 含义 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| id | int | ✅ | ✅ | 否 | ✅ | 本表主键 |
| realname | varchar(32) | - | - | 是 | - | 适当冗余是可以的 |
| gender | varchar(16) | - | - | 是 | - | 性别 |
| phonenum | varchar(32) | - | - | 是 | ✅ | 联系电话 |
| emer_cont | varchar(32) | - | - | 是 | - | Emergency Contact（紧急联系人） |
| emer_cont_num | varchar(32) | - | - | 是 | - | 紧急联系人电话 |
| uid | int | - | - | 是 | - | 指向 tb_stu 的逆 id |

```sql
create table tb_stu_info(
id int primary key auto_increment,
realname varchar(32),
gender varchar(16),
phonenum varchar(32) unique,
emer_cont varchar(32),
emer_cont_num varchar(32),
uid int);
```

课堂白板（数据字典的实体拆分思路：学生/班级/教师与其信息表分离）：

![[Week06-数据字典示例.canvas]]

### 14.2 设计权衡（课堂讨论结论）

- **适当冗余是可以的**：tb_stu_info 冗余 realname，避免每次查个人信息都联学生表。
- **uid 逆 id 的维护位置**：重业务在**辅表**维护逆 id（本项目 uid 在辅表），重效率会在**主表**维护辅表 id——两种都成立，按业务权重选。
- **统计字段不进业务表**："可能需要统计班级和年级别，但不确定是否放在这个表中"——犹豫就说明不该进，统计应单独考虑。

### 14.3 MybatisUtil：连接管理收敛进工具类

```java
package com.lanou.util;

import org.apache.ibatis.io.Resources;
import org.apache.ibatis.session.SqlSession;
import org.apache.ibatis.session.SqlSessionFactory;
import org.apache.ibatis.session.SqlSessionFactoryBuilder;

import java.io.IOException;
import java.io.InputStream;

public class MybatisUtil {
    private static MybatisUtil instance;

    private SqlSessionFactory ssf;

    private MybatisUtil() throws IOException {
        String path = "mybatis-config.xml";
        InputStream is = Resources.getResourceAsStream(path);
        ssf = new SqlSessionFactoryBuilder().build(is);
        local = new ThreadLocal<>();
    }

    public static MybatisUtil getInstance() throws IOException {
        if (instance == null) {
            synchronized (MybatisUtil.class) {
                if (instance == null) {
                    instance = new MybatisUtil();
                }
            }
        }
        return instance;
    }

    private ThreadLocal<SqlSession> local;

    private SqlSession getSqlSession() {
        SqlSession ss = local.get();
        if (ss == null) {
            ss = ssf.openSession(true);   // true = 自动提交
            local.set(ss);
        }
        return ss;
    }

    public <T> T getMapper(Class<T> clazz) {
        SqlSession ss = getSqlSession();
        return ss.getMapper(clazz);
    }
}
```

#### ![[MyBatis-知识-BASE#MybatisUtil 单例与 ThreadLocal 速查]]

### 14.4 三层调用链

```java
// Main.java —— 以后的 main 只调用 service，所有数据库信息全部由 service 调取 mapper 提供
IStudentService ssi = new StudentServiceImpl();
Student s = ssi.studentLogin(new Student(null, account, pwd, null));

// 拿到学生后，再由 service 反查个人信息
IStudentInfoService studentInfoService = new StudentInfoServicempl();
StudentInfo info = studentInfoService.selectByStudent(s);
```

**service 三要点**（见 `StudentServiceImpl`）：入参校验（null / 空串抛异常）→ 调 mapper 查库 → 查不到要有兜底（登录安全两条路：库里查要防 SQL 注入；Java 层对比则密码绝不以明文过业务层，防撞库）。

batchInsert（foreach 批量插入）：

```xml
<insert id="batchInsert" parameterType="java.util.List">
    INSERT INTO tb_stu(account, pwd, realname) VALUES
    <foreach collection="list" item="stu" open="(" separator="),(" close=")">
        #{stu.account}, #{stu.pwd}, #{stu.realName}
    </foreach>
</insert>
```

**命名映射两路**：`mapUnderscoreToCamelCase=true` 让下划线列名自动转驼峰；或显式 resultMap 逐列桥接。同一张表二选一，不要重复映射。

#### ![[MyBatis-知识-BASE#三层职责与业务层经验速查]]

### 14.5 配置速查（生产形态 mybatis-config.xml）

```xml
<settings>
    <setting name="logImpl" value="STDOUT_LOGGING"/>              <!-- 调试打印 SQL -->
    <setting name="mapUnderscoreToCamelCase" value="true"/>       <!-- 下划线 → 驼峰 -->
</settings>
<plugins>
    <plugin interceptor="com.github.pagehelper.PageInterceptor"/> <!-- PageHelper 分页 -->
</plugins>
```

⚠️ plugins 须写在 environments 之前（DTD 顺序）。

#### ![[MyBatis-知识-BASE#配置速查（mybatis-config.xml 生产形态）]]

---

## 15. MyBatis 缓存（2026-09-03 课堂白板）

课程预告"redis 消息队列导入二级缓存"的前置概念：MyBatis 自带两级缓存，先建立层级认知，redis 方案延后。

**缓存生效顺序**：一次查询先查一级缓存（SqlSession 级，内存，默认开启）→ 未命中查二级缓存（namespace 级，可自定义存内存或硬盘，默认关闭）→ 仍未命中才查数据库；命中后逐级回填。

![[Week06-MyBatis缓存层级.canvas]]

#### ![[MyBatis-知识-BASE#比较视角：一级缓存 vs 二级缓存]]

> **使用纪律**：一级缓存随 SqlSession 生灭，练手无感；二级缓存开启后，⚠️ 联查场景另一张表的更新不会失效本 namespace 缓存（脏读），生产环境统一改用 redis 这类集中缓存。

---

## 16. 教务系统数据初始化（day-7-4）

教师强调 MyBatis 熟练度的载体项目：五表教务系统 + 批量造数。配套代码 `week7/day-7-4/`，建表脚本 `week7/init_no_fk.sql`。

### 16.1 五表建模：无外键的逻辑关联设计

**数据字典总览**：

| 表 | 职责 | 关键列 | 逻辑关联 |
| :--- | :--- | :--- | :--- |
| class 班级 | 班级信息 + 学生数统计 | class_id（PK 自增）/ grade / student_count | head_teacher_id → teacher |
| teacher 教师 | 教师基本信息 | teacher_id（PK）/ phone（UNIQUE） | — |
| student_login 登录凭证 | 学号 + 密码 + 登录统计 | student_no（UNIQUE）/ password / login_count | student_no → student_info |
| student_info 学生信息 | 业务信息（与凭证分表） | student_no（UNIQUE）/ class_id / birth_date | class_id → class |
| course_selection 选课 | 选课记录 + 成绩 | selection_id（PK）/ student_no / teacher_id / score / status | student_no、teacher_id 逻辑关联 |

**设计权衡**（对 §14.2 的深化）：

- **无物理外键**：脚本名即立场 `init_no_fk`——表间只靠逻辑关联（应用层保证），关联查询用 `LEFT JOIN` 写在 SQL 里。好处：批量插入 / 造数不受约束顺序限制，删改自由；代价：完整性靠代码自觉。⚠️ 这是教学实验的取舍，生产是否去外键看团队规范。
- **登录凭证与业务信息分表**：呼应 §14.2，密码字段单独成表，泄露面最小化。
- **统一审计列**：`create_time DEFAULT CURRENT_TIMESTAMP`、`update_time ... ON UPDATE CURRENT_TIMESTAMP`——时间戳维护交给数据库，应用零代码。
- **索引伴随建表**：UNIQUE 键（student_no / phone）+ 常用过滤列普通索引（grade / class_id / semester）一次到位。
- ⚠️ 示例密码是 123456 的 MD5——生产应加盐慢哈希（bcrypt 等），MD5 已被彩虹表破解。

### 16.2 主键回填第三式：useGeneratedKeys

day-7-4 班级表批量插入，自增主键逐条回填每个对象：

```xml
<insert id="insertBatch" useGeneratedKeys="true" keyProperty="classId">
    insert into class (class_name, grade, major, student_count, head_teacher_id)
    values
    <foreach collection="list" item="c" separator=",">
        (#{c.className}, #{c.grade}, #{c.major}, #{c.studentCount}, #{c.headTeacherId})
    </foreach>
</insert>
```

#### ![[MyBatis-知识-BASE#比较视角：主键回填三方式]]

### 16.3 登录闭环：查凭证 → 记一笔

```xml
<select id="selectByStudentNo" resultType="com.lanou.entity.StudentLogin">
    SELECT * FROM student_login WHERE student_no = #{studentNo}
</select>

<update id="updateLoginRecord">
    UPDATE student_login
    SET last_login_time = NOW(), login_count = login_count + 1
    WHERE student_no = #{studentNo}
</update>
```

> **计数器自增写法**：`login_count = login_count + 1` 是数据库内原子自增，避免"查出 +1 再 update"的竞态；`NOW()` 取库时间，规避应用与库时钟不一致。

### 16.4 MyBatisUtils：工具类第三版

```java
public class MyBatisUtils {
    private static SqlSessionFactory sqlSessionFactory;

    static {
        try {
            InputStream inputStream = Resources.getResourceAsStream("mybatis-config.xml");
            sqlSessionFactory = new SqlSessionFactoryBuilder().build(inputStream);
        } catch (IOException e) {
            throw new RuntimeException("MyBatis 初始化失败", e);
        }
    }

    public static SqlSession getSqlSession() {
        return sqlSessionFactory.openSession(true);
    }
}
```

> static 块初始化失败直接抛 `RuntimeException`——**初始化异常不允许静默吞掉**（对比 §14.3 构造器抛 IOException 一路 throws 到 main 的写法）。

#### ![[MyBatis-知识-BASE#MyBatis 工具类写法演进对比]]

### 16.5 批量造数：存储过程 vs 应用层 foreach

压测级造数（如十万学生）两路：

- **DB 存储过程**：`generate_students(num, class_id)`——循环 + `INSERT IGNORE` 防重 + 学号规则 `CONCAT + LPAD` 补齐，最后 `UPDATE class SET student_count = (SELECT COUNT(*) ...)` 回写统计。
- **应用层**：`DataGenerator`（本项目留空待实现）+ foreach 批量插入——一次网络往返插一批。

> **批量插入性能铁律**：永远多条 VALUES 一次提交，不要逐条 insert；`INSERT IGNORE` 在唯一键冲突时跳过而非报错，适合可重入的造数脚本。

---

## 比较视角与速查总表

| 比较视角 | 一句话结论 |
| :--- | :--- |
| resultType vs resultMap | 自动映射用 resultType，关联 / 列名不符用 resultMap，二者只能选一 |
| association vs collection | 一对一 association（javaType），一对多 collection（ofType 必填） |
| 联查 vs 嵌套子查询 | 返回单对象用子查询，返回列表用联查 |
| #{} vs ${} | 值一律 `#{}` 防注入；`${}` 仅限表名 / 列名等结构位置 |
| XML vs 注解 | 简单注解，复杂 XML |
| selectKey BEFORE 生成 vs AFTER 回查 | 应用能先生成（uuid / 雪花）用 BEFORE；库自增用 AFTER 回查回填 |
| 自增 vs UUID vs 雪花 | 单机自增最快；UUID 无序占空间；雪花兼得唯一、有序、可定位（时间戳+机器号+序列号） |
| 物理分页 vs 逻辑分页 | 以后用物理分页；逻辑分页一次查全表，深分页还会使索引下推失效 |
| 一级缓存 vs 二级缓存 | 一级 SqlSession 级默认开；二级 namespace 级默认关、易脏读，生产用 redis |
| selectKey vs useGeneratedKeys | MySQL 自增优先 useGeneratedKeys 一行搞定；应用发号（uuid/雪花）才用 BEFORE |

速查入口：[[MyBatis-知识-BASE#参数传递四形态速查|参数四形态]] · [[MyBatis-知识-BASE#动态 SQL 标签速查|动态 SQL 标签]] · [[MyBatis-知识-BASE#selectKey 主键回填属性速查|selectKey]] · [[MyBatis-知识-BASE#比较视角：selectKey BEFORE 生成 vs AFTER 回查|selectKey 两式]] · [[MyBatis-知识-BASE#比较视角：主键回填三方式|回填三方式]] · [[MyBatis-知识-BASE#resultMap 关联映射元素速查|关联映射元素]] · [[MyBatis-知识-BASE#MyBatis 异常速查表|异常速查]] · [[MyBatis-知识-BASE#三层职责与业务层经验速查|三层职责]] · [[MyBatis-知识-BASE#MybatisUtil 单例与 ThreadLocal 速查|MybatisUtil]] · [[MyBatis-知识-BASE#MyBatis 工具类写法演进对比|工具类演进]] · [[SQL数据库知识-BASE#比较视角：分布式 ID 方案|分布式 ID]] · [[SQL数据库知识-BASE#比较视角：物理分页 vs 逻辑分页|分页方案]] · [[MyBatis-知识-BASE#比较视角：一级缓存 vs 二级缓存|缓存层级]]
