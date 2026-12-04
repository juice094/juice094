---
title: Week-06 数据库 BasE
date: 2026-08-04
category: 笔记
tags:
  - 课程
  - sql
mastered:
---
> **整合说明**：本笔记融合了《数据库基本操作》《事务》《底层理论》及《Week-4 数据库基础》的全部核心内容，按 **“环境→SQL→索引→事务→底层调优→Java集成→架构扩展”** 七大模块重组。每个模块严格遵循 **知识点脑图→核心表/伪代码→代码示例→底层源码原理** 的闭环结构，便于对抗遗忘。
>
> **比较视角与核心表**已抽离到独立文件：[[SQL数据库知识-BASE]]，本文件通过 `![[...#章节]]` 嵌入引用，便于统一维护和背诵迭代。
---
## 模块总览（记忆路线）

| 模块 | 核心问题 | 必看图表/表 |
| :--- | :--- | :--- |
| 1. **环境与基础结构** | 怎么建库建表？选什么类型/引擎？ | InnoDB vs MyISAM 表、CHAR vs VARCHAR 表 |
| 2. **SQL 数据操作与复杂查询** | 怎么查/改/删/联查/聚合？ | SQL 执行顺序图、JOIN 类型表、DROP/TRUNCATE/DELETE 表 |
| 3. **索引机制与存储结构** | 为什么用 B+树？怎么设计索引？ | 索引体系与查询优化总表、索引设计空间 Canvas |
| 4. **事务管理与隔离级别** | 事务怎么保证 ACID？并发问题怎么解决？ | 事务与并发控制总表、隔离级别课堂实操速查 |
| 5. **底层原理与性能调优** | redo/undo/binlog 怎么配合？SQL 怎么执行？ | MySQL 架构图、事务与日志图、日志对比表 |
| 6. **Java 与 JDBC 交互** | Java 怎么连数据库？连接池怎么用？ | JDBC 生命周期图、连接池图 |
| 7. **数据库架构扩展** | 数据库怎么扩展？ | SQL vs NoSQL 表、主从复制 vs 读写分离表 |

---

## 模块一：环境与基础结构（Environment & DDL）

### 知识点脑图
- **数据库类型**  
  - 关系型（SQL）：MySQL, Oracle（强一致性，结构化，ACID）  
  - 非关系型（NoSQL）：Redis（键值），Mongo（文档），Cassandra（列族），Neo4j（图）  
- **MySQL 安装**（Linux apt / Windows Installer / macOS Homebrew）  
  - 安全配置：`mysql_secure_installation`  
  - 连接参数：Host, Port (3306), User, Password  
- **库操作**：`create database` / `use` / `drop`  
- **表操作**：`create table` / `alter` / `drop` / `rename`  
- **核心数据类型**  
  - 数值：`int`, `bigint`, `decimal`（精确金额）  
  - 字符串：`varchar(n)`, `text`, `char`  
  - 时间：`datetime`, `timestamp`（含时区）  
  - 其他：`json`, `boolean`（实际为`tinyint(1)`）  
- **约束**：`primary key`, `foreign key`, `not null`, `unique`, `default`, `auto_increment`
****
### 逻辑伪代码
```text
// 库生命周期
if not exists (database my_db) then create;
use my_db;

// 表生命周期
create table user (
    id int PK auto_increment,
    name varchar(50) not null,
    created_at datetime default current_timestamp
);
alter table user add column age int;
drop table if exists temp_table;
```

### 代码示例（SQL）
```sql
-- 1. 建库（指定字符集）
create database if not exists `shop` default charset=utf8mb4 collate=utf8mb4_unicode_ci;
use `shop`;
-- 2. 建表（含约束和注释）
create table `product` (
    `id` bigint(20) not null auto_increment comment '主键',
    `name` varchar(100) not null default '' comment '商品名',
    `price` decimal(10,2) not null default 0.00 comment '价格',
    `stock` int(11) not null default 0 comment '库存',
    `status` tinyint(4) default 1 comment '1上架 0下架',
    `create_time` datetime default current_timestamp,
    primary key (`id`),
    key `idx_name` (`name`)
) engine=InnoDB default charset=utf8mb4 comment='商品表';
-- 3. 常见表操作
alter table `product` add column `category_id` int;
rename table `product` to `tb_product`;
```

### 底层源码原理（InnoDB 行格式）
- MySQL 5.7+ 默认行格式为 `DYNAMIC`，数据页（Page）默认 16KB，通过 **B+树** 组织。  
- 变长字段（如 `varchar`）若溢出（单行长度超过页内可用空间），会存储 **768 字节前缀 + 20 字节指针** 指向溢出页（Off-Page），即 **行溢出机制**。  
- `char` 与 `varchar` 区别：  
  - `char(n)` 定长，不足补空格，适合固定长度（如性别、状态）。  
  - `varchar(n)` 变长，额外 1~2 字节记录长度，节省空间。

### ![[SQL数据库知识-BASE#比较视角：InnoDB vs MyISAM]]
###  ![[SQL数据库知识-BASE#比较视角：CHAR vs VARCHAR]]

#### ![[SQL数据库知识-BASE#比较视角：DATETIME vs TIMESTAMP]]
#### ![[SQL数据库知识-BASE#比较视角：NULL vs 空字符串 '']]
#### ![[SQL数据库知识-BASE#数据库范式速查]]
#### ![[SQL数据库知识-BASE#数据库设计军规：多对多关系表]]
## 模块二：SQL 数据操作与复杂查询（DML & DQL）
#### ![[SQL数据库知识-BASE#SQL 语句分类]]

### 知识点脑图
- **DML（增删改）**  
  - `insert`（支持批量插入）  
  - `update`（注意 `where`，否则全表更新）  
  - `delete`（建议逻辑删除：`update status=0`）  
- **DQL 执行顺序（极重要）**  
  `from` → `where` → `group by` → `having` → `select` → `order by` → `limit`  
- **条件过滤**：比较运算符（`=`, `<>`, `>`, `<`）、逻辑运算符（`and`, `or`, `not`）、`in`, `between`, `like`, `is null`  
- **多表联查**  
  - `inner join`（交集）  
  - `left join`（左全）  
  - `right join`（右全）  
- **去重与集合**  
  - `distinct`：去重  
  - `union` / `union all`：合并结果集（去重 / 不去重）  
- **聚合函数**：`count`, `sum`, `avg`, `max`, `min`，常配合 `group by`  
  - `count(*)` 统计行，`count(列)` 统计非 null，`count(distinct 列)` 统计唯一值  
- **子查询**  
  - `where` 子查询（标量/列）  
  - `from` 子查询（派生表）  
- **分页**：`limit offset, count`  
- **数值格式化**：`round`（数值）、`format`（字符串）  
- **执行计划**：`explain` / `desc` 看优化器怎么走

### 逻辑伪代码（查询解析流程）
```text
FETCH data from table(s)
FILTER records where condition
AGGREGATE records by group_key having agg_condition
PROJECT selected columns
SORT records by order_key
limit offset, count;
```

### 代码示例（SQL）
```sql
-- 1. 基础增删改
insert into product (name, price) values ('手机', 2999.00), ('电脑', 5999.00);
update product set price = 3999.00 where id = 1;
delete from product where status = 0;  -- 建议改为 update status=0
-- 2. 多表联查 + 聚合 + 分页（查询每个分类下的平均价格，取均价>100的前2条）
select 
    c.name as category_name,
    count(p.id) as cnt,
    avg(p.price) as avg_price
from category c
left join product p on c.id = p.category_id
where p.status = 1            -- 过滤
group by c.id                 -- 分组
having avg(p.price) > 100     -- 分组后过滤
order by avg_price desc       -- 排序
limit 0, 2;                   -- 分页

-- 3. 子查询：查出比平均价格高的商品
select name, price from product 
where price > (select avg(price) from product);
-- 4. 去重与集合操作
select distinct university from user_profile;              -- 去重
select university from user_profile
union                                                      -- 去重合并
select university from school_info;
select university from user_profile
union all                                                  -- 保留重复，性能更好

-- 5. drop / truncate / delete 对比
drop table product;                  -- 删除表结构和数据（DDL，不可回滚）
truncate table product;              -- 清空表中所有数据（DDL，快，不可回滚）
delete from product where id = 1;    -- 按条件删除行（DML，可回滚）
select university from school_info;

-- 5. count 与 null / distinct
select count(*) from user_profile;                        -- 统计所有行
select count(gender) from user_profile;                   -- 统计 gender 非 null 行
select count(distinct university) from user_profile;      -- 统计不同学校数

-- 6. 数值格式化
select round(avg(gpa), 1) from user_profile;              -- 四舍五入，返回数值
select format(avg(gpa), 1) from user_profile;             -- 格式化，返回字符串

-- 7. 执行计划入门
explain select * from user_profile where university = '复旦大学';
-- 关注 type（all/索引级别）、key（使用索引）、rows（扫描行数）、Extra
```

#### ![[SQL数据库知识-BASE#比较视角：HAVING vs WHERE]]

#### ![[SQL数据库知识-BASE#比较视角：count(*) vs count(1) vs count(列)]]

#### ![[SQL数据库知识-BASE#比较视角：DROP vs TRUNCATE vs DELETE]]
#### JOIN 类型韦恩记忆图

![[Week06-JOIN 类型.canvas]]

#### ![[SQL数据库知识-BASE#JOIN 类型]]

#### SQL 执行顺序口诀

```text
from → where → group by → having → select → order by → limit
```

> **口诀**：先找表（from），再过滤（where），分组（group）后筛选（having），然后选列（select），排序（order by），最后分页（limit）。

#### SQL 执行顺序流程图

![[Week06-SQL 执行顺序.canvas]]

> **看图记忆**：箭头方向就是 MySQL 真正执行的顺序；`select` 别名在 `order by` 中才能用，因为 `order by` 比 `select` 后执行。
#### ![[SQL数据库知识-BASE#SQL 条件过滤与运算符总表]]

```sql
-- and / or 混合时注意括号
select * from product
where (category_id = 1 or category_id = 2)
  and price > 100;
-- in 等价于多个 or
select * from user_profile where university in ('复旦大学', '浙江大学');
-- between 包含边界
select * from user_profile where gpa between 3.0 and 3.8;
-- like：% 任意多个字符，_ 单个字符
select * from user_profile where university like '%大学';
-- null 判断不能用 =
select * from user_profile where phone is null;
```

#### 排序与分页

```sql
-- 单字段升序（默认 asc）
select * from user_profile order by gpa;
-- 多字段：先按 gpa 降序，gpa 相同再按 age 升序
select * from user_profile order by gpa desc, age asc;
-- 取前 10 条
select * from user_profile order by gpa desc limit 10;
-- 从第 20 条开始取 10 条（页码 3，每页 10 条）
select * from user_profile order by gpa desc limit 20, 10;
```

#### 派生列与算术运算

```sql
select
    year, month,
    west, south,
    west + south as south_plus_west,      -- 同行列间运算
    (west + south) / 2 as avg_west_south  -- 派生列
from us_housing_units;
```

### 底层源码原理（MRR & join 优化）
- **Multi-Range read (MRR)**：多表联查时，优化器选择 **小表驱动大表**（Nested Loop join）。  
- MRR 优化：先通过辅助索引查出主键 ID，排序后再回表（将随机 I/O 转为顺序 I/O），大幅提升 `left join` 性能。  
- 可通过 `explain` 查看执行计划，关注 `type`（`ref`/`range`/`all`）和 `Extra`（是否 `Using index`/`Using MRR`）。

---

## 模块三：索引设计空间（index）

索引不是“越多越好”的附属物，而是按**唯一性**、**存储方式**、**列数**、**查询模式** 四个维度做出的设计选择。不同维度组合决定了索引是聚簇还是非聚簇、是否需要回表、是否能覆盖查询。

#### ![[SQL数据库知识-BASE#索引体系与查询优化总表]]

> 总表已覆盖：索引分类、B+树原理、聚簇/非聚簇/覆盖索引、失效场景、EXPLAIN 字段、索引下推。

#### ![[Week06-索引设计空间.canvas]]

> 看图记忆：索引方案—— 是否唯一 / 是否聚簇 / 单列-多列 / 查等值-范围-排序-全文

- **聚簇索引（Clustered）**：InnoDB 中主键即聚簇索引，叶子节点存储**整行数据**。
- **非聚簇索引（Secondary）**：叶子节点存储**主键值**，查询时需**回表**。
- **覆盖索引**：查询字段均在索引中，无需回表（`Using index`）。

### 逻辑伪代码（查找流程）
```text
// 等值查询 select * from user where name='Jack';
if (name 为非聚簇索引) {
    search_B_plus_tree(name) -> 得到 primary_key (id);
    search_B_plus_tree(id) -> 得到整行数据;  // 回表
}
// 若为覆盖索引（select id, name from user where name='Jack'）则无需回表。
```

### 代码示例（SQL）
```sql
-- 1. 创建索引
create index idx_name on user(name);
create unique index uk_phone on user(phone);
alter table user add index idx_age_name (age, name);  -- 组合索引

-- 2. 查看执行计划，判断是否命中索引
explain select * from user where age = 20 and name = 'Tom';
-- type=ref, key=idx_age_name 代表命中

-- 3. 强制/忽略索引（人为干预）
select * from product force index(idx_price) where price > 100;
select * from product ignore index(idx_name) where name = 'phone';
```

### 底层源码原理（B+树与回表）
- **B+树特性**  
  - 非叶子节点只存键值（不存数据）→ 阶数更大、树高更低（通常 2~4 层）。  
  - 叶子节点使用 **双向链表** 连接，支持高效范围查询。  
  - 所有数据都集中在叶子节点，查询路径长度一致。
- **回表代价**：`select *` 命中非聚簇索引需回表；若查询字段已在索引中（覆盖索引），则 **无需回表**，直接返回。  
- **组合索引最左前缀原则**：`(a,b,c)` 查询条件必须包含 `a` 才能走索引；跳过 `b` 则 `c` 失效。  
- **索引下推（ICP）**：MySQL 5.6+ 在引擎层利用索引过滤，减少回表次数。

### 索引失效与优化实践

```sql
-- 添加唯一索引（失败示例：存在重复值）
alter table employees add unique myfirst(first_name);
-- ERROR 1062 (23000): Duplicate entry 'Kwangho' for key 'employees.myfirst'

-- 组合唯一索引（需整体不重复）
alter table dept_emp add unique mydept(emp_no, dept_no);
```

#### 索引下推实例

```sql
-- 组合索引 (first_name, last_name)
alter table employees add index mysecond(first_name, last_name);

-- 走索引下推：first_name 走索引，last_name 在索引层过滤，减少回表
explain select * from employees
where first_name='Matt' and last_name like '%Zhang%' \G;
-- Extra: Using index condition

-- 不走索引：or 导致整体失效
explain select * from employees
where first_name='Matt' or last_name like 'Penn%' \G;
-- type: all
```

#### ![[SQL数据库知识-BASE#7. 索引下推（ICP）机制]]

#### 索引合并优化

当 `where` 子句包含多个 `or` 连接的不同索引条件，MySQL 可能使用 **Index Merge**（`index_merge`）：

```sql
select * from tbl_name where key1 = 10 or key2 = 20;
-- explain 中 type = index_merge，Extra = Using union(key1,key2)
```

限制：仅单表、非全文索引、优化器成本估算后选择使用。

> **口诀**：等值最稳，范围看量，左模糊死，右模糊活；OR 要小心，UNION 更稳；运算转换都失效，回表太多想覆盖。

---

## 模块四：事务设计空间（Transaction）

事务设计由**一致性目标**、**隔离级别**、**并发问题**、**实现机制** 四个维度共同决定。隔离级别越高，并发性能越低；ACID 中的原子性、持久性、隔离性分别由 undo log、redo log、MVCC+锁 保证，一致性则是最终目标。

#### ![[SQL数据库知识-BASE#事务与并发控制总表]]

> 总表已覆盖：ACID 实现、隔离级别矩阵、并发问题、锁体系、S/X 锁、当前读/快照读、乐观锁/悲观锁、MVCC 隐藏字段、ReadView、RR 下幻读解决。

#### ![[Week06-事务设计空间.canvas]]
> 看图记忆：事务是“目标 → 隔离级别 → 并发问题 → 实现机制”四层设计。日常选型重点是 RC 与 RR：RC 每次读生成新 readView，RR 事务内复用 readView。

#### 隔离级别课堂实操速查（手写笔记 2026-08-27 整理）

#### ![[SQL数据库知识-BASE#隔离级别课堂实操速查]]

#### 悲观锁与乐观锁示例

```sql
-- 悲观锁示例
select stock from product where id = 1 for update;
update product set stock = stock - 1 where id = 1;

-- 乐观锁示例
update product set stock = stock - 1, version = version + 1
where id = 1 and version = 5;
-- 返回影响行数为 0 表示冲突，需要重试
```

#### 表级锁实操示例（手写笔记 2026-08-27）

```sql
-- 会话 A：对 tb_user 加写锁
lock table tb_user write;

-- 会话 A：加锁后仍可读写
select * from tb_user;
delete from tb_user;        -- 当前会话可以删除

-- 会话 B：另一个窗口执行 select * from tb_user; -- 被阻塞

-- 会话 A：释放锁后，会话 B 才能继续
unlock tables;
```

##### 现象解释

#### ![[SQL数据库知识-BASE#表级锁实操现象解释]]

#### 表级锁的升级规则（手写笔记 2026-08-27 补充）

`lock table` 同一时刻只能对一个表加一种锁，**新加锁会自动释放旧锁**（不是同时持有多把锁）。

```sql
-- 先加读锁
lock table tb_user read;

-- 再加写锁：MySQL 会先释放读锁，再申请写锁
lock table tb_user write;

-- 释放锁
unlock tables;
```

> **注意**：
> - 不支持 `lock table a read, b write` 这类一次性多表异质加锁（课堂测试不可行）。
> - `unlock tables` 释放当前会话持有的所有表锁。

#### 共享锁 vs 排他锁示例

```sql
-- 共享锁示例
select * from tb_user where id = 10 lock in share mode;

-- 排他锁示例（行级）
select * from tb_user where id = 10 for update;
```

### 逻辑伪代码（事务生命周期）
```text
begin / start transaction;
    EXECUTE SQL (DML);
    if (成功) then commit;   // 持久化
    else rollback;           // 撤销
end;
```

### 代码示例（SQL + Java）
```sql
-- SQL 方式
start transaction;
update account set balance = balance - 100 where id = 1;
update account set balance = balance + 100 where id = 2;
commit;  -- 或 rollback;
```
```java
// Java JDBC 方式（详见模块六）
conn.setAutoCommit(false);
try {
    // executeupdate...
    conn.commit();
} catch (SQLException e) {
    conn.rollback();
} finally { conn.setAutoCommit(true); }
```

### 底层源码原理（MVCC 与 readView）

#### 可见性判断逻辑

```text
if (version.trx_id == creator_trx_id) -> 可见（自己改的）
else if (version.trx_id < min_trx_id) -> 可见（已提交事务）
else if (version.trx_id >= max_trx_id) -> 不可见（未来事务）
else if (version.trx_id in m_ids) -> 不可见（活跃未提交）
else -> 可见（已提交）

若不可见，则沿 DB_ROLL_PTR 找上一版本，重复判断。
```

#### readView 可见性判断流程图

![[assets/canvas/Week06-ReadView 可见性.canvas]]

> **看图记忆**：先比最小边界，再比最大边界，中间看是否在活跃列表；不可见就沿 undo 链回退。

#### RC vs RR 的 readView 差异

#### ![[SQL数据库知识-BASE#10. RC vs RR 的 ReadView 差异]]

#### ![[SQL数据库知识-BASE#11. RR 下幻读解决]]

#### 间隙锁（Gap Lock）课堂示例

```sql
-- 会话 A：RR 下执行范围更新
start transaction;
update tb_user set pwd = '444444' where id > 7 and id < 15;
-- 此时 (7,15) 区间的间隙被锁住

-- 会话 B：尝试在该间隙插入新行
insert into tb_user (id, account, pwd) values (13, 'liguo', '999999');
-- 被阻塞，直到会话 A 提交或回滚
```

> **注意**：间隙锁只在 RR 隔离级别下生效，且只存在于非唯一索引或范围查询场景；唯一索引等值查询且命中记录时不会触发间隙锁。

> **面试一句话**：MVCC 靠隐藏字段 + undo log + readView 实现快照读；RR 下快照读避免幻读，当前读靠 Next-Key Lock（行锁+间隙锁）阻止范围插入。

---

## 模块五：底层原理与性能调优（Underlying & Tuning）

### 知识点脑图
- **三大日志**  
  - **Undo Log**（逻辑日志）：记录旧值，用于回滚和 MVCC，事务提交后由 purge 线程清理。  
  - **Redo Log**（物理日志）：记录新值，WAL 机制，保证持久性和崩溃恢复（循环写入 `ib_logfile*`）。  
  - **Binlog**（Server 层逻辑日志）：追加写入，用于主从复制和 PITR（时间点恢复）。  
- **两阶段提交（2PC）**：保证 redo log 和 binlog 一致性  
  1. `prepare`：写 redo log，状态为 prepare  
  2. 写 binlog  
  3. `commit`：将 redo log 状态改为 commit  
- **WAL（预写日志）**：事务提交时先写 redo log（顺序 I/O），数据页延迟刷盘（随机 I/O），提升性能。  
- **Buffer Pool**：内存中缓存数据页，改进 LRU 淘汰（防止表扫描污染）。  
- **慢查询定位**：开启 `slow_query_log`，用 `mysqldumpslow` 分析。  
- **索引优化策略**  
  - 覆盖索引（减少回表）  
  - 避免隐式类型转换  
  - 避免 `%` 开头的 LIKE  
  - 关联字段类型一致  
  - 组合索引遵循最左前缀  

### 图解式记忆框架

以下图解把 MySQL InnoDB 的底层原理转成可视化锚点，复习时先看图再回忆细节。

#### 1. MySQL 整体架构

![[Week06-MySQL 架构.canvas]]

#### 2. 存储结构：从逻辑到物理

![[Week06-存储结构层级.canvas]]

#### ![[SQL数据库知识-BASE#存储结构层级]]

#### 3. SQL select 执行流程

![[Week06-select 执行时序.canvas]]

#### 4. 事务与日志

![[Week06-事务与日志.canvas]]

#### ![[SQL数据库知识-BASE#日志三兄弟]]

#### ![[SQL数据库知识-BASE#两阶段提交（2PC）机制]]

#### 5. MVCC 快照读原理

![[Week06-MVCC 快照读.canvas]]
 #### 6. Buffer Pool 内存管理![[Week06-Buffer Pool.canvas]]

#### 7. 常见 SQL 性能瓶颈根因定位

#### ![[SQL数据库知识-BASE#常见 SQL 性能瓶颈根因定位]]

#### 8. 核心术语一句话解释

#### ![[SQL数据库知识-BASE#核心术语一句话解释]]

### 逻辑伪代码（SQL 执行流程）
```text
Client -> Connection Pool -> SQL interface -> Parser (词法/语法树) 
-> Optimizer (成本估算，选择索引) -> Executor (调用存储引擎API)
-> Storage Engine (读/写 Buffer Pool, Redo Log, Undo Log) -> 返回结果
```

### 代码示例（调优操作）
```sql
-- 1. 慢查询配置
show variables like 'slow_query_log%';
set global slow_query_log = on;
set global long_query_time = 1;  -- 超过1秒记录

-- 2. 查看索引基数（Cardinality），判断是否走索引
show index from product;

-- 3. 强制索引 / 忽略索引
select * from product force index(idx_price) where price > 100;
select * from product ignore index(idx_name) where name = 'phone';
```

### 底层源码原理（WAL & Change Buffer）
- **Redo Log 循环写入**：`write pos` 和 `checkpoint` 环形机制。事务提交时，先写 redo log（prepare），再写 binlog，最后 commit（两阶段提交）。  
- **Change Buffer**（原 insert Buffer）：对非唯一辅助索引的插入/更新，不立即写数据页，先缓存，后续 Merge，减少随机 I/O。  
- **刷盘策略**：`innodb_flush_log_at_trx_commit`  
  - `1`：每次提交刷盘（最安全）  
  - `2`：写入 OS cache，每秒刷盘（可能丢 1s 数据）  
  - `0`：每秒刷一次（性能最好，可能丢 1s 数据）  
- **Buffer Pool 调整**：`innodb_buffer_pool_size` 设为物理内存 60%~80%，多实例减少锁争用。

---

## 模块六：Java 与 JDBC 交互（Java integration）

### 知识点脑图
- **核心步骤**  
  1. 注册驱动（`Class.forName`，JDBC 4.0 后自动注册）  
  2. 获取连接（`DriverManager.getConnection(url, user, password)`）  
  3. 预编译语句（`PreparedStatement`，防 SQL 注入）  
  4. 执行查询/更新（`executeQuery()` / `executeupdate()`）  
  5. 处理结果（`Resultset`）  
  6. 关闭资源（`try-with-resources` 自动关闭）  
- **事务控制**：`conn.setAutoCommit(false)` + `commit()` / `rollback()`  
- **批量操作**：`addBatch()` + `executeBatch()`，开启 `rewriteBatchedStatements=true` 可合并为多行插入，性能提升数十倍。

### 逻辑伪代码（标准 JDBC 流程）
```text
LOAD JDBC Driver;
OPEN Connection (url, user, password);
PREPARE SQL (占位符 ?);
set parameters;
EXECUTE query -> RETURN Resultset;
ITERATE Resultset -> MAP to POJO;
CLOSE (Resultset, Statement, Connection); // 逆序关闭
```

### 代码示例（Java 完整 CRUD + 事务）
```java
public class JdbcDemo {
    private static final String URL = "jdbc:mysql://localhost:3306/shop?useSSL=false&rewriteBatchedStatements=true";
    private static final String USER = "root";
    private static final String PWD = "123456";
    // 1. 查询
    public List<Product> queryProducts(double minPrice) {
        String sql = "select id, name, price from product where price > ?";
        try (Connection conn = DriverManager.getConnection(URL, USER, PWD);
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setDouble(1, minPrice);
            try (Resultset rs = ps.executeQuery()) {
                List<Product> list = new ArrayList<>();
                while (rs.next()) {
                    Product p = new Product();
                    p.setId(rs.getLong("id"));
                    p.setName(rs.getString("name"));
                    p.setPrice(rs.getDouble("price"));
                    list.add(p);
                }
                return list;
            }
        } catch (SQLException e) {
            e.printStackTrace();
            return null;
        }
    }
    // 2. 事务操作（转账）
    public void transferMoney(int fromId, int toId, double amount) {
        String sql1 = "update account set balance = balance - ? where id = ?";
        String sql2 = "update account set balance = balance + ? where id = ?";
        try (Connection conn = DriverManager.getConnection(URL, USER, PWD)) {
            conn.setAutoCommit(false);
            try (PreparedStatement ps1 = conn.prepareStatement(sql1);
                 PreparedStatement ps2 = conn.prepareStatement(sql2)) {
                ps1.setDouble(1, amount);
                ps1.setint(2, fromId);
                ps1.executeupdate();
                ps2.setDouble(1, amount);
                ps2.setint(2, toId);
                ps2.executeupdate();
                conn.commit();
            } catch (SQLException e) {
                conn.rollback();
                e.printStackTrace();
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}
```

#### 操练项目完整代码

完整 JDBC/MyBatis 操练代码见：[[Week-06 JDBC-MyBatis 操练代码]]

### 底层源码原理（PreparedStatement 预编译 & 批处理）
- 当 `useServerPrepStmts=true` 时，驱动发送 `COM_STMT_PREPARE`，服务端生成 `stmt->sql` 并缓存。  
- **防 SQL 注入**：参数通过 `COM_STMT_EXECUTE` 单独发送，与 SQL 结构分离，编译阶段不会将参数当作指令执行。  
- **批处理优化**：`rewriteBatchedStatements=true` 时，`executeBatch()` 将多条 `insert` 合并为一条 `insert into ... values (...),(...)`，减少网络往返，性能大幅提升。

#### JDBC 生命周期时序图

![[Week06-JDBC 生命周期.canvas]]

> **看图记忆**：驱动 → 建连 → 预编译 → 填参 → 执行 → 处理 → 关闭；`PreparedStatement` 把参数和 SQL 结构分离，防止注入。

### 数据库连接池（扩展）

直接使用 `DriverManager.getConnection()` 的问题是：**每次请求都新建物理连接**，背后是 TCP 三次握手 + DB 认证 + 资源分配，通常耗时 50~200ms，而真正执行 SQL 可能只需 1ms。高并发下还会瞬间打满数据库 `max_connections`。

连接池的核心思想：**启动时创建固定数量的物理连接并复用**，业务代码只“借”连接、“还”连接，而不是真正开关物理通道。

#### ![[SQL数据库知识-BASE#连接池对比]]

#### 常见实现

- **HikariCP**：Spring Boot 2.x+ 默认，轻量、性能最高。
- **Druid**：阿里开源，功能丰富，带 SQL 监控、防注入。
- **DBCP / C3P0**：较老，逐渐被淘汰。

#### ![[SQL数据库知识-BASE#比较视角：HikariCP vs Druid]]

#### HikariCP 配置示例

```xml
<bean id="datasource" class="com.zaxxer.hikari.HikariDatasource">
    <property name="driverClassName" value="com.mysql.cj.jdbc.Driver"/>
    <property name="jdbcUrl" value="jdbc:mysql://127.0.0.1:3306/test"/>
    <property name="username" value="root"/>
    <property name="password" value="root"/>
    <property name="idleTimeout" value="60000"/>
    <property name="maximumPoolSize" value="20"/>
    <property name="minimumIdle" value="10"/>
</bean>
```

#### ![[SQL数据库知识-BASE#连接池带来的新问题]]

> **口诀**：连接池把“建连”变“借还”，Hikari 快、Druid 全；泄露靠超时，死连接靠心跳，容量靠核最。

#### 连接池借还时序图

![[Week06-连接池.canvas]]

> **看图记忆**：启动时一次性建连，之后每次请求只借还引用；真正开关物理连接由池管理。

---

## 模块七：数据库架构扩展（面试拔高）

### SQL vs NoSQL

#### ![[SQL数据库知识-BASE#比较视角：SQL vs NoSQL]]

### 主从复制 vs 读写分离

#### ![[SQL数据库知识-BASE#比较视角：主从复制 vs 读写分离]]

```text
应用层
  ├─ 写请求 → 主库（Master）
  │            ↓ binlog 同步
  └─ 读请求 → 从库（Slave1 / Slave2）
```

### Binlog 格式

#### ![[SQL数据库知识-BASE#比较视角：Binlog ROW vs STATEMENT]]

### 主从复制模式

#### ![[SQL数据库知识-BASE#比较视角：异步 vs 半同步复制]]

#### ![[SQL数据库知识-BASE#比较视角：垂直分库 vs 水平分库]]

---

## 模块化记忆口诀（便于回忆全貌）

1. **环境库表**（DDL）—— 建库建表定类型  
2. **SQL 查询**（DML+DQL）—— 联查聚合加排序  
3. **索引结构**（B+树）—— 聚簇回表覆盖优  
4. **事务隔离**（ACID+MVCC）—— 隔离级别防并发  
5. **底层调优**（日志+执行计划）—— WAL 日志调参数  
6. **Java 落地**（JDBC + 连接池）—— 预编译事务批处理，连接池借还替开关  
7. **架构扩展**（SQL/NoSQL、主从、读写分离）—— 高并发与高可用思路  

按此顺序复习，每个模块闭环（理论→伪代码→实操→源码），可有效对抗遗忘。建议配合实际数据库操作和 Java 编码练习，加深理解。

---

## 考前速查：数据库 BASE

#### ![[SQL数据库知识-BASE#考前速查主表]]

### ![[SQL数据库知识-BASE#高频比较视角面试题速查]]

> **考前口诀**：建库建表定类型，联查聚合加排序；聚簇回表覆盖优，隔离级别防并发；WAL 日志调参数，预编译批处理连接池。

---

## 补充：课堂 MySQL 实操速查

### 连接与库操作

```bash
mysql -u root -p
# 输入密码
```

```sql
show databases;
create database db_test;
use db_test;
show tables;
drop database db_test;
```

### 表操作

```sql
-- 建表
create table tb_user(
    id int,
    user_name varchar(32)
);

-- 查看表结构
desc tb_user;

-- 插入
insert into tb_user(id, user_name) values (1, 'alice'), (2, 'bob');

-- 查询
select * from tb_user;
select device_id, age from user_profile order by age desc;
select device_id, gpa, age from user_profile order by gpa desc, age desc;
```

### 备份与恢复

```bash
# 导出
mysqldump -u root -p db_test -r C:\Users\22414\dev\projects\docs\assets\network\db_test.sql

# 恢复
mysql -u root -p
create database db_test;
use db_test;
source C:\Users\22414\dev\projects\docs\assets\network\db_test.sql;
```

### 课堂易错点

- `char(n)` 定长，`varchar(n)` 变长；实际开发更常用 `varchar`。
- 字符串常量必须加引号，否则 MySQL 会当成列名。
- `insert` 时数字字符串可自动类型推导，但非数字字符串插入整型列会报错。
- MySQL 没有 `ILIKE`，默认 `like` 在 `utf8mb4_unicode_ci` 下不区分大小写。
- 字符串拼接用 `concat('a', 'b')`，不能用 `+`。
- 标识符（表名/列名含关键字或空格）用反引号 `` ` `` 包裹，如 `` `order` ``。
- 提取日期用 `year(date)` / `month(date)`，而非直接写 `year` / `month` 列名。

### Gray 2026-08-24 问答索引

| 主题 | 入口 |
| :--- | :--- |
| CAP 定理 | [[2026-08-24 问答主题索引\|Q10 CAP]] |
| CMS 收集器 | [[2026-08-24 问答主题索引\|Q16 CMS]] |
| 分代收集算法 | [[2026-08-24 问答主题索引\|Q17 分代收集]] |

### 关联专题复习

| 主题 | 入口 |
| :--- | :--- |
| 子查询导致索引失效及优化方法 | [[子查询导致索引失效及优化方法]] |
| 后端开发长期主义（工程能力透镜） | [[后端开发长期主义：从课程笔记到工程能力]] |

---

## JDBC 前置知识衔接表

> 当前课程进入 JDBC，本表把 Week-06 的 SQL 知识与 JDBC 编程所需的前置概念对齐，便于在写 JDBC 代码时快速对应。

### Java 类型与 SQL 类型映射

#### ![[SQL数据库知识-BASE#Java 类型与 SQL 类型映射]]

### JDBC 执行步骤与 SQL 知识对应

#### ![[SQL数据库知识-BASE#JDBC 执行步骤与 SQL 知识对应]]

> **衔接口诀**：驱动加载连数据库，PreparedStatement 防注入；查询 ResultSet 更新行数，事务提交回滚要记住；用完连接归还池，Java 代码把 SQL 护。