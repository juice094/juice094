---
title: Mycat 1.6 Docker 集群实战：读写分离与分片配置全解
date: 2026-11-10
category: 专题
tags:
  - 专题
  - 微服务
  - sql
---
> 配套课堂整理稿 [2026-11-09 分库分表与Mycat 课堂笔记整理](<../../课堂笔记/2026-11-09 分库分表与Mycat 课堂笔记整理.md>)（概念与面试口径）与 [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块三（编排层）。
> 本文是**操作层**：把课堂概念落到一套真实跑通的 Docker 环境上——每个配置都经过 2026-11-10 端到端验证（应用 → Mycat → 分片落库 → 从库同步）。

## 面试入口：三个问题一张表

| 问题 | 一句话答案 |
|---|---|
| 读写分离怎么配？ | `dataHost` 里 `writeHost` 嵌 `readHost` + `balance="1"`，前提是**从库复制真的存在**（Mycat 不管同步，只管路由） |
| 分片怎么配？ | `schema.table` 绑 `rule` + `dataNode` 列表，`rule.xml` 定义分片函数（如 `mod-long` 按取模路由） |
| Mycat 1.6 最大谎言是什么？ | 它能让应用"以为"在连一个 MySQL——但伪版本只可能是 5.5/5.6/5.7（代码硬编码白名单），后端是 MySQL 8 时驱动选择极受限（见坑 4） |

## 一、架构拓扑与角色

```mermaid
flowchart LR
    App[Spring Boot 应用<br/>jdbc:mariadb://localhost:8066] -->|8066| M[Mycat 1.6.7.5 代理<br/>mycat_mycat-net]
    M -->|写 / mod=0 读| DB1[(mysql-db1:3306<br/>db1 · 宿主 3307)]
    M -->|写 / mod=1 读| DB2[(mysql-db2:3306<br/>db2 · 宿主 3308)]
    M -.->|balance=1 读流量| DB3[(mysql-db3:3306<br/>只读从库 · 宿主 3309)]
    DB1 -->|多源复制 channel 1| DB3
    DB2 -->|多源复制 channel 2| DB3
```

三个 MySQL 8.0 节点分工：**db1/db2 是数据节点**（各持一个物理库），**db3 是共享读库**——用 MySQL 多源复制同时从 db1、db2 拉 binlog，物理库名 db1/db2 在 db3 上同名共存（多源复制按 channel 隔离，不冲突）。Mycat 层面 `host1`/`host2` 两个 dataHost 的 `readHost` 都指向 db3。

## 二、环境清单与账密（本机实测）

| 入口 | 地址 | 账号 | 密码 | 说明 |
|---|---|---|---|---|
| Mycat SQL 入口 | `127.0.0.1:8066` | `root` | `123456` | 逻辑库 `testdb`，DML 全权限 |
| Mycat 只读用户 | `127.0.0.1:8066` | `user` | `user` | readOnly |
| Mycat 管理端口 | `127.0.0.1:9066` | `root` | `123456` | `show @@datanode` / `show @@backend` |
| 后端 db1 直连 | `127.0.0.1:3307` | `root` | `root123` | 验证分片落点 |
| 后端 db2 直连 | `127.0.0.1:3308` | `root` | `root123` | 验证分片落点 |
| 后端 db3 直连 | `127.0.0.1:3309` | `root` | `root123` | 验证复制/读流量 |
| Mycat→后端内部账号 | 容器网络 `mysql-db1/2/3:3306` | `mycat` | `123456` | schema.xml writeHost 配，`mysql_native_password` |

> ⚠️ 8066 前端账号由 `server.xml` 的 `<user>` 决定，与后端 MySQL 账号是**两套体系**。用 `mycat/123456` 连 8066 报 1045 不是配置错误，是账号体系搞混了（坑 3）。

## 三、配置四件套（逐行讲）

### 3.1 schema.xml —— 心脏：分片 + 读写分离

```xml
<schema name="testdb" checkSQLschema="true" sqlMaxLimit="100">
    <table name="student" primaryKey="id" dataNode="dn1,dn2" rule="auto-sharding-long" />
    <table name="school" type="GLOBAL" dataNode="dn1,dn2" />
    <table name="test_ddl" primaryKey="id" dataNode="dn1,dn2" rule="mod-long" />
</schema>

<dataNode name="dn1" dataHost="host1" database="db1" />
<dataNode name="dn2" dataHost="host2" database="db2" />

<dataHost name="host1" balance="1" writeType="0" switchType="1" slaveThreshold="100"
          dbType="mysql" dbDriver="native" maxCon="1000" minCon="10">
    <heartbeat>select user()</heartbeat>
    <writeHost host="hostM1" url="mysql-db1:3306" user="mycat" password="123456">
        <readHost host="hostS1" url="mysql-db3:3306" user="mycat" password="123456" />
    </writeHost>
</dataHost>
<!-- host2 同构：writeHost=mysql-db2, readHost=mysql-db3 -->
```

关键参数速查：

| 参数 | 取值 | 含义与课堂口径 |
|---|---|---|
| `checkSQLschema` | `true` | **必须 true**。false 时 `testdb.test_ddl` 限定名原样转发后端，而后端只有物理库 db1/db2 → 1049 Unknown database（坑 1 根因） |
| `balance` | `1` | 读流量路由到 readHost 参与读；`0`=不分离；`2`=写库读库都随机读；`3`=只读 readHost |
| `writeType` | `0` | 写全走 writeHost |
| `switchType` | `1` | 主挂自动切换（基于心跳）。⚠️ 1.6 自动切换长期 buggy，演示可以，生产别依赖 |
| `slaveThreshold` | `100` | 主从延迟阈值（毫秒），超了读回落主库（仅配合特定同步检测，实际作用有限） |
| `sqlMaxLimit` | `100` | 无 limit 的 SELECT 自动补 100，防全表拖垮代理 |

### 3.2 server.xml —— 前端账号 + 伪版本

```xml
<user name="root" defaultAccount="true">
    <property name="password">123456</property>
    <property name="schemas">testdb</property>
    <property name="defaultSchema">testdb</property>
</user>
<property name="fakeMySQLVersion">5.7.0</property>
```

- **伪版本白名单**：1.6.7.5 启动校验 `fakeMySQLVersion` 时取"第二个点前的串"比对**写死的 `{5.5, 5.6, 5.7}`**（反编译 `XMLServerLoader` 确认）。写 `8.0.20` 直接启动失败 `ConfigException: not valid`——**1.6 永远装不了 MySQL 8**（坑 4 的前提）。
- 逻辑库名**全小写** `testdb`：1.6 的 Druid 解析器对大小写敏感的老问题，大写 `TESTDB` 在部分 SQL 形态下会被转小写后匹配失败（坑 2）。

### 3.3 rule.xml —— 分片函数

```xml
<tableRule name="mod-long"><rule><columns>id</columns><algorithm>mod-long</algorithm></rule></tableRule>
<function name="mod-long" class="io.mycat.route.function.PartitionByMod">
    <property name="count">2</property>
</function>
```

`PartitionByMod`：`id % count` 得节点下标（0→dn1，1→dn2）。实测 22→db1，11/23/101/12456543→db2，取模为奇数的奇数 id 一律落 dn2。
另一常用规则 `auto-sharding-long`（`student` 表在用）= 按 id 范围划区（`autopartition-long.txt` 定义边界），范围不均必倾斜——课堂"哈希划区不等于均衡"的实体证据。

### 3.4 dnindex.properties —— 切换痕迹

仅存 `hostN=下标`（记录上次写节点位置供重启恢复），**不含 schema 名**，改逻辑库名时不用动它。

## 四、MySQL 8 侧：复制是 Mycat 的前提条件

Mycat 只管路由，**从库同步要自己搭**。本环境用 MySQL 8 原生多源复制（db3 上执行两次 `CHANGE REPLICATION SOURCE TO ... FOR CHANNEL 'db1'/'db2'`），要点：

1. **认证插件**：所有供 Mycat 使用的账号必须 `IDENTIFIED WITH mysql_native_password`——1.6 不认 `caching_sha2_password`；
2. **server-id 唯一** + 主库开 binlog（`log-bin` / `binlog_format=ROW`）；
3. 验证口径：`SHOW REPLICA STATUS\G` 双 channel 均 `Replica_IO_Running: Yes` / `Replica_SQL_Running: Yes`；
4. 容器网络里主机名用 compose 服务名（本环境 `mysql-db1` 等，docker network 别名自动存在）。

## 五、应用侧接入：驱动是唯一活路

```properties
spring.datasource.url=jdbc:mariadb://localhost:8066/testdb?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai
spring.datasource.username=root
spring.datasource.password=123456
spring.datasource.driver-class-name=org.mariadb.jdbc.Driver
```

```xml
<dependency>
    <groupId>org.mariadb.jdbc</groupId>
    <artifactId>mariadb-java-client</artifactId>
    <version>3.5.11</version>
    <scope>runtime</scope>
</dependency>
```

**为什么是 MariaDB 驱动**：见坑 4。官方 mysql-connector-j 8.x/9.x 与 mycat 1.6 结构性不兼容，只有 MariaDB 实现（无 query_cache 探测）能通，且是 2026 年仍在维护的版本。

## 六、端到端验证清单（五步）

```bash
# ① 代理通：逻辑库可见、限定名写入成功（checkSQLschema=true 生效标志）
mysql -h127.0.0.1 -P8066 -uroot -p123456 -e "insert into testdb.test_ddl(id,name) values(101,'x'); select * from testdb.test_ddl;"

# ② 分片落点：101%2=1 应只出现在 db2
mysql -h127.0.0.1 -P3308 -uroot -proot123 -e "select * from db2.test_ddl where id=101;"

# ③ 复制同步：db3 两个物理库都应查到
mysql -h127.0.0.1 -P3309 -uroot -proot123 -e "select * from db1.test_ddl where id=101; select * from db2.test_ddl where id=101;"

# ④ 读写分离：经 mycat 的 SELECT 若返回**小写**列名即走了 db3（db1 上是建表时的大写列名）——读流量实锤
# ⑤ 应用链路：curl http://localhost:8082/test/ceshi → {"insertedId":12456543,"status":"success"}
```

管理端口两条黄金命令：`show @@datanode`（节点存活/下标）、`show @@backend`（后端连接池状态）。

## ⚠️ 坑清单（本环境全部实测，按踩坑顺序）

1. **`checkSQLschema="false"` 是"Unknown database"的真根因**：`INSERT INTO testdb.test_ddl` 被原样转发后端，后端只有物理库 db1/db2 → ERROR 1049。改 `true`（Mycat 剥掉逻辑库前缀）后限定名写入成功。**先查这个，别先怀疑大小写**。
2. **逻辑库名用大写是 1.6 的隐患**（Druid 转小写匹配问题），统一改小写 `testdb` 一劳永逸：schema.xml / server.xml / 应用 jdbc url 三处一起改。
3. **8066 前端账号 ≠ 后端账号**：`server.xml` 里没定义的账号一律 1045。Mycat→后端账号只出现在 schema.xml，只该用在内部 url。
4. **query_cache_size 之争（本环境最大坑）**：mysql-connector-j 8.x/9.x 连接初始化时，只要服务器版本 <8.0.3 就发一条含 `@@query_cache_size` 的大 SELECT（`NativeSession.loadServerVariables()` 源码确认）；mycat 转发给 MySQL 8.0 后端 → ERROR 1193 → 连接初始化失败。而 1.6 的伪版本白名单只允许 5.5/5.6/5.7，**无解**——降级驱动也救不了（8.0 全系同行为）。唯一正解：换 MariaDB 驱动（无此探测）。
5. **Mycat2 不值得修**：`fudaoyuanicu/mycat2` 启动即 NPE（`AutoPartitionByLong.init` 空指针），项目实质停更，2026-11-10 已删除容器与镜像。Mycat 全家（1.6 停更 / 2.x 烂尾）都不该进新项目。
6. **自动切换别当真**：`switchType=1` 演示可以，1.6 的主从切换长期 buggy；且本架构 db3 是读单点——挂了读不会自动切走（readHost 无故障转移组）。
7. **演示代码的尾巴**：`test_ddl` 无主键，测试端点固定 id 每调一次攒一行重复数据。集群配置没问题，写业务表记得主键。

## 七、Mycat 之后：现代替代（2026 口径）

课堂交作业用 Mycat 1.6 够了，生产选型请绕开全家：**读写分离**用 ProxySQL / MySQL Router；**分片**用 Apache ShardingSphere（唯一活跃维护）；**高可用**用 InnoDB Cluster（MGR）。对比见 [Kafka 核心机制与消息队列](<Kafka 核心机制与消息队列.md>) §6.4 之外更完整的中间件分层口径可回 [2026-11-09 分库分表与Mycat 课堂笔记整理](<../../课堂笔记/2026-11-09 分库分表与Mycat 课堂笔记整理.md>) 第四章（proxy 层 vs client 层）。

## 回链

| 内容 | 去向 |
|---|---|
| 分库分表概念/面试口径/基因法/后遗症 | [2026-11-09 分库分表与Mycat 课堂笔记整理](<../../课堂笔记/2026-11-09 分库分表与Mycat 课堂笔记整理.md>) |
| 微服务编排层（分库分表在设计空间中的位置） | [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块三 |
| 主从复制 vs 读写分离概念表 | SQL数据库知识-BASE |
