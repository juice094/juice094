---
title: "Redis 命令速查"
date: 2026-10-29
tags:
  - 专题
  - 微服务
source: AI 会话整理稿（2026-10-29）
---
Redis 命令本身不区分大小写。本文统一命令名和选项的小写习惯写法；`OK`、`PONG`、`QUEUED` 这类实际返回值保留原样。

---

### 🔑 键（key）管理

| 命令 | 说明 |
|---|---|
| `del key [key ...]` | 删除一个或多个键 |
| `exists key [key ...]` | 检查键是否存在 |
| `expire key seconds` | 设置键的过期时间（秒） |
| `pexpire key milliseconds` | 设置键的过期时间（毫秒） |
| `expireat key timestamp` | 以 UNIX 时间戳设置过期时间（秒） |
| `ttl key` / `pttl key` | 查看剩余生存时间（秒 / 毫秒） |
| `persist key` | 移除过期时间，使键持久化 |
| `type key` | 返回键所存储值的类型 |
| `keys pattern` | 查找匹配模式的键（生产环境慎用） |
| `scan cursor [match pattern] [count count]` | 迭代数据库中的键，替代 `keys` |
| `rename key newkey` / `renamenx key newkey` | 重命名键（`renamenx` 仅在 newkey 不存在时生效） |
| `randomkey` | 随机返回一个键 |
| `dump key` | 序列化键的值 |
| `move key db` | 将键移动到指定数据库 |

键命令语法基础：`command key_name`，例如 `set runoobkey redis`、`del runoobkey`。

---

### 📝 字符串（string）

| 命令 | 说明 |
|---|---|
| `set key value` / `get key` | 设置 / 获取值 |
| `mset key value [key value ...]` / `mget key1 [key2 ...]` | 批量设置 / 获取 |
| `setnx key value` | 仅当键不存在时设置（用于分布式锁等场景） |
| `setex key seconds value` / `psetex key milliseconds value` | 设置值并同时设置过期时间 |
| `getset key value` | 设置新值并返回旧值 |
| `append key value` | 在值末尾追加内容 |
| `strlen key` | 返回值的长度 |
| `getrange key start end` / `setrange key offset value` | 获取 / 覆写子字符串 |
| `incr key` / `decr key` | 原子性自增 1 / 自减 1 |
| `incrby key increment` / `decrby key decrement` | 按指定整数增减 |
| `incrbyfloat key increment` | 按浮点数增减 |
| `setbit key offset value` / `getbit key offset` | 位级设置 / 获取 |

字符串命令语法：`command key_name`，例如 `set runoobkey redis`、`get runoobkey`。

---

### 🗂️ 哈希（hash）

| 命令 | 说明 |
|---|---|
| `hset key field value` / `hget key field` | 设置 / 获取单个字段 |
| `hmset key field1 value1 [field2 value2 ...]` / `hmget key field1 [field2 ...]` | 批量设置 / 获取字段 |
| `hgetall key` | 获取所有字段和值 |
| `hdel key field1 [field2 ...]` | 删除一个或多个字段 |
| `hexists key field` | 判断字段是否存在 |
| `hkeys key` / `hvals key` / `hlen key` | 获取所有字段 / 所有值 / 字段数量 |
| `hincrby key field increment` / `hincrbyfloat key field increment` | 对字段值进行整数 / 浮点数增量 |
| `hsetnx key field value` | 仅当字段不存在时设置 |
| `hscan key cursor [match pattern] [count count]` | 迭代 hash 中的键值对 |

hash 命令示例：`hmset runoobkey name "redis tutorial" ...`、`hgetall runoobkey`。

---

### 📋 列表（list）

| 命令 | 说明 |
|---|---|
| `lpush key value1 [value2 ...]` / `rpush key value1 [value2 ...]` | 从左侧 / 右侧插入元素 |
| `lpushx key value` / `rpushx key value` | 仅当列表已存在时插入 |
| `lpop key` / `rpop key` | 从左侧 / 右侧弹出元素 |
| `blpop key1 [key2 ...] timeout` / `brpop ... timeout` | 阻塞式弹出（队列消费常用） |
| `llen key` | 列表长度 |
| `lrange key start stop` | 获取指定索引范围的元素 |
| `lindex key index` / `lset key index value` | 按索引获取 / 设置元素 |
| `linsert key before\|after pivot value` | 在指定元素前 / 后插入 |
| `lrem key count value` | 移除指定值 |
| `ltrim key start stop` | 修剪列表，仅保留指定区间 |
| `rpoplpush source destination` / `brpoplpush ... timeout` | 原子性地将元素从源列表右侧弹出并推入目标列表左侧 |

list 命令示例：`lpush runoobkey redis`、`lrange runoobkey 0 10`。

---

### 🎯 集合（set）

| 命令 | 说明 |
|---|---|
| `sadd key member1 [member2 ...]` / `srem key member1 [member2 ...]` | 添加 / 移除成员 |
| `smembers key` | 返回所有成员 |
| `scard key` | 成员数量 |
| `sismember key member` | 判断成员是否存在 |
| `spop key` / `srandmember key [count]` | 随机弹出 / 随机返回成员 |
| `sdiff key1 [key2 ...]` / `sdiffstore dest key1 [key2 ...]` | 差集（直接返回 / 存储） |
| `sinter key1 [key2 ...]` / `sinterstore dest key1 [key2 ...]` | 交集（直接返回 / 存储） |
| `sunion key1 [key2 ...]` / `sunionstore dest key1 [key2 ...]` | 并集（直接返回 / 存储） |
| `smove source destination member` | 将成员从一个集合移动到另一个集合 |
| `sscan key cursor [match pattern] [count count]` | 迭代集合元素 |

set 命令示例：`sadd runoobkey redis`（重复添加返回 0）、`smembers runoobkey`。

---

### 🏆 有序集合（sorted set / zset）

| 命令 | 说明 |
|---|---|
| `zadd key score1 member1 [score2 member2 ...]` | 添加成员或更新分数 |
| `zrange key start stop [withscores]` / `zrevrange ...` | 按索引范围返回（正序 / 倒序） |
| `zrangebyscore key min max [withscores] [limit offset count]` | 按分数范围返回 |
| `zrangebylex key min max [limit ...]` | 按字典区间返回（分数需相同） |
| `zrank key member` / `zrevrank key member` | 获取成员排名（正序 / 倒序） |
| `zcard key` / `zcount key min max` | 成员总数 / 分数区间内的成员数 |
| `zscore key member` | 获取成员的分数 |
| `zincrby key increment member` | 增加成员分数 |
| `zrem key member [member ...]` | 移除成员 |
| `zremrangebyrank / byscore / bylex` | 按排名 / 分数 / 字典区间移除成员 |
| `zinterstore dest numkeys key [key ...]` | 计算交集并存储到新 zset |

zset 命令示例：`zadd runoobkey 1 redis`、`zrange runoobkey 0 10 withscores`。

---

### 📊 hyperloglog（基数统计）

| 命令 | 说明 |
|---|---|
| `pfadd key element [element ...]` | 向 hyperloglog 添加元素 |
| `pfcount key [key ...]` | 返回基数估算值 |
| `pfmerge destkey sourcekey [sourcekey ...]` | 合并多个 hyperloglog |

适用场景：UV 统计、大规模去重计数，接受一定误差。

---

### 📡 发布订阅（pub/sub）

| 命令 | 说明 |
|---|---|
| `subscribe channel [channel ...]` | 订阅一个或多个频道 |
| `psubscribe pattern [pattern ...]` | 按模式订阅频道 |
| `publish channel message` | 向频道发送消息 |
| `unsubscribe [channel ...]` / `punsubscribe [pattern ...]` | 退订频道 / 模式 |
| `pubsub subcommand [argument ...]` | 查看订阅与发布系统状态 |

典型流程：一个客户端 `subscribe runoobchat`，另一个客户端 `publish runoobchat "message"`，订阅端即时收到消息。

---

### 🔄 事务（transaction）

| 命令 | 说明 |
|---|---|
| `multi` | 标记事务开始，后续命令入队 |
| `exec` | 执行事务队列中的所有命令 |
| `discard` | 放弃事务，清空队列 |
| `watch key [key ...]` | 监视键，若在 `exec` 前被改动则事务被打断 |
| `unwatch` | 取消所有监视 |

事务流程：`multi` → 命令入队（返回 `QUEUED`） → `exec` 批量执行。

---

### 🧩 脚本（lua scripting）

| 命令 | 说明 |
|---|---|
| `eval script numkeys key [key ...] arg [arg ...]` | 执行 lua 脚本 |
| `evalsha sha1 numkeys key [key ...] arg [arg ...]` | 通过 sha1 摘要执行已缓存脚本 |
| `script load script` | 将脚本加载到缓存（不执行） |
| `script exists script [script ...]` | 检查脚本是否已缓存 |
| `script flush` | 清空脚本缓存 |
| `script kill` | 杀死正在运行的 lua 脚本 |

`eval` 中可通过 `keys[1]`、`argv[1]` 访问键名参数与普通参数。

---

### 🔌 连接（connection）

| 命令 | 说明 |
|---|---|
| `auth password` | 密码验证 |
| `ping` | 检测服务是否运行（返回 `PONG`） |
| `echo message` | 回显字符串 |
| `select index` | 切换数据库（默认 0–15 共 16 个） |
| `quit` | 关闭当前连接 |

连接示例：`auth "password"` → `OK`，`ping` → `PONG`。

---

### 🖥️ 服务器（server）管理

| 命令 | 说明 |
|---|---|
| `info [section]` | 获取服务器信息与统计 |
| `dbsize` | 当前数据库键数量 |
| `flushdb` / `flushall` | 删除当前库 / 所有库的所有键 |
| `config get parameter` / `config set parameter value` | 读取 / 动态修改配置 |
| `config rewrite` / `config resetstat` | 重写配置文件 / 重置统计 |
| `bgsave` / `save` | 后台异步 / 同步保存 rdb 快照 |
| `bgrewriteaof` | 异步重写 aof 文件 |
| `lastsave` | 最近一次成功保存的 unix 时间戳 |
| `monitor` | 实时打印服务器接收的命令（调试用） |
| `client list` / `client kill ip:port` / `client setname name` | 客户端管理 |
| `slowlog subcommand` | 慢查询日志管理 |
| `shutdown [nosave\|save]` | 关闭服务器 |
| `slaveof host port` / `role` | 主从配置 / 查看角色 |

服务器命令涵盖持久化、配置、客户端、诊断与复制等运维操作。

---

### 🌍 geo（地理位置）

| 命令 | 说明 |
|---|---|
| `geoadd key longitude latitude member [longitude latitude member ...]` | 添加地理位置坐标 |
| `geopos key member [member ...]` | 获取一个或多个成员的经纬度 |
| `geodist key member1 member2 [m\|km\|ft\|mi]` | 计算两成员间距离 |
| `georadius key longitude latitude radius m\|km\|ft\|mi [withcoord] [withdist] [count count] [asc\|desc] ...` | 以给定坐标为中心搜索半径内的成员 |
| `georadiusbymember key member radius ...` | 以已有成员为中心搜索半径内的成员 |
| `geohash key member [member ...]` | 返回成员的 geohash 字符串 |

`georadius` / `georadiusbymember` 支持 `withdist`（返回距离）、`withcoord`（返回坐标）、`asc`/`desc`（排序）等选项。

---

### 🌊 stream（消息队列 / Redis 5.0+）

#### 📨 消息队列基础命令

| 命令 | 说明 |
|---|---|
| `xadd key id field value [field value ...]` | 追加消息（`*` 表示由 Redis 自动生成 id） |
| `xlen key` | 流中消息数量 |
| `xrange key start end [count count]` | 正序获取消息（`-` / `+` 表示最小 / 最大 id） |
| `xrevrange key end start [count count]` | 倒序获取消息 |
| `xdel key id [id ...]` | 删除指定消息 |
| `xtrim key maxlen [~] count` | 修剪流长度 |
| `xread [count count] [block milliseconds] streams key [key ...] id [id ...]` | 阻塞 / 非阻塞读取消息 |

#### 👥 消费者组相关

| 命令 | 说明 |
|---|---|
| `xgroup create key groupname id [mkstream]` | 创建消费者组 |
| `xreadgroup group group consumer [count count] [block ms] streams key [key ...] id [id ...]` | 以消费者组身份读取消息 |
| `xack key group id [id ...]` | 将消息标记为已处理 |
| `xpending key group [start end count] [consumer]` | 查看待处理（未 ack）消息 |
| `xclaim key group consumer min-idle-time id [id ...]` | 转移消息归属权 |
| `xgroup delconsumer / destroy / setid` | 删除消费者 / 删除消费者组 / 设置递送 id |
| `xinfo stream key` / `xinfo groups key` | 查看流 / 消费者组信息 |

stream 结构中的关键概念：**last_delivered_id**（组游标，任一消费者读取后前移）与 **pending_ids**（消费者未 ack 的消息集合）。

---

### 🧰 通用与数据库级命令补充

| 命令 | 说明 |
|---|---|
| `select index` | 切换数据库（默认 0–15） |
| `flushdb` / `flushall` | 清空当前库 / 所有库 |
| `dbsize` | 当前库键数量 |
| `move key db` | 将键移动到指定库 |
| `copy source destination [db destination-db] [replace]` | 复制键 |
| `command` / `command count` / `command info` | 查看命令元信息 |
| `debug object key` / `debug segfault` | 调试键信息 / 模拟崩溃（仅调试） |
| `time` | 返回服务器当前时间 |

`select`、`flushdb`、`flushall` 等库级命令在连接管理与服务器运维中高频使用。

---

### 💎 小结

Redis 的命令体系围绕**数据结构**与**运维场景**两条主线展开。日常业务中最常用的是 key、string、hash、list、set、zset 六大基础类型；pub/sub、stream 面向消息场景，其中 stream 在需要持久化与消费者组时是更可靠的选择；geo、hyperloglog 则针对地理位置与基数估算等特定需求。事务与 lua 脚本提供了批量执行与原子逻辑的封装能力，而服务器类命令则承担监控、持久化与配置管理等运维职责。实际使用时，建议结合 `info`、`slowlog`、`scan` 等工具命令进行可观测性与安全操作，避免在生产环境直接使用 `keys *` 或 `flushall` 等高风险命令。
