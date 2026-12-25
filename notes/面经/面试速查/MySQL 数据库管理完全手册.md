---
tags:
  - 复习
  - 速查
  - sql
aliases:
---
> **文档说明**  
> 本手册基于以下原始资料整合重编：  
> - `mysqld --help --verbose` 输出（8.0.46，Windows）  
> - `SHOW VARIABLES` 运行时快照（8.0.46，Windows）  
> - 客户端 `mysql.exe` 选项手册  
> - 客户端交互命令手册  
> - 全生命周期运维图谱  
> 
> **目的**：消除重复，形成一份系统、完整、层次分明的 MySQL DBA 培训参考书。  
> **标注**：所有参数默认值均取自 `mysqld --help --verbose`（编译时默认），运行时实际值可通过 `SHOW VARIABLES` 查看。

---

## 第一章：服务端配置（mysqld）

### 1.1 Windows 服务管理（NT 专用）

| 选项 | 说明 |
|------|------|
| `--install` | 安装默认 Windows 服务（自动启动） |
| `--install-manual` | 安装默认服务（手动启动） |
| `--install service_name` | 安装指定名称的服务 |
| `--remove` | 移除默认服务 |
| `--console` | 将错误输出打印到屏幕（不隐藏控制台窗口） |
| `--standalone` | 以独立程序方式运行（非服务模式） |

---

### 1.2 基础路径与网络

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--basedir` | `C:\Program Files\MySQL\MySQL Server 8.0\` | 安装根目录 |
| `--datadir` | `C:\Program Files\MySQL\MySQL Server 8.0\data\` | 数据文件存放目录（Windows 实际可能在 ProgramData，见下） |
| `--port` | 3306 | 主服务监听端口 |
| `--bind-address` | `*`（所有地址） | 监听 IP（支持多个） |
| `--socket` | `MySQL`（Windows 命名管道名） | 本地 socket/管道名称 |
| `--pid-file` | `主机名.pid` | 进程 ID 文件 |
| `--tmpdir` | 系统临时目录 | 临时文件路径（可设置多个，轮询使用） |
| `--character-set-server` | `utf8mb4` | 默认字符集 |
| `--collation-server` | `utf8mb4_0900_ai_ci` | 默认排序规则 |
| `--lc-messages` | `en_US` | 错误消息语言 |
| `--admin-port` | 33062 | **8.0 新增**，独立管理连接端口（需启用 `create_admin_listener_thread`） |

> **运行时验证**：  
> `SHOW VARIABLES LIKE 'datadir';` 等可查看实际生效值。  
> Windows 上 `datadir` 默认常为 `C:\ProgramData\MySQL\...`，与 `--help` 显示不同。

---

### 1.3 连接与线程管理

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--max-connections` | 151 | 最大并发客户端连接数 |
| `--thread-cache-size` | 9 | 线程缓存大小（减少创建/销毁开销） |
| `--wait-timeout` | 28800（8h） | 非交互连接空闲超时（秒） |
| `--interactive-timeout` | 28800 | 交互式连接（如 mysql 客户端）空闲超时 |
| `--connect-timeout` | 10 | 握手阶段等待连接包的超时（秒） |
| `--max-connect-errors` | 100 | 同一主机中断连接次数超过此值则被屏蔽 |
| `--back-log` | 151 | 短时间内大量连接请求的排队队列大小 |
| `--thread-stack` | 1,048,576（1MB） | 每个线程的栈大小 |
| `--net-buffer-length` | 16,384 | 网络通信缓冲区大小 |
| `--max-allowed-packet` | 67,108,864（64MB） | 最大网络包大小（影响大字段传输） |
| `--host-cache-size` | 279 | 主机名缓存大小 |

> **动态调整**：`max_connections` 等可在线 `SET GLOBAL`，但需结合 `open_files_limit`。  
> **监控**：`SHOW STATUS LIKE 'Threads_connected';` 查看当前连接数。

---

### 1.4 存储引擎核心参数

#### 1.4.1 InnoDB（默认引擎）

##### （1）内存与缓存（性能核心）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-buffer-pool-size` | 134,217,728（128MB） | **最重要**，缓存数据和索引页 |
| `--innodb-buffer-pool-instances` | 1（自动增至 8 若 >1GB） | BP 分区数，减少锁争用 |
| `--innodb-buffer-pool-chunk-size` | 128MB | 动态 resize 的最小操作单元 |
| `--innodb-buffer-pool-dump-at-shutdown` | ON | 关闭时导出热页信息，加速预热 |
| `--innodb-buffer-pool-load-at-startup` | ON | 启动时加载预热文件 |
| `--innodb-buffer-pool-dump-pct` | 25 | 导出时只取最热 25% 页面 |
| `--innodb-log-buffer-size` | 16MB | 重做日志缓冲区 |
| `--innodb-sort-buffer-size` | 1MB | DDL 建索引时的排序缓冲区 |
| `--innodb-ddl-buffer-size` | 1MB | DDL 操作缓冲区（8.0.30+） |

> **调优**：生产环境建议 BP 设为物理内存的 60%~80%。使用 `SHOW ENGINE INNODB STATUS\G` 查看命中率。

##### （2）事务日志与刷盘策略（ACID）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-flush-log-at-trx-commit` | 1 | 0=每秒写/刷，1=每次提交写+刷（最安全），2=每次提交写，每秒刷 |
| `--sync-binlog` | 1 | 每次事务提交同步刷 binlog（双 1 配置之二） |
| `--innodb-flush-method` | Windows: `unbuffered` | 数据刷盘方式（Linux 可设 `O_DIRECT`） |
| `--innodb-flush-neighbors` | 0 | 刷脏页时是否刷相邻页（SSD 建议 0） |
| `--innodb-flush-sync` | ON | Checkpoint 时允许超过 `io_capacity` 的 I/O 突发 |
| `--innodb-redo-log-capacity` | 100MB | **8.0.30+** 重做日志总容量上限（替代旧 `innodb_log_file_size`） |
| `--innodb-log-files-in-group` | 2 | 重做日志文件个数（8.0.30 起自动管理） |
| `--innodb-log-checksums` | ON | 重做日志块校验和 |
| `--innodb-log-writer-threads` | ON | 独立日志写入线程（8.0 引入，提升并发） |

##### （3）I/O 线程与并发控制

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-read-io-threads` | 4 | 后台读 I/O 线程数 |
| `--innodb-write-io-threads` | 4 | 后台写 I/O 线程数 |
| `--innodb-io-capacity` | 200 | 后台 I/O 吞吐量上限（影响刷脏页速率） |
| `--innodb-io-capacity-max` | 2000 | `io_capacity` 可膨胀的上限 |
| `--innodb-page-cleaners` | 1 | 脏页刷盘线程数（建议与 BP 实例数一致） |
| `--innodb-purge-threads` | 4 | Undo 清理线程数 |
| `--innodb-thread-concurrency` | 0（无限） | 并发执行的最大线程数，设限可减少上下文切换 |
| `--innodb-commit-concurrency` | 0（无限制） | 同时提交的事务数 |
| `--innodb-concurrency-tickets` | 5000 | 线程进入 InnoDB 后无需重新检查并发的“票数” |
| `--innodb-lock-wait-timeout` | 50（秒） | 锁等待超时 |
| `--innodb-deadlock-detect` | ON | 是否启用死锁检测（OFF 时依赖超时回滚） |
| `--innodb-autoinc-lock-mode` | 2 | 自增锁模式（2=交错模式，最高并发） |
| `--innodb-rollback-on-timeout` | OFF | 超时回滚时是否回滚整个事务（OFF 只回滚单条语句） |

##### （4）双写缓冲与校验（数据完整性）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-doublewrite` | ON | 双写缓冲区（防止页半写） |
| `--innodb-doublewrite-files` | 2 | 双写文件数量 |
| `--innodb-doublewrite-pages` | 4 | 每线程双写页数 |
| `--innodb-doublewrite-batch-size` | 0（自动） | 批量写入页数 |
| `--innodb-checksum-algorithm` | `crc32` | 页校验算法（硬件加速） |
| `--innodb-log-checksums` | ON | 重做日志块校验和 |

##### （5）其他重要 InnoDB 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-file-per-table` | ON | 每张表独立 `.ibd` 文件 |
| `--innodb-page-size` | 16KB | 页大小（不可动态更改） |
| `--innodb-default-row-format` | `dynamic` | 默认行格式（DYNAMIC 支持大字段页外存储） |
| `--innodb-strict-mode` | ON | 建表时严格检查行格式等选项 |
| `--innodb-old-blocks-pct` | 37 | LRU 链表中 old 子链表占比 |
| `--innodb-old-blocks-time` | 1000（ms） | 首次访问后至少经过多少毫秒才移入 new 区 |
| `--innodb-adaptive-hash-index` | ON | 自适应哈希索引（加速等值查询） |
| `--innodb-adaptive-hash-index-parts` | 8 | AHI 分区数（减少锁争用） |
| `--innodb-change-buffering` | `all` | 变更缓冲（all/none/inserts/deletes/purges） |
| `--innodb-change-buffer-max-size` | 25 | 变更缓冲占 BP 的百分比 |
| `--innodb-stats-persistent` | ON | 统计信息持久化到磁盘 |
| `--innodb-stats-auto-recalc` | ON | 表变更超过 10% 时自动重算统计信息 |
| `--innodb-undo-log-truncate` | ON | 自动截断过大的 Undo 表空间 |
| `--innodb-max-undo-log-size` | 1GB | Undo 表空间大小上限 |

> **运行时查看**：`SHOW ENGINE INNODB STATUS\G` 可查看锁等待、事务、I/O 等实时状态。

#### 1.4.2 MyISAM（非事务引擎）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--key-buffer-size` | 8MB | MyISAM 索引缓存 |
| `--myisam-sort-buffer-size` | 8MB | 重建索引时的排序缓冲区 |
| `--myisam-recover-options` | `OFF` | 恢复模式（BACKUP/FORCE/QUICK） |

---

### 1.5 二进制日志与复制

#### 1.5.1 二进制日志（Binlog）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--log-bin` | `binlog`（前缀） | 开启二进制日志（生产强制） |
| `--server-id` | 1 | 服务器唯一 ID（复制环境必须唯一） |
| `--binlog-format` | `ROW` | 日志格式（推荐 ROW） |
| `--binlog-row-image` | `FULL` | 行日志记录列范围（`MINIMAL` 可减日志量） |
| `--binlog-row-metadata` | `MINIMAL` | 行事件元数据量（8.0 新增） |
| `--binlog-checksum` | `CRC32` | 日志事件校验算法 |
| `--binlog-cache-size` | 32KB | 事务缓存大小（每个事务） |
| `--binlog-stmt-cache-size` | 32KB | 非事务语句缓存 |
| `--max-binlog-size` | 1GB | 单个二进制日志文件最大尺寸 |
| `--binlog-expire-logs-seconds` | 2,592,000（30天） | 自动清理延迟（秒） |
| `--binlog-expire-logs-auto-purge` | ON | 允许自动清理 |
| `--binlog-error-action` | `ABORT_SERVER` | 写 binlog 出错时杀死服务器（8.0 默认） |
| `--gtid-mode` | `OFF` | GTID 模式 |
| `--enforce-gtid-consistency` | `OFF` | 强制 GTID 一致性 |

#### 1.5.2 复制（Replication）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--relay-log` | `主机名-relay-bin` | 中继日志前缀 |
| `--relay-log-purge` | ON | 自动清理已应用的中继日志 |
| `--log-replica-updates` | ON | 复制线程是否写入本机 binlog（级联复制用） |
| `--replica-parallel-workers` | 4 | 并行复制工作线程数 |
| `--replica-parallel-type` | `LOGICAL_CLOCK` | 并行类型（DATABASE/LOGICAL_CLOCK） |
| `--replica-preserve-commit-order` | ON | 从库提交顺序与主库保持一致 |
| `--master-info-repository` | `TABLE` | 源信息存储（TABLE 优于 FILE） |
| `--relay-log-info-repository` | `TABLE` | Relay log 进度存储方式 |
| `--replica-skip-errors` | （空） | 忽略指定错误号（慎用） |
| `--replicate-do-db` / `--replicate-ignore-db` | 无 | 复制过滤（数据库级别） |

> **运行时验证**：`SHOW REPLICA STATUS\G` 查看复制状态；`SHOW BINARY LOGS;` 查看 binlog 文件列表。

---

### 1.6 安全与认证

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--default-authentication-plugin` | `caching_sha2_password` | 8.0 默认插件（SHA-256） |
| `--skip-grant-tables` | OFF | 启动时不加载权限表（危险，仅紧急恢复） |
| `--skip-networking` | OFF | 禁用 TCP/IP（仅本地 socket） |
| `--skip-name-resolve` | OFF | 不解析客户端主机名（减少 DNS） |
| `--bind-address` | `*` | 建议安全加固时指定具体 IP |
| `--require-secure-transport` | OFF | 是否强制安全传输（SSL/Unix Socket） |
| `--ssl` 系列 | 自动生成证书 | `ssl_ca`，`ssl_cert`，`ssl_key` 可自定义 |
| `--tls-version` | `TLSv1.2,TLSv1.3` | 允许的 TLS 版本 |
| `--password-history` | 0 | 密码历史记录数（防重复使用） |
| `--password-reuse-interval` | 0 | 密码重用最小天数 |
| `--default-password-lifetime` | 0 | 密码默认有效期（天） |
| `--sql-mode` | `ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION` | 严格模式 |
| `--sql-require-primary-key` | FALSE | 强制所有表必须有主键 |
| `--local-infile` | FALSE | 是否允许客户端 `LOAD DATA LOCAL` |
| `--secure-file-priv` | `NULL`（禁止） | 限制 `LOAD DATA` 和 `SELECT ... INTO OUTFILE` 的目录 |
| `--read-only` | FALSE | 全局只读（超级用户和复制线程除外） |
| `--super-read-only` | FALSE | 比 read_only 更严格，超级用户也无法写入 |
| `--offline-mode` | FALSE | 启动后进入离线模式（仅允许管理连接） |

---

### 1.7 查询优化与执行

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--optimizer-switch` | 复杂字符串 | 优化器特性开关（如 `hash_join=on`, `index_merge=on`） |
| `--join-buffer-size` | 256KB | 全连接（无索引）时的缓冲区 |
| `--sort-buffer-size` | 256KB | 排序操作缓冲区 |
| `--read-buffer-size` | 128KB | 顺序扫描表的缓冲区 |
| `--read-rnd-buffer-size` | 256KB | 排序后读取行的缓冲区 |
| `--bulk-insert-buffer-size` | 8MB | MyISAM 批量插入缓存树大小 |
| `--tmp-table-size` | 16MB | 内存临时表超过此值转为磁盘表 |
| `--max-heap-table-size` | 16MB | 用户创建的 MEMORY 表最大尺寸 |
| `--temptable-max-ram` | 1GB | TempTable 引擎累计可用 RAM |
| `--temptable-max-mmap` | 1GB | TempTable 可用 MMAP 映射内存 |
| `--internal-tmp-mem-storage-engine` | `TempTable` | 内存临时表存储引擎（优于 MEMORY） |
| `--eq-range-index-dive-limit` | 200 | 等值范围索引探测阈值（超限用统计信息） |
| `--range-optimizer-max-mem-size` | 8MB | 范围优化器最大内存 |
| `--optimizer-search-depth` | 62 | 优化器搜索深度 |
| `--max-execution-time` | 0（无限制） | SELECT 语句最大执行毫秒数（超时杀死） |
| `--cte-max-recursion-depth` | 1000 | 递归 CTE 最大迭代次数 |
| `--histogram-generation-max-mem-size` | 20MB | 生成直方图的最大内存 |

> **调优建议**：监控 `Created_tmp_disk_tables` 状态，若磁盘临时表比例过高，适当调大 `tmp_table_size` 或优化 SQL。

---

### 1.8 日志与监控

#### 1.8.1 错误日志

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--log-error` | `stderr`（控制台） | 错误日志文件路径 |
| `--log-error-verbosity` | 1（仅错误） | 2=含警告，3=含信息 |
| `--log-error-services` | `log_filter_internal;log_sink_internal` | 8.0 可插拔日志服务 |
| `--log-error-suppression-list` | （空） | 抑制指定错误码 |
| `--log-timestamps` | `UTC` | 日志时间戳时区（UTC/SYSTEM） |

#### 1.8.2 慢查询日志

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--slow-query-log` | OFF | 是否开启慢查询日志 |
| `--long-query-time` | 10（秒） | 慢查询阈值 |
| `--slow-query-log-file` | `主机名-slow.log` | 慢查询日志文件 |
| `--log-queries-not-using-indexes` | OFF | 记录未使用索引的查询（到慢日志） |
| `--log-slow-admin-statements` | OFF | 记录慢管理语句（OPTIMIZE, ANALYZE 等） |
| `--log-slow-replica-statements` | OFF | 记录复制线程的慢语句 |
| `--log-throttle-queries-not-using-indexes` | 0 | 每分钟最多记录 N 条“无索引”查询 |
| `--min-examined-row-limit` | 0 | 扫描行数低于此值不记入慢日志 |

#### 1.8.3 通用查询日志

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--general-log` | OFF | 是否开启通用查询日志（生产慎用） |
| `--general-log-file` | `主机名.log` | 通用日志文件 |
| `--log-output` | `FILE` | 日志输出目标（FILE/TABLE/NONE） |

#### 1.8.4 Performance Schema

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--performance-schema` | ON | 启用 Performance Schema（8.0 默认） |
| `--performance-schema-consumer-*` | 部分 ON | 控制各类事件消费者（statements, transactions 等） |
| `--performance-schema-max-*` | 自动调整 | 限制各类实例数量 |
| `--performance-schema-digests-size` | 10000 | SQL Digest 最大条数 |
| `--performance-schema-events-statements-history-long-size` | 10000 | 全局语句历史最大行数 |
| `--performance-schema-max-sql-text-length` | 1024 | 存储的 SQL 文本最大长度 |
| `--performance-schema-show-processlist` | OFF | 是否用 PS 替代 `SHOW PROCESSLIST` |

#### 1.8.5 InnoDB 专用监控

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--innodb-status-file` | OFF | 是否生成 `innodb_status.<pid>` 文件 |
| `--innodb-print-all-deadlocks` | OFF | 将所有死锁信息记录到错误日志（建议 ON） |

> **运行时查询**：`SELECT * FROM performance_schema.error_log;` 可 SQL 查询错误日志；`sys.statement_analysis` 视图快速定位 TOP 慢查询。

---

### 1.9 临时表与内存管理（补充）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--tmp-table-size` | 16MB | 内存临时表上限（已列于 1.7） |
| `--max-heap-table-size` | 16MB | 用户 MEMORY 表上限 |
| `--temptable-max-ram` | 1GB | 同 1.7 |
| `--temptable-use-mmap` | ON | TempTable 是否使用 mmap |
| `--table-open-cache` | 4000 | 表缓存实例总数 |
| `--table-open-cache-instances` | 16 | 表缓存分区数 |
| `--table-definition-cache` | 2000 | 表定义缓存数量 |
| `--schema-definition-cache` | 256 | 模式定义缓存数 |
| `--stored-program-cache` | 256 | 存储程序缓存（每连接） |
| `--innodb-open-files` | 4000 | InnoDB 可同时打开的最大文件数 |
| `--open-files-limit` | 自动（取决于 OS） | OS 允许 MySQL 打开的最大文件数 |

---

### 1.10 其他重要杂项

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--lower-case-table-names` | Windows:1，Linux:0 | 表名大小写敏感 |
| `--autocommit` | ON | 是否自动提交（建议应用层按需设置） |
| `--transaction-isolation` | `REPEATABLE-READ` | 默认事务隔离级别 |
| `--event-scheduler` | ON | 事件调度器（是否启用） |
| `--upgrade` | `AUTO` | 启动时自动升级数据字典 |
| `--mysqlx-port` | 33060 | X Protocol 端口（Document Store） |
| `--mysqlx-max-connections` | 100 | X Protocol 最大连接数 |
| `--group-concat-max-len` | 1024 | `GROUP_CONCAT()` 结果最大长度 |
| `--information-schema-stats-expiry` | 86400（24h） | I_S 统计信息缓存过期时间 |
| `--explicit-defaults-for-timestamp` | ON | TIMESTAMP 列显式处理（允许 NULL） |
| `--partial-revokes` | OFF | 是否支持部分撤销（8.0 新增，开启后不可降级） |
| `--activate-all-roles-on-login` | OFF | 登录时自动激活所有角色 |

---

### 1.11 运行时变量查看方法

```sql
-- 查看全局系统变量（当前生效值）
SHOW GLOBAL VARIABLES;

-- 模糊搜索
SHOW VARIABLES LIKE 'innodb_buffer_pool_size';

-- 从 Performance Schema 查看变量来源（8.0）
SELECT * FROM performance_schema.variables_info WHERE variable_name = 'tmp_table_size';

-- 查看状态变量（计数器）
SHOW GLOBAL STATUS;
```

---

## 第二章：客户端工具（mysql.exe）

### 2.1 连接与认证参数

| 选项 | 说明 | 默认/示例 |
|------|------|----------|
| `-h, --host` | 服务器主机名或 IP | 默认 localhost |
| `-P, --port` | 端口号 | 3306 |
| `-u, --user` | 登录用户名 | 当前系统用户 |
| `-p, --password` | 密码（省略则交互式输入） | 无 |
| `-S, --socket` | Unix/Linux socket 路径 | Windows 通常不适用 |
| `--protocol` | 连接协议（tcp, socket, pipe, memory） | 自动选择 |
| `--bind-address` | 绑定本地 IP（多网卡时） | 无 |
| `--pipe` / `-W` | Windows 命名管道连接 | 不使用 |
| `--shared-memory-base-name` | Windows 共享内存基名 | 无 |
| `--connect-timeout` | 连接超时秒数 | 0（不超时） |
| `--default-auth` | 指定认证插件 | 无 |
| `--enable-cleartext-plugin` | 启用明文认证插件 | FALSE |
| `--plugin-dir` | 客户端插件目录 | 无 |

#### SSL/TLS 安全选项

| 选项 | 说明 |
|------|------|
| `--ssl-mode` | PREFERRED, REQUIRED, VERIFY_CA, VERIFY_IDENTITY |
| `--ssl-ca` | CA 证书 PEM 文件 |
| `--ssl-cert` | 客户端证书 |
| `--ssl-key` | 客户端私钥 |
| `--ssl-crl` / `--ssl-crlpath` | 证书吊销列表 |
| `--tls-version` | 允许的 TLS 版本（TLSv1.2, TLSv1.3） |
| `--server-public-key-path` | 服务器公钥文件（RSA） |
| `--get-server-public-key` | 从服务器获取公钥 | FALSE |

#### 多因素认证（8.0 新特性）

| 选项 | 说明 |
|------|------|
| `--password1`, `--password2`, `--password3` | 第一/二/三因素密码 |
| `--fido-register-factor` | 指定需要注册的 FIDO 因素 |

---

### 2.2 执行模式与行为控制

| 选项 | 说明 | 默认 |
|------|------|------|
| `-e, --execute` | 执行一条 SQL 并立即退出 | 无 |
| `-f, --force` | 即使 SQL 出错也继续执行 | FALSE |
| `-q, --quick` | 不缓存结果，逐行打印 | FALSE |
| `-n, --unbuffered` | 每次查询后刷新缓冲区 | FALSE |
| `-w, --wait` | 连接断开时等待并重试 | FALSE |
| `--reconnect` | 自动重连 | TRUE |
| `--sigint-ignore` | 忽略 Ctrl+C 中断信号 | FALSE |
| `--init-command` | 连接时立即执行的 SQL 命令 | 无 |
| `--local-infile` | 允许 `LOAD DATA LOCAL INFILE` | FALSE |
| `--load-data-local-dir` | 限制 `LOAD DATA LOCAL` 可读目录 | 无 |
| `--binary-mode` | 关闭 `\0` 禁用和 `\r\n` 转换，处理 binlog | FALSE |
| `--connect-expired-password` | 通知服务器客户端支持过期密码沙盒模式 | FALSE |
| `--compress` | 使用压缩协议 | FALSE |
| `--compression-algorithms` | 压缩算法（zstd,zlib,uncompressed） | 无 |
| `--zstd-compression-level` | zstd 压缩级别（1~22） | 3 |

---

### 2.3 输出格式与显示

| 选项 | 说明 | 默认 |
|------|------|------|
| `-t, --table` | 以表格形式输出 | FALSE |
| `-E, --vertical` | 垂直输出（每字段一行） | FALSE |
| `--auto-vertical-output` | 自动切换垂直输出（宽于终端时） | FALSE |
| `-H, --html` | 输出为 HTML 表格 | FALSE |
| `-X, --xml` | 输出为 XML | FALSE |
| `-B, --batch` | 批量模式（禁用历史，制表符分隔） | FALSE |
| `-s, --silent` | 更安静（制表符分隔，可叠加） | FALSE |
| `-r, --raw` | 字段不转义（与 `--batch` 配合） | FALSE |
| `--column-names` | 结果包含列名 | TRUE |
| `-N, --skip-column-names` | 不显示列名 | FALSE |
| `--line-numbers` | 错误信息包含行号 | TRUE |
| `-L, --skip-line-numbers` | 不显示错误行号 | FALSE |
| `--binary-as-hex` | 二进制数据以十六进制打印 | 交互式终端 TRUE |
| `--column-type-info` | 显示列类型信息 | FALSE |
| `--show-warnings` | 每条语句后显示警告 | FALSE |
| `-v, --verbose` | 输出更多信息（可累加） | 可累加 |

---

### 2.4 交互式便捷功能

| 选项 | 说明 | 默认 |
|------|------|------|
| `--prompt` | 自定义提示符（如 `mysql>`） | `mysql>` |
| `--delimiter` | 默认语句分隔符 | `;` |
| `--auto-rehash` | 自动补全表/字段名 | TRUE |
| `-A, --no-auto-rehash` | 关闭自动补全 | FALSE |
| `-G, --named-commands` | 允许内部命令（如 `help`）出现在任意行 | FALSE（仅行首） |
| `-c, --comments` | 保留注释并发送给服务器 | FALSE（丢弃） |
| `-i, --ignore-spaces` | 忽略函数名后的空格 | FALSE |
| `-b, --no-beep` | 错误时关闭蜂鸣 | FALSE |
| `--histignore` | 冒号分隔的模式，过滤历史记录 | 无 |
| `-j, --syslog` | 将过滤后的交互命令记入系统日志 | FALSE |
| `--tee` | 将所有输出追加到文件（交互模式） | 禁用 |
| `--system-command` | 允许系统命令（如 `\!`） | TRUE |

---

### 2.5 安全与限制（防止误操作）

| 选项 | 说明 | 默认 |
|------|------|------|
| `-U, --safe-updates` 或 `--i-am-a-dummy` | 只允许带键（索引）的 UPDATE/DELETE | FALSE |
| `--select-limit` | `--safe-updates` 下 SELECT 自动加 LIMIT | 1000 |
| `--max-join-size` | `--safe-updates` 下 JOIN 最大行数 | 1,000,000 |
| `--max-allowed-packet` | 最大网络包大小（发送/接收） | 16M |
| `--net-buffer-length` | TCP/IP 和 socket 缓冲区大小 | 16,384 |
| `--one-database` / `-o` | 仅执行默认数据库相关的语句 | FALSE |

---

### 2.6 常用组合示例

| 目的 | 命令 |
|------|------|
| 本地连接 root 用户，交互式 | `mysql -u root -p` |
| 远程连接指定数据库，执行单条 SQL 后退出 | `mysql -h 192.168.1.100 -u admin -p -D mydb -e "SELECT * FROM users"` |
| 批量导入 SQL 文件（带错误继续） | `mysql -u root -p --force < dump.sql` |
| 导出查询结果为制表符分隔的文本 | `mysql -u root -p -B -e "SELECT * FROM t" > out.txt` |
| 启用安全模式，防止全表删除 | `mysql -U -u root -p` |
| 以 HTML 格式输出结果 | `mysql -H -e "SELECT * FROM t"` |
| 使用 SSL 强制加密连接 | `mysql --ssl-mode=REQUIRED -h securehost -u user -p` |

---

### 2.7 配置文件读取顺序（Windows）

启动时按以下顺序读取选项文件：  
1. `C:\WINDOWS\my.ini` / `my.cnf`  
2. `C:\my.ini` / `my.cnf`  
3. `C:\Program Files\MySQL\MySQL Server 8.0\my.ini` / `my.cnf`  

读取的组（group）：`[mysql]` 和 `[client]`  

**特殊启动选项**（作为第一个参数）：  
- `--print-defaults`：打印实际使用的参数  
- `--no-defaults`：不读取任何选项文件  
- `--defaults-file=#`：只读取指定文件  
- `--defaults-extra-file=#`：在全局文件之后额外读取  
- `--defaults-group-suffix=#`：读取 `[group+suffix]`  
- `--login-path=#`：从登录路径文件读取  

---

## 第三章：客户端交互命令（mysql> 内建命令）

### 3.1 帮助与退出

| 命令（简写/全称） | 说明 | 示例 |
| :--- | :--- | :--- |
| `\?` / `\h` / `help` | 显示客户端命令帮助列表 | `help` |
| `\q` / `exit` / `quit` | 退出 mysql 客户端 | `exit` |
| `\x` / `resetconnection` | 重置当前会话上下文（清除临时状态） | `resetconnection` |

> `help contents` 查看服务器端 SQL 语法帮助，`help` 显示客户端命令。

---

### 3.2 SQL 语句执行与输出格式

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\g` / `go` | 将当前输入的多行语句发送给服务器执行 | `SELECT * FROM t \g` |
| `\G` / `ego` | 垂直显示结果（每个字段一行，适合宽表） | `SELECT * FROM t \G` |
| `\c` / `clear` | 清除当前正在输入的语句（放弃执行） | 输入一半时按 `\c` 取消 |
| `\p` / `print` | 打印当前已输入的语句（尚未执行） | 调试长语句时使用 |
| `\s` / `status` | 获取当前连接状态（版本、数据库、字符集等） | `\s` |

---

### 3.3 连接与数据库切换

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\u` / `use` | 切换当前默认数据库 | `use testdb` |
| `\r` / `connect` | 重新连接服务器（可指定数据库和主机） | `\r mydb localhost` |
| `\C` / `charset` | 切换客户端字符集 | `charset utf8mb4` |

> `\r` 会重新认证，需输入密码。

---

### 3.4 文件与脚本操作

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\.` / `source` | 执行 SQL 脚本文件（批量导入） | `source /path/to/dump.sql` |
| `\T` / `tee` | 将后续所有输出**追加**到指定文件（会话日志） | `tee /tmp/output.log` |
| `\t` / `notee` | 停止将输出写入文件 | `notee` |

---

### 3.5 提示符与分隔符设置

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\R` / `prompt` | 修改提示符（支持转义，如 `\u` 用户名） | `prompt \u@\h> ` |
| `\d` / `delimiter` | 更改语句结束分隔符（默认为 `;`） | `delimiter //` |

---

### 3.6 警告与自动补全

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\W` / `warnings` | 开启警告显示 | `\W` |
| `\w` / `nowarning` | 关闭警告显示 | `\w` |
| `\#` / `rehash` | 手动重建自动补全哈希（若启动时用了 `--skip-auto-rehash`） | `rehash` |

---

### 3.7 系统与扩展功能

| 命令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `\!` / `system` | 执行操作系统命令 | `system ls -l` |
| `query_attributes` | 为下一条查询设置字符串参数（高级应用） | `query_attributes name1 value1` |
| `ssl_session_data_print` | 将当前 SSL 会话数据序列化输出 | `ssl_session_data_print` |

---

### 3.8 命令速查表（按符号索引）

| 简写 | 全称 | 功能 |
| :--- | :--- | :--- |
| `\?` | `help` | 显示帮助 |
| `\#` | `rehash` | 重建补全 |
| `\!` | `system` | 执行系统命令 |
| `\C` | `charset` | 切换字符集 |
| `\G` | `ego` | 垂直显示结果 |
| `\R` | `prompt` | 修改提示符 |
| `\T` | `tee` | 输出到文件 |
| `\W` | `warnings` | 显示警告 |
| `\c` | `clear` | 清除当前输入 |
| `\d` | `delimiter` | 设置分隔符 |
| `\g` | `go` | 执行语句 |
| `\h` | `help` | 显示帮助 |
| `\p` | `print` | 打印当前语句 |
| `\q` | `quit` | 退出 |
| `\r` | `connect` | 重新连接 |
| `\s` | `status` | 查看状态 |
| `\t` | `notee` | 停止输出到文件 |
| `\u` | `use` | 切换数据库 |
| `\w` | `nowarning` | 关闭警告 |
| `\x` | `resetconnection` | 重置会话 |

---

## 第四章：数据全生命周期运维实践指南

本章以数据生命周期六个阶段为线索，整合服务端配置、运行时检查和客户端操作，形成可落地的运维清单。每个阶段列出**关键参数**（引用第一章）、**核心监控命令**（引用第二、三章）和**最佳实践建议**。

---

### 4.1 定义阶段（Definition）
**目标**：规划物理存储、字符集、SQL 规范，为数据入驻打基础。

| 关键点 | 服务端配置（my.cnf） | 运行时验证（SQL） | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| 数据目录 | `--datadir` | `SHOW VARIABLES LIKE 'datadir';` | `\s`（状态中显示） | 使用独立挂载点（LVM/SSD） |
| 表空间 | `--innodb-file-per-table=ON` | `SELECT @@innodb_file_per_table;` | `SHOW CREATE TABLE t1\G` | 保持 ON，便于回收和迁移 |
| 字符集 | `--character-set-server=utf8mb4` | `SHOW VARIABLES LIKE 'character_set%';` | `\C utf8mb4` | 强制 utf8mb4，避免 emoji 乱码 |
| SQL 模式 | `--sql-mode=STRICT_TRANS_TABLES,...` | `SHOW VARIABLES LIKE 'sql_mode';` | `SET SESSION sql_mode='...';` | 启用严格模式，防止非法数据插入 |
| 主键强制 | `--sql-require-primary-key=OFF`（建议测试环境 ON） | `SELECT @@sql_require_primary_key;` | — | 生产若兼容旧表可保持 OFF，新建表强制主键 |

---

### 4.2 连接阶段（Connection）
**目标**：建立安全高效的网络链路，控制并发。

| 关键点 | 服务端配置 | 运行时验证 | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| 监听地址 | `--bind-address=内网IP` | `SHOW VARIABLES LIKE 'bind_address';` | `\s` 查看连接主机 | 禁止 0.0.0.0 暴露公网 |
| 端口 | `--port=3306` | `SHOW VARIABLES LIKE 'port';` | `mysql -P3307 -h...` | 生产可改，但客户端需指定 |
| 最大连接数 | `--max-connections=500` | `SHOW STATUS LIKE 'Threads_connected';` | `SHOW PROCESSLIST;` | 设为峰值 1.5~2 倍，监控连接数 |
| 线程缓存 | `--thread-cache-size=100` | `SHOW STATUS LIKE 'Threads_cached';` | — | 设为 max_connections/10 左右 |
| 超时 | `--wait-timeout=28800` | `SHOW VARIABLES LIKE 'wait_timeout';` | `SET SESSION wait_timeout=3600;` | 连接池需设置小于池检测周期 |
| SSL | `--ssl=ON` 及证书 | `SHOW STATUS LIKE 'Ssl_cipher';` | `mysql --ssl-mode=REQUIRED` | 生产启用 SSL，使用 CA 签发证书 |
| 认证插件 | `--default-authentication-plugin=caching_sha2_password` | `SHOW VARIABLES LIKE 'default_authentication_plugin';` | — | 8.0 默认，老客户端需兼容 `mysql_native_password` |

---

### 4.3 处理阶段（Processing）
**目标**：优化查询执行，充分利用内存，减少 I/O。

| 关键点 | 服务端配置 | 运行时验证 | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| InnoDB BP | `--innodb-buffer-pool-size=物理内存60%~80%` | `SHOW ENGINE INNODB STATUS\G` 查看命中率 | `SHOW ENGINE INNODB STATUS\G` | 监控命中率，调整大小 |
| 排序缓冲区 | `--sort-buffer-size=1M` | `SHOW STATUS LIKE 'Created_tmp_disk_tables';` | `EXPLAIN SELECT...` | 监控磁盘临时表比例，调大或优化 SQL |
| 连接缓冲区 | `--join-buffer-size=1M` | 同上 | `EXPLAIN` | 调大可加速无索引 JOIN，但按会话设置 |
| 优化器特性 | `--optimizer-switch=hash_join=on` | `SHOW VARIABLES LIKE 'optimizer_switch';` | `SET SESSION optimizer_switch='...';` | 8.0 默认哈希连接，若无索引则大有帮助 |
| 查询超时 | `--max-execution-time=5000`（毫秒） | `SHOW VARIABLES LIKE 'max_execution_time';` | `SET SESSION max_execution_time=3000;` | 防止异常慢查询拖垮整体 |
| 临时表引擎 | `--internal-tmp-mem-storage-engine=TempTable` | `SHOW VARIABLES LIKE 'internal_tmp_mem_storage_engine';` | — | 8.0 默认，优于 MEMORY |

---

### 4.4 保护阶段（Protection）
**目标**：确保事务持久性、数据恢复和复制一致性。

| 关键点 | 服务端配置 | 运行时验证 | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| 双 1 设置 | `innodb_flush_log_at_trx_commit=1` <br> `sync_binlog=1` | `SHOW VARIABLES LIKE 'innodb_flush_log_at_trx_commit';` <br> `SHOW VARIABLES LIKE 'sync_binlog';` | — | 金融/账务系统必须双 1；日志分析可容忍丢 1s 数据时调为 2 |
| Binlog 格式 | `--binlog-format=ROW` | `SHOW VARIABLES LIKE 'binlog_format';` | — | ROW 最安全，避免主从不一致 |
| GTID | `--gtid-mode=ON` <br> `--enforce-gtid-consistency=ON` | `SHOW VARIABLES LIKE 'gtid_mode';` | `SHOW REPLICA STATUS\G` 查看 GTID 集合 | 简化复制管理，切换需滚动升级 |
| 复制并行 | `--replica-parallel-workers=CPU核数` | `SHOW VARIABLES LIKE 'replica_parallel_workers';` | `START REPLICA; STOP REPLICA;` | 提升从库回放速度，`LOGICAL_CLOCK` 模式 |
| 中继日志 | `--relay-log-purge=ON` | `SHOW VARIABLES LIKE 'relay_log_purge';` | `PURGE RELAY LOGS;` | 自动清理，防止磁盘撑满 |

---

### 4.5 运维阶段（Operation）
**目标**：监控性能，捕获异常，及时响应。

| 关键点 | 服务端配置 | 运行时验证 | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| 慢查询日志 | `--slow-query-log=ON` <br> `--long-query-time=1` | `SHOW VARIABLES LIKE 'slow_query_log%';` | `SET GLOBAL slow_query_log=ON;` | 长期开启，配合 pt-query-digest 分析 |
| 错误日志 | `--log-error-verbosity=2` | `SELECT * FROM performance_schema.error_log;` | `\! tail -f /path/error.log` | 8.0 可直接 SQL 查询错误日志，无需文件权限 |
| Performance Schema | `--performance-schema=ON` | `SELECT * FROM sys.statement_analysis ORDER BY avg_latency DESC LIMIT 10;` | — | 利用 sys 视图快速定位 TOP 慢查询 |
| 死锁监控 | `--innodb-print-all-deadlocks=ON` | `SHOW ENGINE INNODB STATUS\G` 中 Latest detected deadlock | `SHOW ENGINE INNODB STATUS\G` | 开启后将所有死锁写入错误日志，便于复盘 |
| 锁监控 | — | `SELECT * FROM performance_schema.data_locks;` | `SHOW ENGINE INNODB STATUS\G` | 8.0 的 data_locks 表提供结构化锁信息 |

---

### 4.6 回收阶段（Retirement）
**目标**：安全清理过期数据，释放空间。

| 关键点 | 服务端配置 | 运行时验证 | 客户端命令 | 最佳实践 |
| :--- | :--- | :--- | :--- | :--- |
| Binlog 清理 | `--binlog-expire-logs-seconds=604800`（7天） | `SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';` <br> `SHOW BINARY LOGS;` | `PURGE BINARY LOGS BEFORE NOW() - INTERVAL 3 DAY;` | 保留至少 2 个全备周期，勿直接 rm |
| Undo 自动截断 | `--innodb-undo-log-truncate=ON` <br> `--innodb-max-undo-log-size=1G` | `SHOW VARIABLES LIKE 'innodb_undo%';` | — | 8.0 默认自动，无需人工介入 |
| 表碎片整理 | — | `SELECT TABLE_NAME, DATA_FREE FROM information_schema.TABLES;` | `OPTIMIZE TABLE db1.t1;` | 维护窗口操作，碎片率 >20% 时回收，会锁表并占额外空间 |
| 磁盘空间监控 | — | `SELECT @@datadir;` | `\! df -h` / `\! du -sh /var/lib/mysql` | 严禁操作系统直接 rm binlog 或 ibdata 文件，必须用 PURGE |

---

## 附录 A：运行时变量与默认值差异示例

以下摘录了实际运行环境（8.0.46，Windows）中与编译默认值差异较大的关键参数，供培训对照学习：

| 变量名 | 编译默认值 | 本实例运行时值 | 说明 |
|--------|-----------|--------------|------|
| `datadir` | `C:\Program Files\MySQL\...\data\` | `C:\ProgramData\MySQL\...\Data\` | Windows 实际数据目录位置 |
| `tmp_table_size` | 16,777,216 | 102,760,448 | 已调大，减少磁盘临时表 |
| `myisam_sort_buffer_size` | 8,388,608 | 196,083,712 | 大幅调大，加速 MyISAM 维护（若使用） |
| `innodb_io_capacity_max` | 4,294,967,295 | 2,000 | 设定了合理上限 |
| `innodb_thread_concurrency` | 0（无限） | 41 | 限定了并发，减少上下文切换 |
| `log_error_verbosity` | 1 | 2 | 增加了警告级别，便于诊断 |
| `slow_query_log` | OFF | ON | 已开启慢查询日志 |
| `max_connections` | 151 | 151 | 未调整（可依据负载调高） |

> 查询运行时所有变量：`SHOW VARIABLES;`，比较默认值可运行 `mysqld --verbose --help`。

---

## 附录 B：常见错误纠正（以用户报错为例）

**错误输入**（在 `mysql>` 中）：
```sql
mysql> --innodb-data-file-path
    -> ;
ERROR 1064 (42000): ...
```

**正确理解**：
- `--innodb-data-file-path` 是服务端启动参数，必须写在 `my.cnf` 或 `mysqld` 命令行中，**不是**客户端交互命令。
- 在 `mysql>` 中，`--` 是注释符，后面内容被忽略，加 `;` 变成空语句，故报语法错误。

**正确做法**：
| 目的 | 正确命令 |
| :--- | :--- |
| 查看当前系统表空间文件配置 | `SHOW VARIABLES LIKE 'innodb_data_file_path';` |
| 修改配置（需重启） | 编辑 `my.cnf`，设置 `innodb_data_file_path=ibdata1:12M:autoextend` |
| 查看物理文件 | `\! ls -lh /var/lib/mysql/ibdata1`（Linux）或 `\! dir ...\ibdata1`（Windows） |

---

> **结语**：本手册整合了 MySQL 服务端、客户端、交互命令及运维实践的全部核心知识，去除了重复内容，按逻辑层次重编。建议培训时按“服务端配置→客户端使用→交互命令→生命周期实战”的顺序推进，并配合实际环境动手操作。如有特定参数的深入解读需求，欢迎进一步探讨。
