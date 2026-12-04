数据流转过程

1.问数据流转过程

画图

分布式项目

---

换个视角：把 `nginx.conf` 当成**一个你熟悉的应用框架的启动配置 + 路由表**来读，而不是一条条指令背字典。

## 0. 先建立心智模型：它就是一台 HTTP Server 的 `main.js`

如果你写过 Express / Koa / Nest，下面这张映射表能让你 30 秒定位所有内容：

| Nginx 概念             | 你熟悉的东西                                          |
| -------------------- | ----------------------------------------------- |
| `main` 块             | `process` 启动参数 + logger 初始化 + cluster fork      |
| `events` 块           | 事件循环 / 连接池上限（`libuv` 线程池大小那种感觉）                 |
| `http` 块             | `const app = express()` + 全局 `app.use()`        |
| `server` 块           | 一个 **Router 实例**，按 `host:port` 挂载               |
| `location` 块         | `router.get('/path', handler)` 里的 path matcher  |
| `root`               | `express.static(dir)` 的根目录                      |
| `proxy_pass`         | `http-proxy-middleware` / `app.use(proxy(...))` |
| `include mime.types` | `mime` 这个 npm 包                                 |

关键差别：**Nginx 是声明式的**。你没有 handler 函数，只有「匹配到某路径后，用哪个内置动作去响应」（读文件 / 转发 / 拒绝 / 重定向）。所以读配置的顺序不是从上到下执行，而是**按请求生命周期匹配**。

---

## 1. 请求进来后实际发生什么（这是理解一切的骨架）

```
客户端 TCP 连接
      │
      ▼
┌─────────────────────────────────────────────┐
│ events 块：accept 连接，受 worker_connections 限流 │
└─────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────┐
│ http 块：全局中间件阶段                        │
│  · include mime.types      → 决定 Content-Type │
│  · default_type            → 兜底类型          │
│  · sendfile on             → 静态文件零拷贝     │
│  · keepalive_timeout 65    → 连接复用窗口       │
│  · (gzip on)               → 响应压缩          │
└─────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────┐
│ server 选择：拿请求的 Host + 端口 去匹配        │
│  listen 80  &&  server_name localhost         │
│  → 多个 server 时就是虚拟主机路由              │
└─────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────┐
│ location 匹配：拿 URI 走匹配算法（见 §3）       │
│  /          → 静态文件 handler                │
│  = /50x.html→ 精确命中                        │
└─────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────┐
│ 生成响应 + 错误页拦截                          │
│  error_page 500 502 503 504 /50x.html         │
└─────────────────────────────────────────────┘
      │
      ▼
   access_log 落盘（默认 logs/access.log）
```

**记这条链，比记 20 条指令有用**：任何一条指令，你只要问自己「它挂在这条链的哪一站」，位置就清楚了。

---

## 2. 按这条链重读文件

### 第 1 站 · 进程与连接（main + events）

```nginx
worker_processes 1;          # cluster fork 的 fork 数量；auto = CPU 核数
worker_connections 1024;     # 单个 worker 的并发连接上限
```

这就是 Node 的 `cluster.fork()` + 每个进程的事件循环容量。**总并发 ≈ `worker_processes × worker_connections`**，但含 upstream 连接，别当纯客户端数算。

```nginx
#user  nobody;                # Linux 下降权；Windows 版无效，所以注释掉是对的
#error_log logs/error.log info;  # 日志器级别：debug<info<notice<warn<error<crit<alert<emerg
#pid logs/nginx.pid;            # 进程号文件，-s reload/-s stop 靠它找 master
```

`pid` 文件的作用等价于 `pm2` 的 pidfile —— 没有它，`nginx -s reload` 就不知道该给谁发信号。

---

### 第 2 站 · 全局中间件（http 块）

```nginx
include       mime.types;                    # Content-Type 映射表
default_type  application/octet-stream;      # 未命中扩展名的兜底 → 浏览器触发下载
```

`default_type` 是个**容易被忽视的坑**：如果你把 CSS 放进了没在 `mime.types` 里的扩展名，浏览器不会渲染，直接下载。等价于 Express 里 `res.type()` 没设对。

```nginx
sendfile        on;      # 零拷贝：磁盘 → 内核页缓存 → socket，不经过用户态
#tcp_nopush     on;      # 配合 sendfile 合并包；Windows 版实际无效，所以注释
keepalive_timeout 65;    # 长连接空闲窗口
#gzip  on;               # 文本压缩，开了还得配 gzip_types
```

`sendfile` 是纯内核优化，跟你写的业务代码无关，但它解释了为什么 Nginx 发静态文件能轻松几万 QPS。开 `gzip` 时记得补一句 `gzip_types text/css application/javascript ...`，否则只压 `text/html`。

---

### 第 3 站 · 虚拟主机（server 块）

```nginx
server {
    listen       80;
    server_name  localhost;
```

两行就是路由的**第一级分流**：

- `listen` ≈ 端口（可以写成 `listen 127.0.0.1:80`、`listen 443 ssl`、`listen 80 default_server`）
- `server_name` ≈ 匹配请求头 `Host`，支持 `*.example.com`、正则 `~^www\.`

**多 server 时的匹配顺序**：精确域名 → 通配符 → 正则 → `default_server`。所以第 82~91 行那个注释掉的示例，本质就是「再挂一个 Router」。

---

### 第 4 站 · location（真正的业务路由）

当前生效的只有两个：

```nginx
location / {
    root   html;
    index  index.html index.htm;
}

location = /50x.html {
    root   html;
}
```

- `location /` 是**前缀匹配**，兜住所有请求 → 去 `html/` 找文件，目录则试 `index.html`/`index.htm`。
- `location = /50x.html` 是**精确匹配**，只服务错误页，防止用户直接访问到别的路径。

---

### 第 5 站 · 错误处理（error_page）

```nginx
error_page   500 502 503 504  /50x.html;
```

这里是**内部跳转**：URL 在服务端被改写为 `/50x.html` 再跑一次 location 匹配，所以下面必须配一个能命中它的 location。注意默认**不改状态码**——浏览器收到的还是 502，只是 body 换成了你的错误页。想把状态码也改掉，写 `error_page 502 =200 /50x.html;`。

这就是你全栈里常见的「统一错误页」需求，只不过 Nginx 在框架外面先拦了一道。

---

## 3. 三个必须单独建模的点

### ① location 匹配算法（伪代码版）

这是 Nginx 里唯一有「算法」味道的部分，值得写成代码：

```js
function match(uri, locations) {
  // 1. 精确匹配 = ，命中立刻返回，最高优先级
  const exact = locations.find(l => l.type === '=' && l.path === uri);
  if (exact) return exact;

  // 2. 前缀匹配，取最长的那条
  const prefix = longestPrefixMatch(uri, locations.filter(l => l.type === 'prefix'));

  // 3. 如果最长前缀是 ^~，直接用它，跳过正则
  if (prefix && prefix.type === '^~') return prefix;

  // 4. 按书写顺序跑正则 ~ / ~*，第一个命中就返回
  const regex = locations.find(l => l.type === 'regex' && l.test(uri));
  if (regex) return regex;

  // 5. 回落到最长前缀 /（普通前缀）
  return prefix;
}
```

优先级一句话：**`=` > `^~` > 正则（按书写顺序）> 最长普通前缀**。

对照文件：第 51 行 `= /50x.html` 会赢过第 41 行 `location /`，这就是为什么错误页不会被静态目录逻辑吞掉。

### ② `root` vs `alias`（路径拼接的两种语义）

```nginx
# root：URI 整体拼到 root 后面
location /static/ {
    root /var/www;          # /static/a.js → /var/www/static/a.js
}

# alias：把 location 匹配部分替换成 alias 路径
location /static/ {
    alias /var/www/assets/; # /static/a.js → /var/www/assets/a.js
}
```

用函数写就是：

```js
root  → path.join(rootDir, uri)
alias → uri.replace(locationPrefix, aliasDir)
```

当前配置全是 `root html`，所以请求 `/index.html` → `html/index.html`。这是最常见的坑之一：迁移静态目录时 `root`/`alias` 混用会导致 404。

### ③ 继承规则（像 CSS，也像原型链）

```
http 的指令 → 被 server 继承 → 被 location 继承
子块出现同名指令 = 覆盖父块
```

所以第 39 行注释掉的 `#access_log logs/host.access.log main;`，一旦取消注释，这个 server 的日志就和 http 层的 `access_log` 分家了。**日志分文件、限流分 server、gzip 分 location，全靠这条规则。**

---

## 4. 被注释的示例 = 四种真实业务形态

注释块不是废话，是**四个可直接改用的模板**：

### A. 反向代理（第 57~59 行）—— 你写 BFF 时的入口

```nginx
location ~ \.php$ {
    proxy_pass http://127.0.0.1;
}
```

`proxy_pass` ≈ `http-proxy-middleware`。`~ \.php$` 是正则 location，只转 PHP 请求。真实业务里你更可能写 `location /api/ { proxy_pass http://backend; }`，再配 `proxy_set_header Host $host;` 这类头透传。

### B. FastCGI（第 63~69 行）—— PHP-FPM 专用协议

```nginx
fastcgi_pass   127.0.0.1:9000;
fastcgi_param  SCRIPT_FILENAME  /scripts$fastcgi_script_name;
include        fastcgi_params;
```

和反代同构，只是协议从 HTTP 换成 FastCGI。`SCRIPT_FILENAME` 必须是**后端能看到的真实绝对路径**，模板里写死 `/scripts` 是占位，实际常用 `$document_root$fastcgi_script_name`。

### C. 安全加固（第 74~76 行）

```nginx
location ~ /\.ht {
    deny  all;
}
```

正则拦隐藏文件，`deny all` 返 403。等价于你在 Express 里 `app.use((req,res,next)=> req.path.startsWith('/.') ? res.sendStatus(403) : next())`，只是 Nginx 在框架外更早生效。同理可拦 `.git`、`.env`。

### D. HTTPS（第 96~113 行）

```nginx
listen 443 ssl;
ssl_certificate      cert.pem;      # 证书链
ssl_certificate_key  cert.key;      # 私钥
ssl_session_cache    shared:SSL:1m; # 所有 worker 共享的会话缓存
ssl_ciphers HIGH:!aNULL:!MD5;
```

`shared:SSL:1m` 里的 `shared` 是关键——缓存跨 worker 共享，约存 4000 个会话，省掉重复握手。这就是 TLS 层的 session 复用。

---

## 5. 运维闭环：改完配置怎么生效

```bash
nginx -t              # 语法 + 路径校验，等价于你的 tsc --noEmit
nginx -s reload       # 平滑重载
nginx -s stop / quit  # 立即停 / 优雅停
```

`reload` 的进程模型值得知道：

```
master 保持不动，读新配置
   ├─ 起新 worker（加载新配置）
   ├─ 给旧 worker 发信号：不再接新连接，处理完存量再退出
   └─ 旧 worker 退完，切换完成
```

这就是为什么 reload 不丢连接。**任何改完配置没跑 `nginx -t` 就 reload，都是自己给自己埋 500。**

---

## 6. 一句话收束

读 `nginx.conf` 只需要三问：

1. **这条指令挂在哪一站**（连接 → 全局 → 虚拟主机 → 路由 → 响应）？
2. **它是声明式动作还是匹配规则**（`root`/`proxy_pass`/`deny` 是动作，`location`/`server_name` 是匹配）？
3. **被谁继承、被谁覆盖**（http → server → location）？

带着这三问，第 55~113 行那些注释示例你会自然读懂，也就能写出自己的虚拟主机、反代和 HTTPS 了。

想继续的话，最有教学价值的一步是：**把 A 段反代取消注释，接一个本地 Node 服务**，然后看 `logs/access.log` 里 `$upstream_addr`、`$upstream_response_time` 这些字段怎么变——那一刻你就把「Nginx 在我系统里的位置」彻底钉死了。要我帮你搭这个实验也行。

---

这是个好问题——大多数人卡在「改了配置，刷新浏览器，好像生效了，又好像没有」。**有效反馈 = 可判定（pass/fail 明确）+ 可复现（同命令同结果）+ 可定位（失败时知道去哪查）**。下面给你一套可以反复用的四层检查法。

---

## 一、先定义「有效反馈」的三个标准

你写全栈时写测试，断言必须满足：

| 标准 | 对应到 nginx |
|---|---|
| **可判定** | 结果要么 200 要么 404，不能是「浏览器好像能打开」 |
| **可复现** | 同一条 `curl` 跑十次结果一致，不依赖浏览器缓存/插件 |
| **可定位** | 失败时能立刻回答「是没生效，还是生效了但打到了错的 location」 |

浏览器是最差的反馈工具：它有缓存、有插件、会自动发 `Accept-Encoding`、会自动 follow redirect。**检查 nginx 一律用 `curl`，浏览器只用来做最终肉眼确认。**

---

## 二、四层检查，从外到内

### 第 1 层 · 语法层：`nginx -t`

```bash
./nginx.exe -t
```

这是**唯一能提前抓出配置错误的闸门**。它做三件事：

1. 语法解析（缺分号、块不闭合）
2. 指令合法性（写错的指令名、用错上下文）
3. **路径检查**：`root`、`ssl_certificate`、`include` 指向的文件是否存在

**判定标准**：输出必须同时出现两行

```
nginx: the configuration file .../nginx.conf syntax is ok
nginx: configuration file .../nginx.conf test is successful
```

只有第一行没有第二行 = 路径问题。**`-t` 过了不代表逻辑对，但没过就绝对不能 reload**。

> 进阶：`nginx -t -c /path/to/other.conf` 测别的配置文件，不用改默认路径。

---

### 第 2 层 · 行为层：`curl` 三件套

这是你获取「有效反馈」的主力。核心是**只看你关心的那一个维度**，别贪多。

#### ① 只看状态码 + 类型 + 大小（一行判定）

```bash
curl -s -o /dev/null -w 'status=%{http_code} type=%{content_type} size=%{size_download}\n' http://localhost/
```

`-w` 是输出模板，`-o /dev/null` 丢掉 body。这一行能同时验证：

- `status` → location 是否命中、`error_page` 是否生效
- `type` → `mime.types` / `default_type` 是否对
- `size` → `root` 是否指向了正确的文件

**这是我前面测 `GET /` / `GET /50x.html` / `GET /not-exist.txt` 用的同一行**，改配置后原样再跑一遍，逐字段对比。

#### ② 只看响应头（验证 header 类配置）

```bash
curl -s -D - -o /dev/null http://localhost/
```

`-D -` 把响应头打到 stdout。专门用来验证：

- `Connection: keep-alive` ← `keepalive_timeout`
- `Content-Encoding: gzip` ← `gzip on`（**必须加请求头**，见下面陷阱）
- `Server: nginx/1.30.6` ← 版本
- 自定义 `add_header` 是否出现

#### ③ 加请求头，模拟真实客户端

```bash
# 测 gzip：curl 默认不发 Accept-Encoding，必须手动加
curl -s -H 'Accept-Encoding: gzip' -D - -o /dev/null http://localhost/

# 测虚拟主机：不改 DNS，直接伪造 Host
curl -s -H 'Host: somename' -D - -o /dev/null http://127.0.0.1:8000/

# 测特定方法
curl -s -X POST -d 'a=1' -w '%{http_code}\n' -o /dev/null http://localhost/api/
```

**这是反馈失真的头号来源**：你以为测了 gzip，其实 curl 没发 `Accept-Encoding`，服务器当然不压。**测什么，就要把触发它的前提条件也带上。**

---

### 第 3 层 · 日志层：唯一的事实来源

响应头可能骗你（缓存、代理），**`access.log` 和 `error.log` 不会**。

#### access.log：看「请求实际发生了什么」

```bash
tail -f logs/access.log
```

改配置后**开着这个窗口**，另一个窗口发请求，实时对照。重点看：

| 字段 | 验证什么 |
|---|---|
| `$request` 里的 URI | `proxy_pass` 是否剥掉了前缀（`/api/users` → `/users`） |
| `$status` | location / error_page 是否命中 |
| `$body_bytes_sent` | gzip 开了应该变小 |
| 最后两列 | 是否走到了预期 server |

#### error.log：看「为什么失败」

```bash
tail -f logs/error.log
```

**`access.log` 只告诉你结果，`error.log` 告诉你原因。** 前面那个 404 的例子就是典型：

```
CreateFile() ".../html/not-exist.txt" failed
```

它直接告诉你：Nginx 在 `html/not-exist.txt` 找文件，没找到。**路径类问题 90% 靠这一行定位。** 想看得更细，把 error.log 级别调到 `info`：

```nginx
error_log logs/error.log info;   # 能看到 rewrite、upstream 选择的细节
```

#### 自定义 log_format：为验证而设计日志

这是**高手和普通人的分水岭**。想验证什么，就让日志打什么：

```nginx
log_format debug '$request $status '
                 'upstream=$upstream_addr '
                 'urt=$upstream_response_time '
                 'rt=$request_time';
access_log logs/debug.log debug;
```

上一轮讲的 `$upstream_addr`，改了 upstream 配置后看它是否在轮换、失败时是否出现逗号串——**这就是「有效反馈」的最佳形态：配置的每个决策都在日志里留下痕迹。**

---

### 第 4 层 · 进程层：确认 reload 真的发生了

改了配置 `-s reload` 后，怎么确认 worker 换了？看 PID：

```bash
# reload 前
tasklist | grep -i nginx

# reload
./nginx.exe -s reload

# reload 后（立刻看，会短暂出现两代 worker）
tasklist | grep -i nginx
```

**判定标准**：

- master PID **不变**（还是 7104）
- worker PID **变了**（旧的退出、新的出现）
- 短暂看到 3~4 个 nginx 进程 = 平滑重载正常工作

如果 reload 后 worker PID 没变，说明 reload 没成功——**大概率是 `-t` 没跑，或者 reload 打到了错的 pid 文件**。

---

## 三、反馈失真的五个陷阱

这些坑会让你「以为测了，其实没测」：

| 陷阱 | 现象 | 解法 |
|---|---|---|
| **curl 不发 `Accept-Encoding`** | 开了 gzip 但看不到 `Content-Encoding` | 手动加 `-H 'Accept-Encoding: gzip'` |
| **浏览器缓存** | 改了文件，页面还是旧的 | `Ctrl+Shift+R` 硬刷新，或只用 curl |
| **keepalive 复用连接** | 改了 `server` 配置，旧连接还走着老逻辑 | `curl -H 'Connection: close'` 强制新连接 |
| **reload 没跑 `-t`** | 配置有错，reload 静默失败，还跑旧配置 | **永远先 `-t` 再 reload** |
| **Windows 路径分隔符** | `root html` 在 error.log 里展开成 `.../html/xxx` | 看 error.log 的绝对路径，别猜 |

另外一个隐蔽的：**`proxy_pass` 末尾斜杠**。改了 `http://backend` 和 `http://backend/` 之间，行为完全不同，但 `-t` 都通过。**唯一的验证方法是看 `access.log` 里后端收到的 URI**（如果后端也有日志）。

---

## 四、可复用的标准工作流

每次改配置，按这个循环走，30 秒一个来回：

```bash
# ① 改配置
vim conf/nginx.conf

# ② 校验（不过就停下，别往下走）
./nginx.exe -t && echo "OK, 可以 reload"

# ③ 记录基线（改前先跑一遍，存起来）
curl -s -D - -o /dev/null http://localhost/ > /tmp/before.txt

# ④ 平滑重载
./nginx.exe -s reload

# ⑤ 重测同一请求，对比
curl -s -D - -o /dev/null http://localhost/ > /tmp/after.txt
diff /tmp/before.txt /tmp/after.txt

# ⑥ 看日志确认
tail -n 5 logs/access.log
tail -n 5 logs/error.log
```

**关键在第 ③ 和第 ⑤ 步的 diff**——改前存基线、改后做对比，这是你写测试时 `expect(before).toEqual(after)` 的同一思路。**没有基线的测试等于没测。**

把这几条固定成一个脚本 `check.sh`，以后每次改配置都跑：

```bash
#!/bin/bash
# check.sh —— nginx 配置验证模板
set -e
echo "== 1. 语法 ==";        ./nginx.exe -t
echo "== 2. reload ==";      ./nginx.exe -s reload
echo "== 3. 首页 ==";        curl -s -o /dev/null -w 'status=%{http_code} type=%{content_type} size=%{size_download}\n' http://localhost/
echo "== 4. 404 ==";         curl -s -o /dev/null -w 'status=%{http_code}\n' http://localhost/not-exist.txt
echo "== 5. 响应头 ==";      curl -s -D - -o /dev/null http://localhost/ | head -8
echo "== 6. 最近日志 ==";    tail -n 3 logs/access.log
echo "== 7. 最近错误 ==";    tail -n 3 logs/error.log
```

跑一次，七行输出，**每行都是一个 pass/fail 断言**。这就是「有效反馈」的工程化形态。

---

## 五、一句话总结

**检查 = 先定义预期，再造一个能明确回答「达标没」的观测点，最后留证据。**

- 语法问题 → `nginx -t`
- 行为问题 → `curl -w` 看状态码/类型/大小，`curl -D` 看头
- 因果问题 → `access.log`（发生了什么）+ `error.log`（为什么）
- 时机问题 → `tasklist` 看 PID 变化

你想验证哪个配置项，就用哪一层；**别用浏览器这种「模糊反馈」去验证精确配置**。要不要我按你下一步想改的配置（比如 gzip 或 upstream），把对应的检查命令和预期输出整理成一张对照表？

---

签名 token令牌 过程称为JWT

HTTP从无状态 到Redis被否定 再到无状态的数量级省钱

---

读写分离

时效性问题

---

读写分离，写服务器在同步过程中死机

map层加一个foring

---
横向分库分表：服务器业务相似相近
纵向分库本表：服务器业务区分

Nginx upsteam (上游)

跨域

默认无配置情况为 轮询式访问

ip_hash

hash 引出微服务：什么业务场景下需要引入什么样的业务集群(并不有价值)

![[assets/Pasted image 20261021154311]]

![[assets/Pasted image 20261021154613]]

![[assets/Pasted image 20261021154639]]

---

redis 日志检查问题

---

单一服务扩展到多个服务业务：做微服务

Nacos

分布式服务与微服务不同
分布式服务是体系

---

`spring.redis` 是 Spring Boot 中用于配置 Redis 连接的核心属性前缀。通过它，你可以以极简的方式完成与 Redis 的集成，大部分配置都由 Spring Boot 自动完成。

### 🎯 核心连接配置

这是最基础的一组属性，用于指向你的 Redis 服务器。

| 属性名 | 描述 | 默认值 |
| :--- | :--- | :--- |
| `spring.redis.host` | Redis 服务器的主机地址 | `localhost` |
| `spring.redis.port` | Redis 服务器的端口 | `6379` |
| `spring.redis.password` | 登录密码（如果服务器设置了） | 无 |
| `spring.redis.database` | 要连接的数据库索引 | `0` |
| `spring.redis.timeout` | 读写超时时间（毫秒） | 无 |
| `spring.redis.url` | 连接 URL，可替代 host/port/password 等 | 无 |

这些属性的含义和用法在各种集成示例中都非常一致。

### ⚙️ 客户端选择：Lettuce vs. Jedis

Spring Boot 2.x 及以后版本**默认使用 Lettuce** 作为 Redis 客户端。

*   **Lettuce**：基于 Netty，线程安全，支持异步和响应式编程，一个连接可被多线程共享。
*   **Jedis**：较老的客户端，在多线程环境下通常需要配合连接池使用。

如果你因特殊原因需要切换回 **Jedis**，首先要在 `pom.xml` 中排除 Lettuce 依赖并引入 Jedis：
```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-redis</artifactId>
    <exclusions>
        <exclusion>
            <groupId>io.lettuce</groupId>
            <artifactId>lettuce-core</artifactId>
        </exclusion>
    </exclusions>
</dependency>
<dependency>
    <groupId>redis.clients</groupId>
    <artifactId>jedis</artifactId>
</dependency>
```

然后，在配置中通过 `spring.redis.client-type` 显式指定：
```properties
spring.redis.client-type=jedis
```

### 🔗 连接池配置

合理配置连接池对生产环境至关重要。注意，**配置前缀因客户端而异**。

**对于 Jedis**，配置属性集中在 `spring.redis.jedis.pool` 下：

| 属性 | 描述 | 常用值示例 |
| :--- | :--- | :--- |
| `enabled` | 是否启用连接池 | `true` |
| `max-active` | 连接池最大连接数 | `200` |
| `max-idle` | 最大空闲连接数 | `200` |
| `min-idle` | 最小空闲连接数 | `50` |
| `max-wait` | 获取连接最大等待时间（ms），`-1` 表示无限等待 | `3000` |
| `time-between-eviction-runs` | 空闲连接检测周期 | `60s` |

**对于 Lettuce**，其连接池配置在 `spring.redis.lettuce.pool` 下，属性名类似（如 `max-active`, `max-idle` 等）。

### 🚀 高级配置：哨兵与集群

对于生产环境的高可用架构，Spring Boot 也提供了相应支持。

**哨兵模式（Sentinel）** 通过 `spring.redis.sentinel` 配置：
```properties
# 主节点名称
spring.redis.sentinel.master=mymaster
# 哨兵节点列表，逗号分隔
spring.redis.sentinel.nodes=host1:26379,host2:26379
```

**集群模式（Cluster）** 通过 `spring.redis.cluster` 配置，主要属性是 `nodes`，用于指定集群节点列表。

### 💡 重要提示：Spring Boot 3.x 的变化

如果你使用的是 **Spring Boot 3.x**，需要特别注意：Redis 的配置前缀已从 `spring.redis` **迁移到了 `spring.data.redis`**。例如，主机配置应写为 `spring.data.redis.host`。在从 2.x 升级到 3.x 时，务必更新配置文件中的前缀。

---

