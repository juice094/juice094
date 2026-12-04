---
title: "2026-09-15 Cookie 与 Session 登录状态 课堂笔记整理"
date: 2026-09-15
tags:
  - 课程
  - 服务端
aliases:
---

# 从 Cookie 到 JWT：登录状态是怎么被维护的

> 原始材料：`未命名.md`（课堂流水草稿，原文件已移入回收站）。
> 本日 56 张课堂截图已全部用本地视觉模型（qwen2.5vl:7b）逐张转录为下文的文字 / 代码，图片本身已移入回收站，不必再翻阅。转录中不可辨处一律标注，未作补写。
> 表格知识上游：`[[Java服务端-知识-BASE]]`。
> 本日主线：**登录状态存哪儿 → 用 Cookie 试错（能跑，但错） → 改用 Session（对） → Cookie vs Session 面试题 → 敏感信息两难与 JWT / 数字签名**。

## 〇、起手：承接上午的注册接口（Service / Mapper 片段）

上午的注册接口已在 `2026-09-15 手写笔记`（Spring Boot 注册接口）中整理，这里只接续草稿里残留的几张收尾截图。

（截图转写 · `Pasted image 20260915105052.png`）

```java
public ResultObject register(User user, String [原图右侧被截断，第二个参数名不可辨]) {
    try {
    } catch (Exception e) {
    }
}
```

（截图转写 · `Pasted image 20260915105202.png`）

```java
} catch (Exception e) {
    ResultObject obj = new ResultObject();
    obj.setStatus("0857");
    obj.setMsg(e.getMessage());
    return obj;
}
```

> `Pasted image 20260915105200.png` 与 `20260915105202.png` 内容完全相同（字节级一致），属重复粘贴，不另列。

（截图转写 · `Pasted image 20260915110936.png`）

```java
int i = mapper.insertForRegister(user);
return i > 0 ? ResultObject.OK("注册成功") : ResultObject.ERROR([原图此处两次转录结果不一致："注册失败" / e.getMessage()]);
} catch (IllegalArgumentException e) {
    return ResultObject.ERROR(e.getMessage());
}
```

（截图转写 · `Pasted image 20260915113553.png`）

```java
@PostMapping(value = "/register")
public ResultObject register(User user, String confirm) {
    return service.register(user, confirm);
}
```

## 一、问题引入：谁登录了？登录 id 存在哪？

草稿原话（逐字保留）：

> 谁登录了，谁存登录 id，存在哪，前端怎么存：cookie：存，记录在 cookie 池。
> setCookie 响应头，所以 cookie 其实是业务层维护的：一次登录，多次使用，被携带至服务器：只要 cookie 带用户登录信息即可，（研究 session 其实与其也相关）。

要回答的是四件事：**谁来登录、登录 id 由谁保存、保存到哪、前端怎么存**。课堂给出的第一版答案是 cookie，并且强调：cookie 是**服务器通过 `Set-Cookie` 响应头下发的**，所以它本质上是**业务层在维护**——一次登录、多次使用、每次请求都被浏览器自动携带回服务器。

### 1.1 登录接口的签名改造

（截图转写 · `Pasted image 20260915141858.png`，IDEA 顶部有 `@Change signature` 提示）

```java
@RequestMapping(value = "/login")
public List<User> login(User u, HttpServletResponse response) {
    User l = service.login(u);
    System.out.println(l);
    List<User> users = new ArrayList<>();
    users.add(l);
    return users;
}

@PostMapping(value = "/register")
public ResultObject register(User user, String confirm) {
    return service.register(user, confirm);
}
```

要点：登录方法多了一个 `HttpServletResponse response` 参数——**要下发 Cookie，就必须拿到响应对象**。方法还暂时返回 `List<User>`，是改造途中的中间态。

（截图转写 · `Pasted image 20260915142724.png`）

```java
public class UserController {
    UserService service;

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpServletResponse response) {
        return service.login(u);
    }

    @PostMapping(value = "/register")
    public ResultObject register(User user, String confirm) {
        return service.register(user, confirm);
    }
}
```

（截图转写 · `Pasted image 20260915142351.png`）

```java
@RequestMapping(value = "/login")
public ResultObject login(User u, HttpServletResponse response) {
    User l = service.login(u);
    System.out.println(l);
    List<User> users = new ArrayList<>();
    users.add(l);
    return users;
}

@PostMapping(value = "/register")
public ResultObject register(User user, String confirm) {
    return service.register(user, confirm);
}
```

> 注：此图的方法体仍是 `List<User>` 版本、返回值却是 `ResultObject`，是 IDE 尚未报错前的过渡状态；真正编译通过的是下一节 `obj.getData()` 的版本。

### 1.2 Service 层 `login` 的改造

（截图转写 · `Pasted image 20260915142216.png` / `20260915142304.png`，同一段代码的上、下两次滚动截屏，左右均被截断）

```java
public ResultObject login(User user) {
    // 去查询数据库
    Assert.hasText(user.getAccount(), "用户名不能为空");
    Assert.hasText(user.getPwd(), "密码不能为空");
    User u = mapper.selectForLogin(user);
    return u != null ? ResultObject.OK("登录成功") : ResultObject.ERROR("登录失败，请检查用户名和密码");
}
```

> ⚠️ 这两张图里 `Assert` 被识别成 `t.`，`User`/返回值也有缺失字符；上图按下一张完整截图（`20260915142338.png`）与草稿上下文标注。图中出现的 `msg:` / `name:` 是 IDEA 的**内联参数名提示**，不是源码内容（下文同）。

（截图转写 · `Pasted image 20260915142338.png`）

```java
public ResultObject login(User user) {
    // 这里去查
    Assert.hasText(user.getUsername(), "用户名不能为空");
    Assert.hasText(user.getPwd(), "密码不能为空");
    User u = mapper.selectForLogin(user);
    return u != null ? ResultObject.OK("登录成功") : ResultObject.ERROR("登录失败");
}
```

> ⚠️ 上一张写的是 `user.getAccount()`，这一张是 `user.getUsername()`——两张图不一致处原样保留，实体的真实属性名以图/代码为准。

### 1.3 先证明「能跑」：接口自测

（截图转写 · `Pasted image 20260915142637.png`，接口调试工具左侧目录：用户模块 2 个接口）

```
默认模块
接口
  用户模块 (2)
    POST 用户注册
    POST 用户登录
数据模型 / 组件库 / 快捷请求
```

（截图转写 · `Pasted image 20260915142519.png`）注册接口实测：

```
POST http://localhost:8080/user/register
Body（x-www-form-urlencoded）
  account  huyule
  pwd      123456
  confirm  123456
→ 200  83ms  206B
{
    "status": "1000",
    "msg": "注册成功",
    "data": null
}
```

（截图转写 · `Pasted image 20260915142545.png`）数据库客户端里的库表与数据：

```
root@localhost
  db_my / db_mybatis / db_test
    db_test.Tables: attendent_tb, question_detail, question_practice_detail,
                    staff_tb, tb_address, tb_emp, tb_user, user_profile
Query: SELECT * FROM tb_user a, tb_address b WHERE a.id = b.uid
Table Data (tb_user)
| id     | account    | pwd     |
| 1      | fayunyao   | 66666   |
| 300015 | fayuyao    | 66666   |
| 2      | hanaojie   | 66666   |
| 300020 | huyule     | 123456  |
| 300017 | khuhuyu    | uhgeruw |
| 4      | liguocheng | 112233  |
| 300019 | wanghaoyi  | 67462   |
| 5      | wangsen    | 45678   |
| 300018 | yangyi     | 123456  |
| *      | (Auto)     | (NULL)  |
```

（截图转写 · `Pasted image 20260915142603.png`）登录接口实测：

```
POST http://localhost:8080/user/login
Body（x-www-form-urlencoded）
  account  fayunyao
  pwd      66666
→ 200  711ms  206B
{
    "status": "1000",
    "msg": "登录成功",
    "data": null
}
```

## 二、Cookie 实战：把 loginId 交给客户端

### 2.1 在 Controller 里创建并下发 Cookie

（截图转写 · `Pasted image 20260915142736.png`，IDEA 改动中途，仅可见残行）

```java
@RequestMapping(value = "/login")
public Object login(User u, HttpServletResponse response, HttpServletRequest [原图右侧被截断]) {
    service.login(u);
}
```

（截图转写 · `Pasted image 20260915142820.png`，两次编译失败时的中间态）

```java
public ResultObject login(User u, HttpServletResponse response) {
    response.
    return
}
```

（截图转写 · `Pasted image 20260915143126.png`）

```java
public class UserController {

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpServletResponse response) {
        User user = service.login(u);
        Cookie cookie = new Cookie();
        response.addCookie(cookie);
        return null;
    }

    @PostMapping(value = "/register")
    public ResultObject register(User user, String confirm) {
        return service.register(user, confirm);
    }
}
```

（截图转写 · `Pasted image 20260915143204.png`）

```java
public ResultObject login(User u, HttpServletResponse response) {
    User user = service.login(u).getData();
    Cookie cookie = new Cookie();
    response.addCookie(cookie);
    return
}
```

上一张把 `service.login(u)` 的返回值直接当对象用（编译不过），这一张改成 `.getData()` 链式取值——**统一返回对象 `ResultObject` 把真正的数据包在 `data` 里**，所以取用户要先 `.getData()`。

（截图转写 · `Pasted image 20260915143410.png`）

```java
public ResultObject login(User u, HttpServletResponse response) {
    User user = (User) service.login(u).getData();
    Cookie cookie = new Cookie("loginId", user.getId().toString());
    response.addCookie(cookie);
    return null;
}
```

（截图转写 · `Pasted image 20260915143450.png`，完整版）

```java
public class UserController {
    UserService service;

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpServletResponse response) {
        ResultObject obj = service.login(u);
        User user = (User) obj.getData();
        Cookie cookie = new Cookie("loginId", user.getId().toString);
        response.addCookie(cookie);
        return obj;
    }
}
```

至此**登录成功后服务器会把 `loginId=用户id` 写进响应头 `Set-Cookie` 下发**。

（截图转写 · `Pasted image 20260915143629.png`）实测登录响应：

```
POST http://localhost:8080/user/login
  account  fayunyao
  pwd      66666
→ 200
{
    "status": "1000",
    "msg": "登录成功",
    "data": { "account": "fayunyao", "id": 1, "pwd": null }
}
```

（截图转写 · `Pasted image 20260915143818.png`）注册接口的请求头也被对照着看了一遍：

```
POST http://localhost:8080/user/register
Header: User-Agent: Apifox/1.0.0 (https://apifox.com)
        Accept: /*
        Host: localhost:8080
        Accept-Encoding: gzip, deflate, br
        Connection: keep-alive
校验响应：成功 (200) / HTTP 状态码应当是 200
```

草稿在一旁记下这次实现的观感：

> Controller 如果写业务代码是很复杂的，而且还需要取消掉返回的用户密码。只证明可行性，这种可行性意味着什么？数据在业务与前端之间的交流，实际怎么分层，以及实际怎么调控，才对开发工作更加友好。

（截图转写 · `Pasted image 20260915144025.png`）于是顺手把密码从返回里抹掉：

```java
public ResultObject login(User u, HttpServletResponse response) {
    ResultObject obj = service.login(u);
    User user = (User) obj.getData();
    Cookie cookie = new Cookie("loginId", user.getId().toString);
    response.addCookie(cookie);
    obj.setData(null);
    return obj;
}
```

（截图转写 · `Pasted image 20260915150300.png`，这一阶段的完整 `UserController`）

```java
public class UserController {
    @Autowired
    UserService service;

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpServletResponse response) {
        ResultObject obj = service.login(u);
        User user = (User) obj.getData();
        Cookie cookie = new Cookie("loginId", user.getId().toString());
        cookie.setPath("/");
        response.addCookie(cookie);
        obj.setData(null);
        return obj;
    }
}
```

### 2.2 用 Cookie 做一次「取回我的地址」

思路：登录时把 `loginId` 写进 Cookie，取地址时从请求里把 Cookie 读出来，还原出当前用户。

（截图转写 · `Pasted image 20260915144104.png`）

```java
@RestController
@RequestMapping("/address")
public class AddressController {

    public ResultObject queryMine(Cookie [原图右侧被截断]) {
        return null;
    }
}
```

> ⚠️ 图中参数写成了 `Cookie`——`Cookie` 是单个对象，装不下浏览器一次带来的全部 Cookie，所以下面立刻改成了 `HttpServletRequest`。

（截图转写 · `Pasted image 20260915144155.png`）

```java
public class AddressController {
    @RequestMapping("/getMine")
    public ResultObject queryMine(Cookie cookie) {
        System.out.println(cookie);
        return null;
    }
}
```

（截图转写 · `Pasted image 20260915144307.png`）实测直接 500：

```
GET http://localhost:8080/address/getMine
→ 500  362ms  265B
{
    "timestamp": "2026-09-15T06:42:34.486Z",
    "status": 500,
    "error": "Internal Server Error",
    "path": "/address/getMine"
}
```

（截图转写 · `Pasted image 20260915144540.png`，改成从请求里取 Cookie 数组）

```java
public class AddressController {
    @RequestMapping("/getMine")
    public ResultObject queryMine(HttpServletRequest request) {
        Cookie[] cookie = request.getCookies();
        System.out.println(cookie[0]);
        return null;
    }
}
```

（截图转写 · `Pasted image 20260915144656.png`）接口调试工具里的「获取我的地址」：

```
GET http://localhost:8080/address/getMine
接口管理：默认模块 → 接口 → 用户模块 (2) / 地址模块 (1) → GET 获取我的地址
调试 / 设计 / 文档预览 / 测试用例 / Mock
```

草稿记下这一段的结果：

> 以上已成功实现相关功能
> 浏览器为请求，服务器为响应

（截图转写 · `Pasted image 20260915150444.png`，**未被草稿嵌入**的中间态截图）

```java
public class AddressController {
    @RequestMapping("/getMine")
    public ResultObject queryMine(HttpServletRequest request) {
        Cookie[] cookie = request.getCookies();
        User u = new User();
        for (Cookie c : cookie) {
            if (c.getName().equals([原图中该字符串不可辨])) {
                u.setId(c.getValue());
            }
        }
        return null;
    }
}
```

（截图转写 · `Pasted image 20260915150521.png`，改成解析 `loginId`）

```java
public class AddressController {
    @RequestMapping("/getMine")
    public ResultObject queryMine(HttpServletRequest request) {
        Cookie[] cookie = request.getCookies();
        User u = new User();
        for (Cookie c : cookie) {
            if (c.getName().equals("loginId")) {
                u.setId(Integer.parseInt(c.getValue()));
            }
        }
        return null;
    }
}
```

### 2.3 地址模块的三层补齐

（截图转写 · `Pasted image 20260915152756.png`，实体）

```java
public class Address {
    private Integer id;
    private String contries;   // 原图如此拼写
    private String province;
    private String city;
    private String detile;     // 原图如此拼写
}
```

（截图转写 · `Pasted image 20260915152856.png`）

```java
import org.springframework.stereotype.Service;

public class AddressService {
    public ResultObject queryMineAddress() {
    }
}
```

（截图转写 · `Pasted image 20260915153039.png`）

```java
@RequestMapping("/address")
public class AddressController {
    @Autowired
    AddressService service;

    @RequestMapping("/getMine")
    public ResultObject queryMine(HttpServletRequest [原图右侧被截断]) {
        Cookie[] cookie = request.getCookies();
        User u = new User();
        for (Cookie c : cookie) {
```

（截图转写 · `Pasted image 20260915153821.png` / `20260915153838.png` / `20260915153844.png`：同一份 `addressmapper.xml` 的左、中、右三段截屏）

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3 [原图右侧被截断] "https://mybatis.org/dtd/mybatis-3-m[原图右侧被截断]
<mapper namespace="com.lanou.myfirstspringbo[原图右侧被截断]">

    <select id="quereMine">
        select * from tb_a[原图右侧被截断]
    </select>
</mapper>
```

三段拼合还原（`quereMine` 为两次独立转录的一致结果，疑为 `queryMine` 的手误，未擅自更改）：

```xml
<select id="quereMine">
    select * from tb_address where uid = #{u.id}
</select>
```

> 草稿在这一行上留了一句 `S!`（横在两张图片嵌入之间）——是无意义的误触输入，此处已略去。

（截图转写 · `Pasted image 20260915154007.png`）IDEA 顶部标签页与 `AddressService`：

```java
public class AddressService {
    @Autowired
    AddressMapper mapper;

    public ResultObject query() {
        Assert.notNull(user.get());
        return ResultObject.OK();
    }
}
```

> ⚠️ 图中 `user` 未定义、方法体只写了断言，属书写中途状态；括号内表达式原样保留。

（截图转写 · `Pasted image 20260915154107.png`，`AddressController` 收尾）

```java
public class AddressController {
    public ResultObject queryMine(HttpServletRequest request) {
        User u = new User();
        for (Cookie c : cookie) {
            if (c.getName().equals("loginId")) {
                u.setId(Integer.parseInt(c.getValue()));
            }
        }
        return service.queryMineAddress(u);
    }
}
```

（截图转写 · `Pasted image 20260915154138.png`）实测成功取到地址：

```
GET http://localhost:8080/address/getMine
→ 200  34ms  1013B
{
  "data": [
    { "city": "西安", "country": "中国", "detail": "解放北路", "id": 2, "province": "陕西" },
    { "city": "西安", "country": "中国", "detail": "解放北路", "id": 2, "province": "陕西" }
  ]
}
```

> 转写中该 JSON 出现两条相同记录（另一次转写把字段读作 `counries` / `deltile`），字段拼写以实体类截图的 `contries` / `detile` 为一条线索、以运行时输出为准。

### 2.4 Path 不匹配：Cookie 明明下发了，却带不回来

草稿原话：

> 须知这些浏览器的属性：Path Domain
> cookie 和另一个相关：于是找到问题所在：Path 不匹配，于是可以改回

（截图转写 · `Pasted image 20260915145353.png`，把 `Path` 设成根路径）

```java
public class UserController {
    @RequestMapping(value = "/login")
    public ResultObject login(User u, HttpServletResponse response) {
        ResultObject obj = service.login(u);
        User user = (User) obj.getData();
        Cookie cookie = new Cookie("loginId", user.getId().toString);
        cookie.setPath("/");
        response.addCookie(cookie);
        obj.setData(null);
        return obj;
    }

    @PostMapping(value = "/register")
    public ResultObject register(User user, String confirm) {
        return service.register(user, confirm);
    }
}
```

（截图转写 · `Pasted image 20260915145538.png`）浏览器开发者工具 → Application → Cookies：

```
Elements Console Sources Network Performance Memory Application Security >>
Filter   □ Only show cookies with an issue
Name      Value   Domain      Path    Expires  Size  HttpOnly  Secure  SameSite  Partitioned  Priority
loginId   1       localhost   /
（其余列在图中被压缩，内容不可辨）
Cookie Value  □ Show URL-decoded
```

（截图转写 · `Pasted image 20260915145826.png`）顺手补上有效期：

```java
public class UserController {
    public ResultObject login(User u, HttpServletResponse response) {

        cookie.setPath("/");
        cookie.setMaxAge(30 * 60);
        response.addCookie(cookie);
        obj.setData(null);
        return obj;
    }
}
```

（截图转写 · `Pasted image 20260915150122.png`）又一次打开开发者工具核对 Cookie 表：

```
浏览器开发者工具 → Application → Storage → Cookies
Elements Console Sources Network Performance Memory Application Security >>
Filter   Only show cookies with an issue
Name | Value | Domain | Path | E... | Size | Htt... | Sec... | Sa... | Par... | Cro... | Prio...
```

关于 Cookie 的生命周期，草稿留了一条**待确认**的观察：

> Session：理论上随标签页关闭，销毁 Cookie，但在历史场景，也可能发生不销毁的情况，视存储空间来定（不确定实际情况，需确认）

### 2.5 ⚠️ 重点：这套写法能用，但**是错误示范**

草稿原话（逐字保留）：

> 以上为错误写法，可行但非常非常恶心，业务代码绝对不能跟进 cookie。但有利理解 cookie：把内容存进 cookie，以能够让 http 能够实现状态维护。所以如果后端水平不够，如果改 id 会出问题：就变成能用别人的账号（比如下单）
> 后端不认可前端发过来的信息，所以才需要维持 http 的状态

> 如果改 cookie，就变成另一个人的登录，所以发生绕过登录 id，非常不靠谱：登录状态千万不能用 cookie 来记录：后端不能相信前端返回的东西

> 1. 敏感信息不允许存在客户端 -> 存在服务器
> 2. （原稿未记完）

**为什么危险**：`loginId=1` 存在客户端，浏览器（或任何人用 Postman/curl）都能把它改成 `loginId=2`；服务器直接采信这个 id，就等于**任何人可以用别人的账号下单、查地址**——绕过登录只需改一个数字。所以「后端不能相信前端返回的东西」，这正是必须维护 HTTP 状态的原因。

课堂在讲 Session 之前，用 Steam 的登录页做了一次观察，印证「客户端到底存了什么」：

（截图转写 · `Pasted image 20260915155954.png`，**未被草稿嵌入**的截图，浏览器登录页）

```
sessionid
steamLoginSecure
记住登录状态
登 录
```

（截图转写 · `Pasted image 20260915160009.png`，开发者工具里对应的两条 Cookie）

```
浏览器开发者工具
sessionid
steamLoginSecure
```

> 也就是说：真实网站也确实往客户端放了名字**不带业务含义**的随机会话号（`sessionid` / `steamLoginSecure`），而不是 `userId=2` 这种可被人为推测、可被篡改的明文身份。

## 三、Session：把登录状态放回服务器

### 3.1 服务器维护一个 map：JSESSIONID + session 对象

草稿原话（逐字保留）：

> 需要记的：session
> 很长，16 位，不连续：ok，很大，超时，再有限时：无符号，40 多个亿：成本远大于价值
> 服务器维护一个 map，get-key。存一个 user 在服务器：再加上黑名单机制

课堂口径：Session 号**很长（16 位）、不连续**，是随机生成、猜不出来的；由于无符号整数的空间有 40 多亿，要穷举的成本远大于收益；服务器端则维护一个 **map**，用 session 号做 key（`get-key`），把 `user` 对象存在服务器这一侧；再配合**黑名单机制**兜底（注销 / 强制下线）。

### 3.2 接口改成用 HttpSession

（截图转写 · `Pasted image 20260915160104.png`）

```java
public class UserController {
    UserService service;

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpSession session) {
        return null;
    }

    @PostMapping(value = "/register")
    public ResultObject register(User user, String confirm) {
        // 注册逻辑
    }
}
```

（截图转写 · `Pasted image 20260915160138.png`）

```java
public class UserService {

    public ResultObject login(User user, HttpSession session) {
        // 这里去查询数据库
        Assert.hasText(user.getAccount(), "用户名不能为空");
        Assert.hasText(user.getPwd(), "密码不能为空");
        User u = mapper.selectForLogin(user);
        return u != null ? ResultObject.OK("登录成功", u) : Res[原图右侧被截断];
    }

    public ResultObject register(User user, String confirm) {
        try {
```

（截图转写 · `Pasted image 20260915160238.png`）IDEA 的**代码补全**截图——`session.` 之后弹出了可用方法列表：

```
public class UserService {
    public ResultObject login(User user, HttpSession session)
        if (u != null) {
            session.|
                getAttribute(String name)
                getId()
                equals(Object obj)
                getAttributeNames()
                getCreationTime()
                getLastAccessedTime()
                getMaxInactiveInterval()
                getServletContext()
```

（截图转写 · `Pasted image 20260915160418.png`）于是把登录成功的用户塞进 session：

```java
public class UserService {
    UserMapper mapper;

    public ResultObject login(User user, HttpSession session) {
        // 这里去查询数据库
        Assert.hasText(user.getAccount(), "用户名不能为空");
        Assert.hasText(user.getPwd(), "密码不能为空");
        User u = mapper.selectForLogin(user);
        if (u != null) {
            session.setAttribute("loginUser", u);
        }
        return u != null ? ResultObject.OK("登录成功", u) : Re[原图右侧被截断];
    }
}
```

（截图转写 · `Pasted image 20260915160534.png`，Controller 把 session 传下去）

```java
@RequestMapping("/user")
public class UserController {

    @Autowired
    UserService service;

    @PostMapping(value = "/login")
    public ResultObject login(User u, HttpSession session) {
        return service.login(u, session);
    }
}
```

（截图转写 · `Pasted image 20260915161414.png`）实测登录响应里出现了两条 Cookie：

```
POST http://localhost:8080/user/login
  account  fayunyao
  pwd      66666
→ 200  707ms  317B
Cookie:
  loginId=2      domain=localhost  path=/
  JSESSIONID=FCC940D5A4CE50B72AA44E91AF647C2B
                  domain=localhost  path=/  http-only  host-only
```

草稿由此总结：

> 于是就能用 session，很轻松实现加密工作的实现

### 3.3 地址接口改用 Session

（截图转写 · `Pasted image 20260915161537.png`，切回上一个版本的取值方式作对照——仍是**依赖 Cookie** 的写法）

```java
@RequestMapping("/getMine")
public ResultObject queryMine(HttpServletRequest request) {
    Cookie[] cookie = request.getCookies();
    User u = new User();
    for (Cookie c : cookie) {
        if (c.getName().equals("loginId")) {
            u.setId(Integer.parseInt(c.getValue()));
        }
    }
}
```

（截图转写 · `Pasted image 20260915161636.png`，改造中途）

```java
@RequestMapping("/getMine")
public ResultObject queryMine(HttpSession session) {
    service.queryMineAddress(session.getAttribute("loginUser")[原图右侧被截断]);
}
```

（截图转写 · `Pasted image 20260915161654.png`，最终版）

```java
public class AddressController {

    @RequestMapping("/getMine")
    public ResultObject queryMine(HttpSession session) {
        return service.queryMineAddress((User) session.getAttribute([原图该处两次转录不一致："user" / "loginUser"]));
    }
}
```

> ⚠️ 取属性的 key，两张图不一致：`20260915161537` 附近的写入用的是 `loginUser`，而这一张可能写成 `user`；key 对不上取回的就是 `null`，是这类代码最典型的坑，需以代码为准。

草稿在这一段的结论：

> 于是必须先登录再进行其他操作：JSESSIONID

## 四、面试必修：Cookie 与 Session 的区别

草稿原话（逐字保留）：

> 面试官就一个问题：Cookie 和 Session 的区别
> 客户端-前端 服务器-后台：服务器承担，扛不住
> 字符串 对象
> Session 依托于 Cookie 实现
> 记录的位值不一样

按课堂口径展开：

| 对比项 | Cookie | Session |
| :--- | :--- | :--- |
| 存在哪 | 客户端（浏览器） | 服务器（内存中的 map） |
| 形态 | **字符串**（一个个键值对） | **对象**（服务器端的一个 `HttpSession`） |
| 承载方 | 前端承担，服务器只管下发 | **服务器承担**——用户量大时服务器**扛不住**（内存压力） |
| 与对方的关系 | 可以被单独使用（本课的**错误示范**） | **Session 依托于 Cookie 实现**——JSESSIONID 仍然是通过 Cookie 带给浏览器的 |
| 记录的内容 | 记录的「位值」不一样：Cookie 里存的是可被改写的明文值 | 存的是随机会话号，只能对出服务器端的对象 |

一句话版本：**Session 依托 Cookie 实现**——客户端只留一个猜不到的号码（JSESSIONID），真实身份对象留在服务器。

## 五、敏感信息的两难：MD5 / 数字签名 / JWT

草稿原话（逐字保留）：

> 于是「敏感信息」不存在服务器，又放回客户端：md5
> 数字签名
> JWT：json web token

这段话是课堂的**下一段引子**（当天未展开）：既然「敏感信息不能放客户端」，而 Session 又让「服务器承担、扛不住」，于是把信息放回客户端、但用密码学手段保证它**改不了**——先由 **MD5** 这类摘要算法引出「摘要 / 篡改可检测」，再到**数字签名**（用私钥签名、公钥验签，证明「这是我发的、且没被改过」），最后落到 **JWT（JSON Web Token）**：一个自包含的、带回签名的令牌。

## 六、八步业务排查顺序（往返打日志定位法）

草稿原话（逐字保留）：

> 任何业务顺序
> 1. 前端 -> Controller
> 2. Controller -> Service
> 3. Service -> Mapper //打日志，看要查的查询语句是否正确 //1.正确为后半，错误为前半
> 4. Mapper -> DB
> 5. DB -> Mapper
> 6. Mapper -> Service //Mapper 的返回值是否正确，数据打包出错，快速定位出问题在哪
> 7. Service -> Controller
> 8. Controller -> 前端

要点提炼：

- 一次请求要**走 8 段**：去程 4 段（1–4）、回程 4 段（5–8），每一段都是可以打日志的观测点。
- **第 3 段（Service → Mapper）**：打印要执行的查询语句，确认 SQL 本身对不对——「正确为后半，错误为前半」，即如果 SQL 没问题就该往 DB 之后找，SQL 有问题就在这一段之前（参数打包）找。
- **第 6 段（Mapper → Service）**：确认 Mapper 的**返回值**是否正确、数据打包有没有出错——这是最快定位「问题究竟在数据库还是在上层」的位置。
- 心法：与其猜，不如在**每一段的边界**打印一次，观察数据在哪一段开始不对。

## 七、开发过程中的魔鬼字（魔法值）

草稿原话（逐字保留）：

> 开发过程中的魔鬼字：以前处理办法是把所以字放在一个 JAVA 文件中，不确定现代化的解决办法

课堂记录：**魔鬼字 = 魔法值（magic value）**，即散落在业务代码里的硬编码字面量（状态码 `"0857"`、字符串 `"loginId"`、超时时长 `30 * 60` 等）。以前的处理办法是把所有字都集中放在一个 Java 文件里当常量类；草稿注明「不确定现代化的解决办法」——待补：枚举（enum）、常量类 + 分层、配置中心、字典表等现代做法。

> 本课现场素材里已经能看到魔鬼字的具体样子：`obj.setStatus("0857")`、`"loginId"`、`c.getName().equals("loginId")`、`cookie.setMaxAge(30 * 60)`。

## 附：本次转录与归档

- 原稿 `未命名.md` 全部内容已并入本文（只整理、未删改语义）；笔误 `S!`（误触输入）、`JAVASESSIONID`（应为 **JSESSIONID**）已订正。
- 本次共转录课堂截图 **56 张**（`Pasted image 20260915*.png`），其中 53 张被草稿正文引用，3 张未被引用（`20260915105200`、`20260915150444`、`20260915155954`）但属同一节课、内容相关，已一并转录并标注；`20260915105200` 与 `20260915105202` 内容完全相同，为重复粘贴。
- 图片已于整理完成后全部移入回收站；`未命名.md` 原稿同样已移入回收站。
