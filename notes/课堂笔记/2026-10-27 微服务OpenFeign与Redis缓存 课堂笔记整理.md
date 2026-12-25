---
title: "2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理"
date: 2026-10-27
tags:
  - 课程
  - 微服务
---
# D1 微服务通讯实战：OpenFeign 调用链演示 + Redis 缓存三大经典问题

> 原始材料：`2026-10-27.md` AI 会话导出（已归档 `.archive/AI 会话/`，仅原始原料不作复习材料）+ 9 张课程截图（13 张去重后，清单见文末，转写后已删）。
> 本日主线：**上午——apifox → gateway → nacos → auth / baodan 组网，OpenFeign 调用链现场演示：Map 传参载体、请求头与 Cookie 透传验证、返回值构造（代码四个版本演进）；下午——Redis 缓存穿透 / 击穿 / 雪崩的防御体系（布隆过滤器、分布式锁、逻辑过期、缓存预热、服务降级）+ 分布式锁与线程状态回顾**。

## 一、面试入口

1. 为什么说 OpenFeign"是个接口"却能发 HTTP 请求？调用 `client.getMemberId(map)` 之后底层发生了什么？
2. Feign 传对象给对面服务，对面收到的字段全是 null，最可能的原因是什么？
3. 同一个微服务写了两个 `@FeignClient(name="micro-auth")` 接口，启动会怎样？
4. 缓存穿透、击穿、雪崩分别是什么场景？各自的两条以上对策？
5. 分布式互斥锁为什么能防击穿？它和 `synchronized` 解决的分别是哪个层面的问题？
6. 缓存预热能防雪崩，为什么防不了击穿？

## 二、组网与数据流转：请求从哪来到哪去

课堂组网环境图（apifox 实测入口，数据流转 5 站）：

```text
0. apifox  ──→  1. gateway（注册到 Nacos，路由分发，后续接鉴权）
                     ↓
              2. Nacos（注册发现：gateway / auth / baodan 都在册）
                     ↓
        ┌─────── 3. auth（被调方，/auth 前缀）
        └─────── 4. baodan（调方，/baodan 前缀，经 OpenFeign 找 auth）
```

三个 Spring Boot 启动类各管一个服务：`MicroAuthApplication` / `MicroBaodanApplication` / `MicroGatewayApplication`（截图 105008 的"最近的配置"浮层实证三服务分启）。

**为什么要 OpenFeign**：保单（baodan）从前端拿到的数据不够，所需功能由 auth 微服务支持，且 auth 不连 baodan 的目标数据库——**微服务之间不能用 service 直接调 service**（跨库），于是用 OpenFeign 包调用别人的 HTTP 接口。启动类三注解齐备：

```java
@EnableDiscoveryClient //启用服务发现功能
@EnableFeignClients    //启用Feign客户端功能
@SpringBootApplication
public class MicroBaodanApplication { … }
```

## 三、"OpenFeign 是个接口"的两层含义

- **声明层面**：你写的确实是无方法体的 Java 接口 + `@FeignClient`，它是一份**声明式契约**——"请帮我调 `micro-auth` 的 `/users/{id}`，结果转成 `User`"，底层 HTTP 连接、参数拼接、响应解析全不用写。
- **实现层面**：启动时 `@EnableFeignClients` 触发扫描，OpenFeign 用 **JDK 动态代理**在内存中"无中生有"生成实现。调用链五步：

```text
你的代码调用 userClient.getUser(1L)
        ↓
动态代理对象拦截调用
        ↓
查找并执行 SynchronousMethodHandler
        ↓
解析注解 → 构建 RequestTemplate → 发送 HTTP 请求
        ↓
接收响应 → Decoder 解码 → 返回 User 对象
```

课堂口径：OpenFeign 走 HTTP/HTTPS，**请求头行体格式会产生协议损耗**；RPC 反而有管理上的麻烦。Feign 产生的是**新请求**，专用于服务内部调用。**正常不该把这种接口暴露公网**——用户嗅探是另一回事；数据信息最小化，只传必要信息；服务间通信走内部网络、不暴露公网且充分信任。

## 四、Controller → Service → Mapper → DB 分层（课堂复习）

| 层级 | 代表什么 | 主要职责 | 常见注解/技术 |
|---|---|---|---|
| **Controller** | 控制层/接口层 | 接收 HTTP 请求，解析参数，基础校验，调 Service，封装响应 | `@RestController`、`@RequestMapping`、`@GetMapping` |
| **Service** | 业务逻辑层 | 编排业务规则、事务、组合 Mapper/远程调用 | `@Service`、`@Transactional` |
| **Mapper** | 数据访问层 | 与数据库交互，执行 SQL，映射 Java 对象 | MyBatis `@Mapper`、XML Mapper |
| **DB** | 数据库 | 真正存数据 | MySQL 等 |

一句话：**Controller 接活 → Service 办事 → Mapper 取存 → DB 落地**。边界：Controller 不写复杂业务、不直接调 Mapper；Service 不碰 HTTP 细节、不拼 SQL；Mapper 只做数据访问。

## 五、课堂代码演进实录（四个版本，截图时间戳脉络）

### v1（104927/104957）：auth 被调方初版 + baodan 调方 Map.of 写法

auth 端 `MicroController`：

```java
@RestController
@RequestMapping("/auth")
public class MicroController {
    @PostMapping("/getMyId")
    public Member queryMyID(Map<String, Object> map, HttpServletRequest request) {
        System.out.println(request.getHeader("Authorization"));
        System.out.println(Arrays.toString(request.getCookies()));
        System.out.println(map.get("user"));
        Member member = (Member) map.get("user");
        member.setId(99999999L);
        return member;
    }
}
```

baodan 端 `BaoDanController`（105150，现场选中 `client.getMemberId(Map.of("user", member))` 演示）：

```java
@RequestMapping("/querybaodan")
public String queryMyBaodan(Member member, HttpServletRequest request) {
    System.out.println("LGC : " + member);
    System.out.println(request.getHeader("Authorization"));
    System.out.println(Arrays.toString(request.getCookies()));
    Member m = client.getMemberId(Map.of("user", member));
    return m.getId() + " ";
}
```

**前三行 println 的用意**：验证网关/Feign 转发后 **Authorization 头与 Cookie 是否透传**到了被调方——这是调链联调的第一步。

### v2（105233）：Map.of 换 HashMap

```java
Map<String, Object> map = new HashMap<>();
map.put("user", member);
Member m = client.getMemberId(map);
```

行 28 现场出 IDE 红色错误标记（具体报错文案截图未 capture [?]）。`Map.of` 返回**不可变 Map**，要复用/追加就得换可变的 `HashMap`。

### v3（105505 对端 / 110123）：被调方接参定型 + LinkedHashMap 强转翻车

被调方签名定型（**`@RequestBody` 是关键**，105505）：

```java
@PostMapping("/getMyId")
public Member queryMyId(@RequestBody Map<String, Object> map, HttpServletRequest request) {
    System.out.println(request.getHeader("Authorization"));
    System.out.println(Arrays.toString(request.getCookies()));
    System.out.println(map.get("user"));
    System.out.println(map);
    LinkedHashMap param = (LinkedHashMap) map.get("user");
    param.put("id", 99999999L);
    return JSON.parseObject(JSON.toJSONString(param), Member.class);
}
```

110123 版出现 `LinkedHashMap param = (LinkedHashMap) map.get("user")` 直接强转——⚠️ 这是过渡写法，跨服务 JSON 反序列化进来的是 `LinkedHashMap`，**强转成自定义 `Member` 会炸**（泛型擦除，map 里装的不是 Member）。

### v4（112710 分屏对照·最终版）：构造器注入 + 安全转对象 + 兜底

baodan 端转正（左栏）：

```java
@RestController
@RequestMapping("/baodan")
public class BaoDanController {
    private final MemberFeignClient memberFeignClient;

    // 构造器注入
    public BaoDanController(MemberFeignClient memberFeignClient) {
        this.memberFeignClient = memberFeignClient;
    }

    @PostMapping("/querybaodan")
    public String queryMyBaodan(@RequestBody Member member, HttpServletRequest request) {
        System.out.println("LGC:" + member);
        System.out.println(request.getHeader("Authorization"));
        System.out.println(Arrays.toString(request.getCookies()));

        Map<String, Object> map = new HashMap<>();
        map.put("user", member);

        // 使用 memberFeignClient 发起调用
        Member m = memberFeignClient.getMemberId(map);
        if (m != null) {
            return m.getId() + "";
        }
        return "调用失败";
    }

    @GetMapping("/auth-hello")
    public String authHello() {
        return "baodan -> " + memberFeignClient.hello();
    }
}
```

auth 端转正（右栏）：接口路径统一为 `/query`，转对象走 fastjson **安全转换**：

```java
@RestController
@RequestMapping("/auth")
public class MicroController {
    @PostMapping("/query")
    public Member queryMyID(@RequestBody Map<String, Object> map, HttpServletRequest request) {
        System.out.println(request.getHeader("Authorization"));
        System.out.println(Arrays.toString(request.getCookies()));
        System.out.println(map.get("user"));

        // 安全地转为对象
        Member member = JSON.parseObject(JSON.toJSONString(map.get("user")), Member.class);
        member.setId(9999L);
        return member;
    }
}
```

v4 相对 v1 的四处演进：`@Autowired` 字段注入 → `final` + **构造器注入**；`@RequestMapping` → 语义更准的 `@PostMapping`；形参加 `@RequestBody`；Feign 客户端改名 `memberFeignClient` 并补 `if (m != null)` 与 `"调用失败"` 兜底。

## 六、⚠️ 真实踩坑

1. **`Map.of` 不可变**：v1 用 `Map.of("user", member)` 现场换 v2 的 `HashMap`——`Map.of` 返回不可变 Map，后续要操作就必须换可变实现。
2. **跨服务强转自定义类型必炸**：JSON 进 `@RequestBody Map` 后 `map.get("user")` 是 `LinkedHashMap`，直接 `(Member)` 强转失败；正解是 `JSON.parseObject(JSON.toJSONString(x), Member.class)` 二次序列化转换（v4 定型）。
3. **Feign 传对象漏 `@RequestBody`**：调用不报错但对面收全空——传对象必须 `@RequestBody`；GET 传对象必须 `@SpringQueryMap`。
4. **同名 Feign 接口 Bean 冲突**：两个 `@FeignClient(name="micro-auth")` → 启动报 `The bean 'micro-auth.FeignClientSpecification' could not be registered`；同一微服务只能有一个 Feign 接口，方法合并。
5. **Feign 默认超时极短（约 1 秒）**：网络波动即 `Read timed out`，生产必配 `connectTimeout/readTimeout=5000`（详见 [微服务-Nacos与OpenFeign通讯实战](<../通用八股/专题复习/微服务-Nacos与OpenFeign通讯实战.md>) §五）。

## 七、Redis 缓存三大经典问题（下午·课堂口径）

> 详细防御体系（代码+监控指标+应急预案）见专题 [Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案](<../通用八股/专题复习/Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案.md>)；提纲级口径见 [Redis 面试专题](<../通用八股/专题复习/Redis 面试专题.md>)。

课堂定义三连（所有场景题都是从实际生活的体系中得来的）：

| 问题 | 一句话 | 本质 |
|:---|:---|:---|
| **穿透** | 查不到 | 请求查询根本不存在的数据，缓存与 DB 双 miss，每次直压数据库 |
| **击穿** | 热点 Key 过期 | 单个热点 key 过期瞬间，大量并发同时涌向 DB |
| **雪崩** | 大批量 Key 过期 | 大量 key 同一时间集中过期（条件是"同时"），请求洪峰压垮 DB |

课堂独有口径（区别于教科书）：

- **Redis 的定位**：redis 本质不是服务器的服务提供，而是**对热点压力的分担护盾**。
- **热点数据 ≠ 新闻数据**：新闻是热点的一种；本质是**判断出来是热点后，转交热点微服务**专门处理，从缓存取到相关处理。
- **雪崩三问答题法**：① 雪崩发生了怎么办（挽救）；② 如何预防雪崩；③ 技术预防方案（雪崩发生如何挽救）——答全三层。
- **缓存预热**能防雪崩（打散/提前加载），**但防不了击穿**（击穿是单点热点过期）；从操作难度上雪崩用预热更容易实现。
- **AOF/RDB 兜底恢复**：数据库没更新 → AOF 把数据跑一遍恢复；数据库已更新 → 手动查一遍重建（游戏厂商做法）。游戏更新包逆向：json 里存游戏服务器地址，版本在请求头 `update` 字段对比，找更新地址服务器下载——**更新时停服，服务器错开，版本号不同不会进同一服务器**。
- **CDN 加速的适用边界**：只有图片等大量静态资源（商城、视频首页）才上 CDN；`image` 业务数据反馈没问题，但要区分**数据的非敏感性**。
- **本地缓存对微服务无意义**：集群化下分布式依旧存在服务器间通讯问题；本地缓存只在"量非常大且服务器不停机"时有意义。
- **服务降级=治本**：体系出现问题走服务降级，称为**服务治理**；网关兜底 + Sentinel（阿里，配合 Nacos）解决雪崩；练手项目的 filters 灰度权限要自己做，白名单黑名单自己调。`fallbackUri: forward:/fallback/product` 是固定兜底方案，不会停留很久。

### 穿透对策：多级校验

代码层 → 缓存层（缓存空值短 TTL）→ Redis 层（布隆过滤器：**一定不存在**直接拦，**可能存在**放行）。布隆过滤器**仅生产环境**用。

### 击穿对策：分布式互斥锁（治本）

Redis 当前仅允许 1 个线程拿到锁去 DB 取值回填，其余线程阻塞等待（数据库写锁，拿到数据放 Redis）。**分布式锁治的是多台服务器**——本地 `synchronized` 只能锁单 JVM 内，Redis 锁解决多台设备服务器内存操作问题。课堂附 Redisson 用法：

```java
RLock lock = redissonClient.getLock("product_lock_" + id);
try {
    if (lock.tryLock(10, 30, TimeUnit.SECONDS)) {
        // 业务处理
    }
} finally { if (lock.isHeldByCurrentThread()) lock.unlock(); }
```

**线程 6 状态回顾**（抢锁失败进 BLOCKED 的铺垫）：

| 状态 | 英文 | 进入方式 | 退出方式 |
|:---|:---|:---|:---|
| 新建 | NEW | `new Thread()` | `start()` |
| 就绪/运行 | RUNNABLE | `start()` / 抢到 CPU | 时间片用完 / 阻塞 |
| 阻塞 | BLOCKED | 抢 `synchronized` 锁失败 | 拿到锁 |
| 等待 | WAITING | `wait()` / `join()` | `notify()` / 对方结束 |
| 计时等待 | TIMED_WAITING | `sleep(ms)` / `wait(ms)` | 时间到 / `notify()` |
| 终止 | TERMINATED | `run()` 完 / 异常 | — |

**治标：逻辑过期**——不设置物理过期时间，value 里存逻辑过期时间，过期后异步重建、先返回旧数据。

### 雪崩对策组合

差异化过期时间（基础 TTL 加随机值打散）+ 多级缓存架构（CDN → Nginx → Redis → 本地 → DB）+ 服务熔断降级限流（Gateway `RequestRateLimiter` + `CircuitBreaker` 配置示例见专题）+ 缓存预热 + 高可用集群。

### 课堂串联代码：单例双重检查锁（DCL）

```java
public class Singleton {
    private static volatile Singleton instance;

    private Singleton() {}

    public static Singleton getInstance() {
        if (instance == null) {                       // 第一次检查：避免已创建后还抢锁
            synchronized (Singleton.class) {
                if (instance == null) {               // 第二次检查：防止两个线程都过了第一次
                    instance = new Singleton();
                }
            }
        }
        return instance;
    }
}
```

`volatile` 防指令重排（`new` 拆成分配内存→初始化→赋值三步，重排会让别的线程拿到未初始化对象）；两次检查分别解决"性能"与"并发重复创建"。分布式场景同理放大：单例是一台 JVM 的事，分布式锁是集群的事。

## 八、课堂作业与遗留

- 三服务组网自跑一遍：写网关注册网关 → 写保单注册保单实现 OpenFeign 找 auth → 网关到保单数据联通（apifox 全链路验证 Authorization/Cookie 透传）。
- Feign 接口规范练习：无参 GET / `@PathVariable` 路径参数 / `@RequestBody` 对象三形态各写一遍（规范骨架见 [微服务-Nacos与OpenFeign通讯实战](<../通用八股/专题复习/微服务-Nacos与OpenFeign通讯实战.md>) §二）。
- 进阶：超时配置 5000、Feign debug 日志、`micro-api` 模块抽取接口与 DTO、Sentinel fallback 兜底（同专题 §五）。
- 遗留：110123 图中 `99999999L` 有一位被鼠标指针压住，按可见笔画读为 8 个 9，不排除 9 个 [?]；v2 版 IDE 红色报错文案未 capture [?]。
- 承接：微服务后续模块（分布式事务、消息中间件、韧性治理）见 [Week-10 JAVA微服务](<../课程BASE/Week-10 JAVA微服务.md>) 模块四/六/七。

## 附：截图清单（13 张 → 9 张唯一，转写后已删）

- **104927**：auth 端 `MicroController` `/getMyId` 初版全窗口（行 12-24）。
- **104957**：同文件近距离特写，光标停在 `(Member) map.get("user")` 行，黄色灯泡提示。
- **105008/105011/105012**：代码新增 `println(map)` + "最近的配置"浮层（三服务启动配置演示）。105011/105012 与 105008 MD5 相同，为重复张贴。
- **105150/105152/105154**：baodan 端 `Map.of` 写法 + AI 浮层遮挡。105152/105154 同上为重复张贴。
- **105233**：`HashMap`+`put` 重构版，行 28 红色错误标记。
- **105505**：被调方 `@RequestBody Map` 签名定型版。
- **110123**：`LinkedHashMap` 强转过渡版 + fastjson 返回。
- **110829**：baodan 端完整版（字段注入时代），无遮挡全行可见。
- **112710**：分屏对照终版（左 baodan 构造器注入 / 右 auth `/query` 安全转对象）。

> 转写说明：各图右缘普遍裁切（`HttpServletRequest` 参数声明处），按上下文还原为 `request`；112710 两栏"新\*"标记为 VCS inlay hint 非源码；110123 第 18 行为折叠区不可见未猜测。
