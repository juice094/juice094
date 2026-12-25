这份笔记为你量身定制，不仅包含**代码骨架**和**配置细节**，还把咱们今天踩过的坑以及**企业生产环境的真实做法**串联了起来。晚上复习或课上发给学生，直接拿这份即可。

---

# 📘 微服务间通讯实战（Nacos + OpenFeign）复习与操作指南

## 一、 架构设计规范（生产环境第一准则）
在企业生产环境中，微服务绝不是单独存在的，必须遵循以下工程规范：
1. **公共模块（micro-common）**：跨服务传递的实体类（如 `Member`）、统一返回结果、工具类（如 `JWTUtil`）必须抽离到 common 模块，供所有微服务依赖，**严禁每个服务自己写一份 DTO**。
2. **统一依赖管理**：微服务父工程必须引入 `spring-cloud-dependencies` 和 `spring-cloud-alibaba-dependencies` 的 BOM，**子模块引入 Nacos 或 Feign 依赖时坚决不写 `<version>`**，由父工程统一管控，防止版本冲突。

---

## 二、 核心代码手敲指南（三步走）

### 第 1 步：服务提供者（micro-auth）
在 `micro-auth` 中，只需像写普通 Web 接口一样暴露服务。

```java
@RestController
@RequestMapping("/auth")
public class MicroController {

    // 生产环境注意：严禁乱用 @RequestBody，GET 和 POST 传参方式不同
    @PostMapping("/query")
    public Member queryMyID(@RequestBody Member member) {
        member.setId(1001L); // 模拟业务处理
        return member;
    }
}
```

### 第 2 步：服务消费者（micro-baodan）
**1. 声明 Feign 客户端（接口契约）**
*⚠️ 避坑指南：`@FeignClient(name="micro-auth")` 在同一个项目中**只能出现一次**。如果两个接口都写了相同的 name，会报 `BeanDefinitionOverrideException` 冲突。*
```java
@FeignClient(name = "micro-auth") // 服务名必须和提供者一致
public interface MemberFeignClient {
    
    @PostMapping("/auth/query")
    Member getMemberId(@RequestBody Member member); // 传对象必须加 @RequestBody
    
    @GetMapping("/member/{id}")
    Member getMember(@PathVariable("id") Long id); // 路径参数必须加 @PathVariable
}
```

**2. 发起调用**
```java
@RestController
@RequestMapping("/baodan")
public class BaodanController {
    
    private final MemberFeignClient memberFeignClient;
    
    // 推荐使用构造器注入，生产环境更安全，避免循环依赖
    public BaodanController(MemberFeignClient memberFeignClient) {
        this.memberFeignClient = memberFeignClient;
    }

    @PostMapping("/querybaodan")
    public String queryMyBaodan(@RequestBody Member member) {
        // 核心：本地调用接口，底层自动发起 HTTP 请求
        Member m = memberFeignClient.getMemberId(member); 
        return m != null ? m.getId() + "" : "调用失败";
    }
}
```

### 第 3 步：启动类扫描
消费者启动类必须包含：
```java
@EnableDiscoveryClient // 注册到 Nacos
@EnableFeignClients    // 开启 Feign 扫描
@SpringBootApplication
public class MicroBaodanApplication { ... }
```

---

## 三、 环境与配置避坑指南（你的真实踩坑记录）

### 坑点 1：Nacos 占用了 8080 端口
*   **现象**：启动 `micro-auth` 时报 `Port 8080 was already in use`。
*   **原因**：Nacos 3.x 默认使用 8080 提供控制台服务。
*   **生产建议**：微服务端口应避开中间件的默认端口。我们已将 `micro-auth` 改为 `8082`。

### 坑点 2：Nacos 2.x/3.x 的 gRPC 通信
*   **现象**：Nacos 控制台能打开，但服务一直注册失败报 `Client not connected`。
*   **原因**：Nacos 2.x 之后除了 8848 的 HTTP 端口，还需要 **9848 (gRPC 注册通道)** 和 **9849 (集群同步)** 端口。
*   **生产建议**：云服务器安全组、本机防火墙必须同时放行这三个端口。

### 坑点 3：Docker 容器化网络问题
*   **现象**：代码在 IDEA 里跑得好好的，打进 Docker 后互相调不通。
*   **原因**：Docker 容器内的 `127.0.0.1` 指的是容器自己，连不到宿主机的 Nacos。
*   **生产建议**：使用 Docker Compose 创建自定义网络 `micro-net`，容器间通过服务名（如 `nacos:8848`）互相通信。通过环境变量 `SPRING_CLOUD_NACOS_DISCOVERY_SERVER_ADDR=nacos:8848` 覆盖配置。

### 坑点 4：跨服务 JSON 反序列化后强转自定义类型（10-27 课堂实证）
*   **现象**：被调方 `@RequestBody Map<String, Object> map` 收到参数后 `(Member) map.get("user")` 直接强转，运行期转换异常。
*   **原因**：跨服务传参经 JSON 反序列化进 Map，值实际是 `LinkedHashMap`，不是自定义类型（泛型擦除）。
*   **解决**：`JSON.parseObject(JSON.toJSONString(map.get("user")), Member.class)` 二次序列化安全转换。

### 坑点 5：同名 Feign 接口 Bean 冲突（10-27 课堂口径）
*   **现象**：启动报 `The bean 'micro-auth.FeignClientSpecification' could not be registered`。
*   **原因**：代码里写了两个 `@FeignClient(name = "micro-auth")` 接口。
*   **解决**：同一微服务只能有一个 Feign 接口，把方法合并到一个接口里。多个服务都要调同一个服务时，按生产规范抽 `micro-api` 模块（纯接口 + DTO 共享）。

### 坑点 6：传对象漏 `@RequestBody`（10-27 课堂口径）
*   **现象**：Feign 调用不报错，对面收到的对象字段全空。
*   **原因**：Feign 接口方法或 Controller 形参漏写 `@RequestBody`。
*   **解决**：传对象必加 `@RequestBody`；GET 请求传对象必须加 `@SpringQueryMap`。

### 坑点 7：Feign 调用返回 404 的系统排查（11-02 课堂口径）
*   **本质**：请求**成功到达了目标服务**，但目标服务内部的 `HandlerMapping` 找不到匹配的 Controller 方法。不是“服务没连上”，别先去查网络和注册。
*   **排查关键**：先让 Feign 把**真实请求 URL** 打出来，再逐层比对。

| 顺序 | 检查项 | 操作 |
|:---|:---|:---|
| 1 | 日志埋点 | 开启 `feign.logger.level=FULL`，拿到真实请求 URL |
| 2 | 路径比对 | 真实 URL 路径 vs 服务端 `context-path + @RequestMapping + @PostMapping`，检查前缀、大小写、斜杠 |
| 3 | 服务可达 | `curl` 直连真实 URL（含 Header/Body），判断是 Feign 侧还是服务端侧问题 |
| 4 | POST 专属 | 补 `consumes = APPLICATION_JSON_VALUE`，确认 Encoder 正常 |
| 5 | 注册/网关 | 服务名大小写一致、已注册；如经网关，检查路由规则 |

*   **两条根因分支**（按第 1、2 步结果直接分流，不要盲目全查）：
    *   真实 URL 与预期**不一致** → 问题锁定在 Feign 的路径拼接或 `RequestInterceptor`。
    *   真实 URL **完全正确但仍 404** → 问题出在服务端注册/路由配置，或 `Content-Type` 缺失导致 `HandlerMapping` 跳过该 handler。

---

## 四、 Apifox 测试验证清单
**环境选择**：`Micro-Baodan 服务 (localhost:8081)`

1. **对象传过去 & 传回来（核心业务）**
   *   **接口**：`POST /baodan/querybaodan`
   *   **Body**：`{"id": 1, "username": "zhangsan"}`
   *   **预期**：返回 `1001`（如果报 400，检查是否选了 JSON 格式，且双引号是否正确）。
2. **无参 GET 调用**
   *   **接口**：`GET /baodan/auth-hello`
   *   **预期**：`baodan -> hello`
3. **路径参数传参**
   *   **接口**：`GET /baodan/member/888`
   *   **预期**：`{"id":888,"username":"member-888","authString":null}`

---

## 五、 生产环境进阶与面试拓展
*   **超时与重试**：Feign 默认超时时间很短（1秒），网络波动容易失败。生产环境通常在 YML 中配置：
    ```yaml
    spring:
      cloud:
        openfeign:
          client:
            config:
              default:
                connectTimeout: 5000 # 连接超时 5 秒
                readTimeout: 5000    # 读取超时 5 秒
    ```
*   **熔断降级**：如果 Auth 服务挂了，Baodan 不能一直死等，需要引入 Sentinel 或 Resilience4j 进行熔断，直接返回兜底数据（Fallback）。
*   **日志追踪**：微服务链路很长，生产环境通常会集成 **SkyWalking** 或 **Micrometer Tracing**，生成一个全局的 `TraceId` 串起 Baodan 和 Auth 的日志，方便排查 Bug。

*(建议晚上敲代码时，严格按照上述的结构自己写一遍，遇到报错先看 `console` 日志里的 `Caused by`，一定能定位到原因！)*
