---
title: "2026-10-28 SpringCache与Redis数据类型 课堂笔记整理"
date: 2026-10-28
tags:
  - 课程
  - 微服务
---
# D2 Spring Cache 注解体系与 Redis 数据类型：从组件全景到 SpEL 拼 key 实战

> 原始材料：`2026-10-28.md` AI 会话导出（已归档 `.archive/AI 会话/`，仅原始原料不作复习材料）+ 8 张课程截图（9 张去重后，清单见文末，转写后已删）。
> 本日主线：**Spring Cache 抽象层组件全景（Cache/CacheManager/三注解/开关）→ 注解参数语义（value/key/condition/unless/allEntries/beforeInvocation）→ SpEL 可用元数据查表 → 最小实验（TestService+CacheTestController）→ 两个调试坑（form-data 绑不上 404、端口/前缀两套口径）→ `cache-content` 请求头拼进 SpEL key 强制不命中取数据库真实值 → Redis 数据类型课堂口径（string/list/set/zset/hash/stream 场景）**。

## 一、面试入口

1. `@Cacheable` 和 `@CachePut`、`@CacheEvict` 各自什么时候用？`condition` 和 `unless` 的区别？
2. 缓存 key 不指定时怎么生成？SpEL 里能拿到哪些元数据？`#p0`/`#a0` 是什么？
3. 方法执行抛异常了，`@CacheEvict` 还会清缓存吗？怎么改？
4. 缓存命中后想强制取一次数据库最新值，有哪些办法？
5. Redis 五种基本数据类型分别适合什么场景？zset 为什么能做排行榜？

## 二、Spring Cache 组件全景（102625 表格逐字）

| 组件 | 说明 |
|:---|:---|
| Cache | 缓存接口，定义缓存操作。实现有：RedisCache、EhCacheCache、ConcurrentMapCache 等 |
| CacheManager | 缓存管理器，管理各种缓存（Cache）组件 |
| @Cacheable | 主要针对方法配置，能够根据方法的请求参数对其结果进行缓存 |
| @CacheEvict | 清空缓存 |
| @CachePut | 保证方法被调用，又希望结果被缓存 |
| @EnableCaching | 开启基于注解的缓存 |
| keyGenerator | 缓存数据时 key 生成策略 |
| serialize | 缓存数据时 value 序列化策略 |

> 一句话定位：Spring Cache 是**抽象层**，底层可以换 Redis/EhCache/本地 ConcurrentMap——`spring-boot 约定大于配置`，引入 redis 依赖后 CacheManager 自动落到 RedisCache。

## 三、三注解参数语义（102627 表格逐字+订正）

@Cacheable/@CachePut/@CacheEvict 主要参数：

| 参数 | 说明 | 示例 |
|:---|:---|:---|
| value | 缓存的名称，在 spring 配置文件中定义，**必须指定至少一个** | `@Cacheable(value="mycache")` 或 `@Cacheable(value={"cache1","cache2"})` |
| key | 缓存的 key，可以为空；指定则按 **SpEL 表达式**编写；不指定缺省按方法**所有参数组合** | `@Cacheable(value="testcache",key="#userName")` |
| condition | 缓存的条件，SpEL 编写，返回 true/false，true 才缓存/清除；**方法调用前后都能判断** | `@Cacheable(value="testcache",condition="#userName.length()>2")` |
| allEntries（@CacheEvict） | 是否清空所有缓存内容，缺省 false；true 则方法调用后立即清空**所有**缓存 | `@CacheEvict(value="testcache",allEntries=true)` |
| beforeInvocation（@CacheEvict） | 是否**在方法执行前**就清空，缺省 false；true 则方法没执行就清空。**缺省情况下方法抛异常不会清空缓存** | `@CacheEvict(value="testcache",beforeInvocation=true)` |
| unless（@CachePut/@Cacheable） | 用于**否决**缓存：只在方法执行**之后**判断，可拿到 `#result`；条件为 true 不缓存，false 才缓存 | `@Cacheable(value="testcache",unless="#result == null")` |

> 转写订正（原图笔误，复习以此为准）：`beforeInvoction` → `beforeInvocation`；`fasle才缓存` → `false 才缓存`。

**condition vs unless 一句话**：condition 在方法**前**判断（拿不到返回值，入参可用）；unless 在方法**后**判断（拿 `#result` 否决写入）——所以"结果为 null 不缓存"只能用 unless。

## 四、Cache SpEL available metadata（102638 表格逐字）

| 名字 | 位置 | 描述 | 示例 |
|:---|:---|:---|:---|
| methodName | root object | 当前被调用的方法名 | `#root.methodName` |
| method | root object | 当前被调用的方法 | `#root.method.name` |
| target | root object | 当前被调用的目标对象 | `#root.target` |
| targetClass | root object | 当前被调用的目标对象类 | `#root.targetClass` |
| args | root object | 当前被调用的方法的参数列表 | `#root.args[0]` |
| caches | root object | 当前方法调用使用的缓存列表（如 value={"cache1","cache2"} 则有两个 cache） | `#root.caches[0].name` |
| argument name | evaluation context | 方法参数的名字，可直接 `#参数名`，也可用 `#p0`/`#a0`（0 是参数索引） | `#iban`、`#a0`、`#p0` |
| result | evaluation context | 方法执行后的返回值（仅方法执行后的判断有效：unless、@CachePut、@CacheEvict 且 beforeInvocation=false） | `#result` |

## 五、课堂实战：最小缓存实验与两个调试坑

### 1. 实验骨架（103241 + 103710）

`TestService`（103241，空壳方法——**方法体恒定、无查库动作**，专为验证缓存命中设计）：

```java
@Service
public class TestService {
    public Member queryCache(String queryKey) {
        Member member = new Member();
        member.setId(999L);
        member.setUsername("zhangyu");
        return member;
    }
}
```

`CacheTestController`（103710）：

```java
@RequestMapping("/cache")
public class CacheTestController {
    @Autowired
    TestService service;

    @RequestMapping("/queryMy")
    public Member queryMember(String queryKey) {
        return service.queryCache(queryKey);
    }
}
```

打上 `@Cacheable` 后（113743，终版）：

```java
@Cacheable(value = "xujiahao", key = "#queryKey + #httpServletRequest.getHeader(\"cache-content\")")
public Member queryCache(String queryKey, HttpServletRequest httpServletRequest) {
    System.out.println("方法执行: " + queryKey);
    Member member = new Member();
    member.setId(999L);
    member.setUsername("zhangyu");
    return member;
}
```

### 2. ⚠️ 坑一：form-data 绑不上，404（104506）

`POST http://localhost:8081/micro-baodan/cache/queryMy`，Body 切到 form-data 传 `queryKey=admin`，返回 **404**：`"path": "/micro-baodan/cache/queryMy", "status": 404`——参数传递方式不对，Spring 绑不上（截图中 `authString` 行灰显，是否勾选生效不可辨 [?]）。**口径**：query 参数要用 Params 或 x-www-form-urlencoded，别用 form-data 裸传。

### 3. ⚠️ 坑二：两套端口/前缀口径（104506 vs 113339）

同一接口两个截图口径不一致：8081 + `/micro-baodan` 前缀（404 那次） vs **8082 无前缀**（200 那次，`localhost:8082/cache/queryMy`）。以实际跑通的 8082 为准——注意此前课程把 `micro-auth` 从 8080 挪到 8082（Nacos 占 8080，见 [微服务-Nacos与OpenFeign通讯实战](<../通用八股/专题复习/微服务-Nacos与OpenFeign通讯实战.md>) 坑点 1），**本机多个微服务并排调试时端口口径要先确认**。

### 4. 验证链路（113339）：换请求头 = 换缓存钥匙

手动加自定义请求头 `cache-content: hellly`（原图逐字三个 l，是否笔误不可辨 [?]），返回 200 + `{"authString":null,"id":999,"username":"zhangyu"}`（authString 为 null 是方法没赋值，非故障）。因 key 含 `#httpServletRequest.getHeader("cache-content")`，**改请求头值即换 key → 必然未命中 → 方法体重执行打印"方法执行"**——这就是与前端约定的"通过随机字符串方式拿当前数据库实际值，而不命中缓存"的落地形态。

## 六、Redis 数据类型课堂口径（会话转写+教师总结）

教师板书五连（场景导向）：

| 类型 | 一句话场景 |
|:---|:---|
| string | 字符串；计数器 |
| list | 链表，**栈/消息队列** |
| set | 无序**去重** |
| zset | 优先级、有序，排行榜/**热点榜**（set 重排列） |
| hash | 对象属性 |
| stream | 事件流/消息队列 |

> 课堂原话串：消息请求积压——所有缓存方案**都是保护数据库不被大量访问**。完整类型体系（含 Bitmap/Geo/JSON/概率型结构等扩展类型与选型表）见会话原文（已归档），复习以 [Redis 面试专题](<../通用八股/专题复习/Redis 面试专题.md>) 与本表为准。

## 七、课堂作业与遗留

- 三注解各写一遍：@Cacheable 按 queryKey 缓存查询结果；@CachePut 双写；@CacheEvict 在更新方法上清缓存（对比 beforeInvocation=true/false 抛异常时的差异）。
- SpEL 练习：key 用 `#p0 + #root.methodName`；unless 配 `#result == null`；condition 配 `#root.args[0].length() > 2`。
- 进阶：换成 RedisCacheManager 后，用 redis-cli `KEYS *` 观察 key 的实际形态（前缀、序列化）。
- 遗留：104506 的请求归属与 authString 灰显语义不可辨 [?]；113339 的 `hellly` 是否笔误 [?]。
- 承接：Redis 底层数据结构（SDS/quicklist/dict/skiplist/intset/listpack）与命令集见 [Redis底层数据结构详解](<../通用八股/专题复习/Redis底层数据结构详解.md>) 与 [Redis 命令速查](<../通用八股/专题复习/Redis 命令速查.md>)；持久化与三大问题见 [Redis 面试专题](<../通用八股/专题复习/Redis 面试专题.md>)。

## 附：截图清单（9 张 → 8 张唯一，转写后已删）

- **102625**：Spring Cache 组件全景表（Cache/CacheManager/三注解/开关/keyGenerator/serialize）。
- **102627/102633**：三注解主要参数表（value/key/condition/allEntries/beforeInvocation/unless）。102633 与 102627 MD5 相同，为重复张贴。
- **102638**：Cache SpEL available metadata 表（root object 6 行 + evaluation context 2 行）。
- **103241**：TestService 空壳方法（造缓存实验现场）。
- **103710**：CacheTestController（/cache/queryMy 入口）。
- **104506**：form-data 传参 404 实录（第一坑）。
- **113339**：Apifox 自定义 header cache-content 换 key 取真实值（200 实录，端口 8082）。
- **113743**：@Cacheable 终版注解（SpEL 拼 header 进 key）。

> 转写说明：102627 原图两处笔误已订正（beforeInvocation/false）；各 IDE 图 1-3 行滚出视口属正常裁切；`0个用法`/地球图标/代码透镜均为 IDE 叠加信息非源码。
