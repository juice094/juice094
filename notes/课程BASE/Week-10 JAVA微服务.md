---
title: Week-10-13 JAVA 微服务
date: 2026-08-10
category: 笔记
tags:
  - 课程
  - 微服务
mastered:
---
>根据您的要求，我将原课程大纲重新整合为**8大模块**，严格遵循 **【知识点梳理】->【设计伪代码/配置】->【核心代码示例】->【底层源码剖析】** 的逻辑链路，并调整了学习顺序，从“流量入口”到“业务治理”再到“项目实战”，形成层层递进的模块化记忆体系。
---
## 微服务架构设计空间

微服务不是“把单体拆小”那么简单，而是按**关注点维度**拆出一整套基础设施：流量怎么进来、服务怎么找到彼此、怎么通信、数据怎么存、事务怎么保证、故障怎么隔离。每个维度都有多种可选方案，选型取决于一致性、性能、复杂度之间的权衡。

| 维度 | 核心问题 | 典型方案 | 关键权衡 |
|------|---------|---------|---------|
| **流量入口** | 请求如何路由到服务？ | Nginx、Spring Cloud Gateway | 性能 vs 功能丰富度 |
| **服务治理** | 服务如何注册、发现、配置？ | Nacos、Consul、Eureka | 一致性协议 vs 易用性 |
| **服务通信** | 服务间如何交互？ | OpenFeign、gRPC、RocketMQ、RabbitMQ | 同步实时 vs 异步解耦 |
| **数据存储** | 数据如何分片与加速？ | 分库分表、Redis 缓存 | 一致性 vs 可用性、性能 |
| **事务一致性** | 分布式事务如何保证？ | Seata、TCC、Saga、本地消息表 | 强一致 vs 最终一致 |
| **稳定性治理** | 故障如何隔离与恢复？ | 熔断、限流、降级、超时 | 可用性 vs 资源成本 |

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {'primaryColor': '#1e3a5f', 'primaryTextColor': '#000000', 'primaryBorderColor': '#60a5fa', 'secondaryColor': '#1e40af', 'secondaryTextColor': '#000000', 'secondaryBorderColor': '#60a5fa', 'tertiaryColor': '#172554', 'tertiaryTextColor': '#000000', 'tertiaryBorderColor': '#60a5fa', 'lineColor': '#93c5fd', 'fontSize': '14px'}}}%%
mindmap
  root((微服务架构设计空间))
    流量入口
      反向代理 Nginx
      API 网关 Gateway
      负载均衡
    服务治理
      注册发现 Nacos
      配置中心
      无状态设计 JWT
    服务通信
      同步调用 OpenFeign
      异步消息 RocketMQ
    数据存储
      分库分表
      缓存 Redis
    事务一致性
      Seata AT
      TCC
      Saga
      本地消息表
    稳定性治理
      熔断
      限流
      降级
```

> 看图记忆：微服务架构是“入口 → 治理 → 通信 → 存储 → 事务 → 稳定性”六个维度的组合。面试或设计时，按这个维度清单逐项检查，不容易漏掉关键组件。
---
### 模块一：流量网关与负载均衡（基础设施层）
> *对应原：概念期 Nginx + 框架基础中的网关部分*

- **【知识点梳理】** 
  - 反向代理与正向代理区别；集群与微服务节点映射。
  - Nginx 核心配置（`upstream`、`location`、`proxy_pass`）。
  - 多服务器协同（负载均衡策略：轮询、加权、IP_Hash）。
  - **关联问题记录**：高并发下 IO 缓慢问题（Nginx 的事件驱动模型）、静态资源缓存与后端服务状态维护问题。

- **【设计伪代码/配置】**
```nginx
# nginx.conf 核心配置骨架
upstream backend_cluster {
    # 负载均衡策略：加权轮询
    server 192.168.1.10:8080 weight=3;
    server 192.168.1.11:8080 weight=1;
    keepalive 32; # 长连接池
}

server {
    listen 80;
    location /api/ {
        proxy_pass http://backend_cluster;
        proxy_set_header Host $host;
        # 限流配置：每秒10个请求
        limit_req zone=one burst=10;
    }
}
```

- **【核心代码示例（Spring Cloud Gateway 路由）】**
```java
@Bean
public RouteLocator customRouteLocator(RouteLocatorBuilder builder) {
    return builder.routes()
        .route("order_route", r -> r.path("/order/**")
            .filters(f -> f.addRequestHeader("X-Proxy", "Gateway"))
            .uri("lb://ORDER-SERVICE")) // 集成服务发现
        .build();
}
```

- **【底层源码剖析】**
  - **Nginx 源码级**：Master-Worker 多进程模型，Worker 内部基于 **Epoll（Linux）** 处理海量 Socket，解决 C10K 问题。
  - **Gateway 源码**：底层基于 Netty 的 `WebFlux`，非阻塞 I/O，区别于传统 Servlet 容器的同步阻塞。

---

### 模块二：注册发现与配置中心（服务治理基础）
> *对应原：微服务框架 — 基础概念（Nacos、状态转移、JWT）*

- **【知识点梳理】**
  - 微服务划分规则（按业务域拆分 vs 按数据源拆分）。
  - 服务注册与发现原理（心跳续约、服务下线感知）。
  - 配置中心动态刷新（`@RefreshScope`）。
  - 无状态业务维护（Session 剥离，JWT 携带身份）。

- **【设计伪代码/配置】**
```yaml
# bootstrap.yml 配置中心拉取逻辑
spring:
  cloud:
    nacos:
      discovery: # 注册中心
        server-addr: 127.0.0.1:8848
      config: # 配置中心
        server-addr: 127.0.0.1:8848
        file-extension: yaml
```

- **【核心代码示例】**
```java
// 1. 服务注册注解
@SpringBootApplication
@EnableDiscoveryClient
public class OrderApplication { ... }

// 2. 动态配置刷新 + JWT 校验拦截器
@RestController
@RefreshScope // 允许配置热更新
public class AuthController {
    @Value("${jwt.secret}")
    private String secretKey;

    @GetMapping("/verify")
    public String verify(@RequestHeader("Token") String token) {
        // 伪代码：JWT 解析与验签
        return Jwts.parser().setSigningKey(secretKey).parseClaimsJws(token).getBody();
    }
}
```

> **配置中心课堂口径（11-02）**：配置中心的存在理由是让项目在**新环境**也能运行——把所有**环境相关的独立配置项**从代码里平移出来，统一托管到 Nacos。
> 涉及加载的两类配置文件：`application.properties` 与 `bootstrap.properties`。
> 配置的组织维度三层：**配置中心位置**（Nacos 服务地址）→ **命名空间**（环境/租户隔离）→ **项目名称**（Data ID 归属）。
> 补充口径（非课堂原文，标 `[?]` 待核）：`bootstrap` 上下文先于 `application` 加载，负责从配置中心拉取，因此配置中心地址通常写在 bootstrap 侧。

- **【底层源码剖析】**
  - **Nacos 源码**：临时节点采用 **Distro 一致性协议**（针对 AP 模式），持久节点采用 **Raft 协议**（CP 模式）。
  - **心跳机制**：客户端每 5 秒发送 `BeatInfo`，服务端 15 秒未收到则标记为不健康，30 秒未收到则剔除服务列表。

---

### 模块三：服务间通信与数据水平扩展（通信与存储层）
> *对应原：远程调用与数据 + 分库分表概念*

- **【知识点梳理】**
  - 服务无状态远程调用（Feign / Dubbo 协议）。
  - 消息流转过程（请求链路追踪）。
  - **数据同步问题**（跨库数据最终一致性）。
  - 数据库分库分表概念（垂直拆分、水平拆分、分片键选取）。

- **【设计伪代码/配置】**
```sql
-- 分库分表路由规则（ShardingSphere 配置思想）
-- 订单表 order_{0..15}，根据 order_id % 16 路由
-- 库 db_{0..4}，根据 user_id % 4 路由
```
```yaml
# application.yml 分片配置片段
sharding:
  tables:
    order:
      actualDataNodes: db_${0..4}.order_${0..15}
      tableStrategy:
        standard:
          shardingColumn: order_id
          shardingAlgorithmName: order-inline
```

- **【核心代码示例（Feign 远程调用）】**
```java
// 1. 服务端接口
@RestController
public class ProductController {
    @GetMapping("/product/{id}")
    public Product get(@PathVariable Long id) { ... }
}

// 2. 客户端 Feign 接口
@FeignClient(name = "product-service")
public interface ProductClient {
    @GetMapping("/product/{id}")
    Product getProduct(@PathVariable("id") Long id);
}

// 3. 服务调用 + 自定义负载均衡（伪代码）
Product product = productClient.getProduct(order.getProductId());
// 利用线程池异步处理非核心依赖，防止级联超时
CompletableFuture.supplyAsync(() -> productClient.getProduct(id));
```

- **【底层源码剖析】**
  - **Feign 源码**：基于 JDK 动态代理，封装 HTTP 请求（默认 Apache HttpClient 或 OkHttp）。
  - **ShardingSphere 源码**：SQL 解析引擎（Parse -> Router -> Rewrite -> Execute -> Merge），分片算法通过 SPI 机制加载。

- **【课堂实操（2026-10-27）】** OpenFeign 调用链现场演示（apifox → gateway → nacos → auth/baodan），四版本代码演进与踩坑实录见 [2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理](<../课堂笔记/2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理.md>)，完整避坑指南（含 10-27 新增坑点 4-6：JSON 反序列化强转、同名 Bean 冲突、漏 @RequestBody）与生产进阶见 [微服务-Nacos与OpenFeign通讯实战](<../通用八股/专题复习/微服务-Nacos与OpenFeign通讯实战.md>)。课堂结论：Map 作跨服务传参载体（v1 `Map.of` → v2 `HashMap` → v3 强转翻车 → v4 `JSON.parseObject` 安全转对象 + 构造器注入 + null 兜底）；联调先验证 Authorization/Cookie 透传。

- **【课堂实操（2026-11-09）】** 分库分表与 Mycat 专题（三动因 → 垂直/水平 → 哈希 vs 范围时间 → proxy/client 两层中间件 → 五大后遗症 → 读写分离缓存坑），完整整理稿含 4 张时序图（分片路由、Mycat 代理链、基因法、主从延迟回填失败路径）见 [2026-11-09 分库分表与Mycat 课堂笔记整理](<../课堂笔记/2026-11-09 分库分表与Mycat 课堂笔记整理.md>)，四分区 canvas 见 `assets/2026-11-09 分库分表与Mycat 课堂笔记.canvas`；本机三节点集群的配置逐行讲解、MariaDB 驱动选型与 7 个实测坑见 [Mycat Docker 集群实战：读写分离与分片配置全解](<../通用八股/专题复习/Mycat Docker 集群实战：读写分离与分片配置全解.md>)（2026-11-10 端到端跑通）。课堂结论：分库分表是最后手段（索引→缓存→读写分离→垂直→水平）；历史数据按时间归档 + 热数据哈希分散是现实常态；基因法用订单号低位冗余换"按订单号路由"能力，免映射表。

---

### 模块四：分布式事务与一致性保障（事务层）
> *对应原：分布式事务*

- **【知识点梳理】**
  - **CAP 原则**（Consistency, Availability, Partition tolerance）在微服务中的取舍。
  - 分布式锁（Redis 锁 / ZK 锁）防止并发脏数据。
  - 柔性事务（TCC、Saga） vs 刚性事务（XA 多段提交）。
  - 事务补偿机制（逆向操作回滚）。

- **【设计伪代码/配置】**
```text
// TCC 模式伪代码逻辑
try:     // 冻结资源（如：库存预扣）
confirm: // 真正扣减，释放冻结（异步执行）
cancel:  // 解冻资源，回滚（补偿）
```

- **【核心代码示例（Seata AT 模式 + 分布式锁）】**
```java
@Service
public class OrderService {
    @GlobalTransactional(name = "create-order-tx", timeoutMills = 30000) // Seata 全局事务
    public void createOrder(OrderDTO dto) {
        // 1. 本地事务：插入订单
        orderDao.insert(dto);
        // 2. 远程调用：扣减库存（携带 XID 传递事务上下文）
        stockClient.decrease(dto.getProductId(), dto.getCount());
        // 3. 模拟异常，触发全局回滚（TC 协调者通知所有 RM 回滚）
    }

    // Redis 分布式锁实现（Redisson）
    public void lockTest() {
        RLock lock = redissonClient.getLock("product_lock_" + id);
        try {
            if (lock.tryLock(10, 30, TimeUnit.SECONDS)) {
                // 业务处理
            }
        } finally { if (lock.isHeldByCurrentThread()) lock.unlock(); }
    }
}
```

- **【底层源码剖析】**
  - **Seata 源码**：TC（事务协调者）维护全局事务与分支事务的状态表（`global_table`, `branch_table`）。
  - **二阶段提交**：第一阶段执行 SQL 并记录 `undo_log`（回滚日志），第二阶段根据 TC 指令提交或解析 `undo_log` 生成反向 SQL 回滚。

---

### 模块五：高性能缓存设计与底层原理（加速层）
> *对应原：微服务框架 — 缓存*

- **【知识点梳理】**
  - 缓存机制（旁路缓存 Cache-Aside、读写穿透）。
  - 大数据量下三大问题：**缓存穿透**（查不到）、**缓存击穿**（热点Key过期）、**缓存雪崩**（大批量Key过期）。
  - 缓存一致性（延迟双删、订阅 Binlog 同步更新）。
  - Redis 底层原理（单线程模型、IO多路复用、持久化机制）。

- **【设计伪代码/配置】**
```text
// Cache-Aside 策略伪代码
function getData(key):
    val = redis.get(key)
    if val == null:
        // 1. 加分布式锁重建缓存（防止击穿）
        lock = acquireLock(key)
        val = db.query(key)
        redis.setex(key, expire, val)
        releaseLock(lock)
    return val
```

- **【核心代码示例（Spring Cache + Redis）】**
```java
@Cacheable(value = "product", key = "#id", unless = "#result == null")
public Product getProduct(Long id) {
    return productMapper.selectById(id);
}

// 延迟双删保证一致性
@Transactional
public void updateProduct(Product product) {
    redisTemplate.delete("product::" + product.getId()); // 1. 先删缓存
    productMapper.updateById(product);                  // 2. 更新DB
    // 3. 线程池延迟500ms再删一次（解决并发读旧数据问题）
    threadPool.execute(() -> {
        try { Thread.sleep(500); } catch (Exception e) {}
        redisTemplate.delete("product::" + product.getId());
    });
}
```

- **【底层源码剖析】**
  - **Redis 源码级**：单线程基于 `aeEventLoop` 处理网络请求（Epoll），避免多线程竞争锁；`ZSet` 底层使用跳表（SkipList）。（面试题）
  - **持久化**：RDB（`fork` 子进程写快照）与 AOF（`appendfsync` 策略）的源码执行流程。

- **【课堂实操（2026-10-27）】** Redis 缓存三大经典问题课堂精讲：穿透=查不到（多级校验+布隆过滤器）、击穿=热点 Key 过期（分布式互斥锁治本/逻辑过期治标）、雪崩=大批量 Key 同时过期（随机 TTL+预热+熔断降级）。课堂口径：预热防雪崩不防击穿；Redis 是热点压力的分担护盾；热点数据判断后转交热点微服务；雪崩答题走"发生→预防→挽救"三问。深度防御体系（含分布式锁/降级配置/监控应急代码）见 [Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案](<../通用八股/专题复习/Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案.md>)，提纲口径见 [Redis 面试专题](<../通用八股/专题复习/Redis 面试专题.md>)，课堂实录见 [2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理](<../课堂笔记/2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理.md>)。

- **【课堂实操（2026-10-28）】** Spring Cache 注解体系实战：组件全景（Cache/CacheManager/@Cacheable/@CachePut/@CacheEvict/@EnableCaching）→ 参数语义（condition 方法前判断 vs unless 方法后拿"#result"否决；@CacheEvict 的 allEntries/beforeInvocation）→ SpEL 元数据查表（root object 六元 + "#p0/#a0/#result"）→ 最小实验验证缓存命中 → 换 `cache-content` 请求头拼进 SpEL key 强制未命中取数据库真实值。踩坑：form-data 传参绑不上 404；多服务并行调试端口口径（8081+前缀 vs 8082）。实录见 [2026-10-28 SpringCache与Redis数据类型 课堂笔记整理](<../课堂笔记/2026-10-28 SpringCache与Redis数据类型 课堂笔记整理.md>)。

---

### 模块六：异步解耦与消息中间件（异步层）
> *对应原：微服务框架 — 消息中间件*

- **【知识点梳理】**
  - AMQP 核心概念（Exchange、Queue、Binding）。
  - RocketMQ 消费模式（集群消费 vs 广播消费；Push vs Pull）。
  - 异常处理机制（重试队列、死信队列 DLQ）。
  - 顺序消息与事务消息的实现。

- **【设计伪代码/配置】**
```text
// 消息可靠性投递伪代码
Producer: 发送 -> 同步落库(状态0) -> MQ回调确认 -> 更新状态1 -> Consumer消费 -> 手动ACK
定时任务: 扫描超时状态0的消息 -> 重试发送
```

- **【核心代码示例（RocketMQ 生产与消费）】**
```java
// 1. 生产者发送事务消息
@Transactional
public void sendOrderTx(Order order) {
    // 半消息发送
    TransactionSendResult result = producer.sendMessageInTransaction(orderMsg, null);
    // 执行本地事务（如 insert order）
    orderDao.insert(order);
    // 提交或回滚半消息
}

// 2. 消费者（幂等性处理 + 死信处理）
@RocketMQMessageListener(topic = "order-topic", consumerGroup = "order-group")
public class OrderConsumer implements RocketMQListener<Order> {
    @Override
    public void onMessage(Order order) {
        // 业务幂等：基于 Redis 记录消息唯一ID，防止重复消费
        if (redisTemplate.opsForValue().setIfAbsent("msg_id_" + order.getId(), "1")) {
            try { process(order); } catch (Exception e) {
                // 记录重试次数，超过阈值发送至死信队列 (DLQ)
                retryService.sendToDLQ(order);
            }
        }
    }
}
```

- **【底层源码剖析】**
  - **RocketMQ 源码**：`CommitLog` 顺序写盘 + `ConsumeQueue` 逻辑队列。利用 **MappedByteBuffer**（零拷贝）提升读写性能。
  - **事务消息源码**：`RMQ_SYS_TRANS_HALF_TOPIC` 存放半消息，通过定时回溯事务状态来决定 Commit 或 Rollback。

---

### 模块七：服务韧性治理与限流熔断（稳定性层）
> *对应原：微服务框架 — 服务治理*

- **【知识点梳理】**
  - 服务状态监听（健康检查、Metrics 指标监控）。
  - 熔断（Circuit Breaker）与降级（Fallback）的触发条件。
  - 常见业务场景：线程池隔离、信号量隔离。

- **【设计伪代码/配置】**
```text
// 滑动窗口统计错误率伪代码
if (请求总数 > 阈值 && (异常数/总数) > 错误率%) {
    开启熔断器 -> 快速返回降级响应
    休眠窗期后 -> 半开状态尝试恢复
}
```

- **【核心代码示例（Sentinel + Hystrix）】**
```java
// 1. Sentinel 注解方式
@SentinelResource(value = "queryOrder", 
                  blockHandler = "handleBlock", // 限流降级
                  fallback = "handleFallback")  // 异常降级
public Order query(Long id) {
    return orderService.getById(id);
}

// 2. 熔断降级逻辑（资源分配不均时自动触发）
public String handleBlock(Long id, BlockException e) {
    return "系统繁忙，请稍后重试 (触发限流)";
}

// 3. 线程隔离（Hystrix 信号量）
@HystrixCommand(fallbackMethod = "fallback", 
    commandProperties = {
        @HystrixProperty(name = "execution.isolation.strategy", value = "SEMAPHORE"),
        @HystrixProperty(name = "execution.isolation.semaphore.maxConcurrentRequests", value = "10")
    })
```

- **【底层源码剖析】**
  - **Sentinel 源码**：核心基于 **滑动时间窗**（`LeapArray`）统计 QPS/RT；熔断器状态机（CLOSED -> OPEN -> HALF_OPEN）在 `CircuitBreaker` 类中实现。
  - **Hystrix 源码**：基于 RxJava 响应式编程，线程池隔离会为每个依赖创建一个独立的 `ThreadPoolExecutor`，防止单点故障蔓延。

---

### 模块八：项目实战与工程化协作（实战层）
> *对应原：练习期 — 项目驱动*

- **【知识点梳理】**
  - 团队协作规范（Git Feature 分支工作流）。
  - 需求文档（PRD） -> 接口设计文档（Swagger/YAPI） -> 功能测试用例（TestNG/JUnit） -> 回归测试。
  - 文件集中管理（制品仓库：Nexus/JFrog）。

- **【工程实践代码/配置（CI/CD 脚本）】**
```yaml
# .github/workflows/maven.yml (GitHub Actions 示例)
name: Java CI with Maven
on: [push]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up JDK 17
        uses: actions/setup-java@v3
        with: java-version: '17'
      - name: Maven 编译与单元测试
        run: mvn clean test
      - name: 生成测试报告
        run: mvn surefire-report:report
```

- **【团队协作伪代码规范（Git 提交）】**
```text
# 分支策略
master (生产)  <-  release (预发布)  <-  develop (开发)
                                      |--- feature/xxx (新功能)
                                      |--- hotfix/xxx (紧急修复)

# Commit 规范（便于自动化生成 Changelog）
<type>(<scope>): <subject>  // eg: feat(order): 添加分布式锁防超卖
```

- **【数据库设计文档化（ER 图 + 字段注释）】**
```sql
-- 强制要求：所有 DDL 必须包含注释
CREATE TABLE `order` (
  `id` bigint NOT NULL COMMENT '主键（雪花算法生成）',
  `user_id` bigint NOT NULL COMMENT '用户ID（分库键）',
  `status` tinyint DEFAULT '0' COMMENT '0-待支付，1-已支付，2-已取消',
  `version` int DEFAULT '1' COMMENT '乐观锁版本号',
  PRIMARY KEY (`id`)
) COMMENT='订单主表';
```

---

### 附：原大纲“问题清单”在模块化中的映射归档
> 之前提到的所有问题，在对应模块中已作为核心痛点解决：

| 原问题 | 归属模块 | 解决方案/技术聚焦 |
| :--- | :--- | :--- |
| **数据同步问题** | 模块三 + 模块四 | 异步消息队列最终一致性 + 分布式事务强一致性 |
| **状态维护问题** | 模块二 | JWT 无状态化 + Redis Session 共享 |
| **缓存问题** | 模块五 | 缓存三大问题防护（布隆过滤器、互斥锁、随机TTL） |
| **大消息体保存与处理** | 模块三 + 模块六 | 分库分表存储附件/大字段 + MQ 消息体压缩/分片 |
| **高并发下 IO 缓慢** | 模块一 | Nginx 静态资源分离 + Gateway 非阻塞 Netty |
| **日志处理与保存** | 模块六 + 模块八 | MQ 异步落盘 + ELK 日志收集（通过 Kafka 削峰） |
| **算力资源分配不均衡** | 模块七 | Sentinel 限流 + 动态权重负载均衡调节 |

此模块化顺序遵循 **入口（Nginx）→ 发现（Nacos）→ 通信（RPC/DB）→ 事务（TX）→ 加速（Cache）→ 解耦（MQ）→ 治理（Sentinel）→ 落地（Project）** 的演进路径，每个节点均包含“理论-设计-代码-源码”四层认知闭环，适合系统化记忆与面试应答。
