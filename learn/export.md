Q: 假设你是一位精通 python, 计算机网络, linux, mitmproxy 的高级开发人员, 现在我想使用 mitmproxy 抓取 http 请求, 目前我能成功的抓取到请求, 并且可以手动导出请求成 curl 格式, 由于我的请求很多, 手动导出请求效率很低, 请问 mitmproxy 可以自动导出所有的请求吗?

你好! 既然你是精通 Python、Linux 和计算机网络的开发者, 那这个问题对你来说绝对是"小菜一碟".

答案是肯定的: mitmproxy 完全可以自动导出所有的 HTTP 请求为 cURL 格式.

与其手动在 UI 界面里一个个按快捷键导出, 我们完全可以利用 `mitmproxy` 强大的 Python Addon(插件)机制, 拦截流量并在后台自动生成 `curl` 命令并写入到本地的 shell 脚本中.

下面我为你编写了一段健壮的自动化导出脚本.

### 核心 Python 脚本 (`auto_curl.py`)

你可以创建一个名为 `auto_curl.py` 的文件. 我们直接调用 `mitmproxy.addons.export` 模块里内置的 `curl_command` 方法, 这能完美处理复杂 Header、引号转义以及二进制 Body, 省去了我们自己硬编码拼接字符串的繁琐.

```python

```

### 如何运行

由于你精通 Linux 环境, 我推荐你直接使用 `mitmdump` (mitmproxy 的无界面版本, 相当于网络层的 `tcpdump`)来运行这个脚本, 不仅轻量, 而且性能极高.

1. 启动 mitmdump 挂载脚本:

   ```bash
   mitmdump -s auto_curl.py -p 8080
   ```
   (提示: 如果你依然想在浏览器里查看请求列表, 可以使用 Web 版挂载脚本: `mitmweb -s auto_curl.py`)

2. 走代理发送请求:

   将你的设备或程序的 HTTP/HTTPS 代理指向 `127.0.0.1:8080` 开始抓包. 伴随着终端里的日志滚动, 目标 HTTP 请求会被静默提取并转换为 curl.

3. 直接执行生成的脚本:

   因为我们在 Python 脚本初始化时写入了 Shebang, 所以在 Linux 下你可以直接给导出的文件赋权并批量重放:

   ```bash
   chmod +x exported_requests.sh
   ./exported_requests.sh
   ```

### 进阶优化剖析 (Network & Python 层面)

1. 为什么使用 `response` Hook 而非 `request`:

   在网络交互时, 如果在 `request` 发起阶段就拦截导出, 有些由 `mitmproxy` 或 HTTP Client 底层生成的动态 Header (如自动计算的 `Content-Length` 或某些安全握手头) 可能还没有完全定型. 而在 `response` 阶段导出, 请求已经是经过网络验证的最终状态, 此时生成的 `curl` 命令回放成功率最高.

2. 高并发下的 IO 瓶颈规避:

   上述脚本在普通规模 API 测试时完全游刃有余. 但在极高并发、上万 TPS 压测级的抓包场景下, 同步执行 `open().write()` 可能会稍微阻塞 mitmproxy 的 `asyncio` 事件循环. 如果是这种极端场景, 你可以利用 Python 的 `queue.Queue` 搭配一个后台的 `threading.Thread` 进行异步缓冲批量写入磁盘, 或者引入 `aiofiles` 进行异步 IO.

------------------------------------------------------------------------------------------------

Q: 目前我就是在高并发的场景中进行抓包并导出的, 请修改脚本以适应高并发场景

在高并发场景下, 直接在 `response` 或 `request` 钩子中同步写文件(`open().write()`)会成为致命的性能瓶颈.

因为 `mitmproxy` 底层是基于 Python 的 `asyncio` 单线程事件循环驱动的. 高并发时的磁盘 I/O 阻塞会直接卡死整个事件循环, 导致抓包代理的吞吐量断崖式下降、延迟飙升, 甚至引发客户端超时断开.

针对高并发需求, 我们需要引入异步解耦和背压(Backpressure)机制. 核心思想是: "事件循环只负责内存计算(生成 curl), 将耗时的磁盘 I/O 完全丢给后台独立线程批量处理".

下面是为你优化的高并发版本脚本:

### 高并发优化版脚本 (`high_perf_auto_curl.py`)

```python

```

### 这个架构为什么能扛高并发?

作为精通计算机网络的开发者, 你能一眼看出其中的门道:

1. 零阻塞 asyncio 事件循环: 把 `open(file, 'a')` 替换成了 `queue.put_nowait()`, 网络包的处理速度现在仅仅受限于 CPU 和网卡, 完全摆脱了机械硬盘或 SSD 延迟的束缚.

2. 防内存泄漏(背压机制): 设置了 `queue.Queue(maxsize=50000)`. 如果不设置上限, 在极限高并发(如压测期间 I/O 写速跟不上网络吞吐)时, 待写入的字符串会吃光所有内存. 用 `put_nowait()` 配合 `Full` 异常处理, 实现了类似 TCP 的丢包保活策略.

3. 减少 Syscall 开销: 工作线程中 `open()` 一直保持打开状态, 依赖 Linux 的文件缓冲区(Page Cache)进行批量落盘, 极大地降低了内核态和用户态的上下文切换.

---

### 💡 Linux / Network 层面抓包高并发调优建议

既然你在高并发环境下使用 `mitmproxy`, 你的瓶颈很快就不会在 Python 脚本了, 而会转移到 Linux 内核网络栈 和 文件描述符限制 上. 建议在启动 `mitmdump` 之前, 在终端执行以下调优:

```bash
# 1. 突破文件描述符限制 (mitmproxy 维持大量前后端连接非常吃 FD)
ulimit -n 655350

# 2. 扩大本地可用临时端口范围 (防止出现 Cannot assign requested address)
sudo sysctl -w net.ipv4.ip_local_port_range="1024 65535"

# 3. 开启 TIME_WAIT 快速重用 (高并发短连接抓包必备)
sudo sysctl -w net.ipv4.tcp_tw_reuse=1

# 4. (可选)如果你不需要看控制台的流水日志, 降低 mitmdump 本身的日志级别可大幅提升性能
mitmdump -s high_perf_auto_curl.py -p 8080 -q  # -q (quiet) 表示静默模式
```

你可以使用 `tail -f exported_requests.sh` 实时查看你的 `curl` 命令正在如潮水般高速导出!

------------------------------------------------------------------------------------------------

Q: 上述脚本有如下报错
```
[11:25:02.585] Addon error: Addon handler running (<__mitmproxy_script__.high_perf_auto_curl.HighPerfAutoCurlExporter object at 0x7ff6fc039160>) not callable
Traceback (most recent call last):
  File "/usr/local/lib/python3.14/site-packages/mitmproxy/addonmanager.py", line 260, in _iter_hooks
    raise exceptions.AddonManagerError(
        f"Addon handler {event.name} ({a}) not callable"
    )
mitmproxy.exceptions.AddonManagerError: Addon handler running (<__mitmproxy_script__.high_perf_auto_curl.HighPerfAutoCurlExporter object at 0x7ff6fc039160>) not callable
Error logged during startup, exiting...
```

这个报错非常经典! 作为一个精通 Python 和 mitmproxy 的开发者, 看到这个报错提示 `Addon handler running ... not callable`, 我们立刻就能锁定问题的根源: 命名冲突(Name Collision).

### 为什么会报错?

在 mitmproxy 的 Addon 机制中, 它是通过反射(检查对象的方法名)来绑定事件钩子的.

mitmproxy 内部有一个生命周期事件叫做 `running`(当代理服务器完全启动并准备好接收连接时触发).

而在我上一版提供的脚本中, 初始化队列状态时写了这么一句:

```python
self.running = True  # 这里的初衷是作为一个布尔状态标志位
```

mitmproxy 扫描到这个 `running` 属性, 以为它是你要注册的生命周期钩子函数, 于是尝试去调用它(`addon.running()`), 结果发现它只是一个布尔值(`True`), 根本无法调用(Not Callable), 从而引发了启动时的崩溃报错.

### 修复方法

非常简单, 只需要把状态标志位的名字改一下, 避开 mitmproxy 的内置钩子名称(比如改成 `self._is_working` 或 `self.is_running`)即可.

以下是修复后的完整脚本代码, 你可以直接复制替换:

```python

```

### 避坑小贴士(mitmproxy 常见内置钩子)

为了防止以后编写更复杂的 mitmproxy 插件时再次踩坑, 这里简单列举一下 mitmproxy 占用的生命周期钩子名称, 自定义属性时记得避开它们:

- `load` / `running` / `done` / `configure` (全局生命周期)

- `request` / `response` / `error` (HTTP 流)

- `tcp_start` / `tcp_message` / `tcp_error` (TCP 层)

- `client_connected` / `client_disconnected` / `server_connect` (连接层)

使用这个修改后的脚本重新运行 `mitmdump -s high_perf_auto_curl.py -p 8080`, 就可以在高并发下顺畅地跑起来了!

------------------------------------------------------------------------------------------------

Q: 我发送了请求, 日志如下:
```
[11:31:22.373][192.168.65.1:42776] client connect
[11:31:22.381] We've seen 1 flows
[11:31:22.397][192.168.65.1:42776] server connect wttr.in:80 (5.9.243.187:80)
192.168.65.1:42776: GET http://wttr.in/Dunedin?0
                 << 200 OK 256b
[11:31:27.851][192.168.65.1:42776] server disconnect wttr.in:80 (5.9.243.187:80)
[11:31:27.852][192.168.65.1:42776] client disconnect
[11:31:41.458][192.168.65.1:42797] client connect
[11:31:41.461] We've seen 2 flows
[11:31:41.469][192.168.65.1:42797] server connect wttr.in:80 (5.9.243.187:80)
192.168.65.1:42797: GET http://wttr.in/Innsbruck?0
                 << 200 OK 297b
[11:31:46.943][192.168.65.1:42797] server disconnect wttr.in:80 (5.9.243.187:80)
[11:31:46.944][192.168.65.1:42797] client disconnect
[11:31:58.489][192.168.65.1:42818] client connect
[11:31:58.522][192.168.65.1:42818] server connect httpbin.org:443 (54.209.210.20:443)
[11:32:04.094] We've seen 3 flows
192.168.65.1:42818: POST https://httpbin.org/delay/12 HTTP/2.0
        << HTTP/2.0 200 OK 318b
[11:32:15.718][192.168.65.1:42818] client disconnect
[11:32:15.720][192.168.65.1:42818] server disconnect httpbin.org:443 (54.209.210.20:443)
```
但是没有将 curl 内容写入文件
```
#!/bin/bash
# High-Performance Auto-generated cURL commands by mitmproxy

```

这个问题非常具有实战意义! 你能立刻发现这个问题, 说明你的测试非常严谨.

根据你提供的运行日志, 所有的流量都已成功被 mitmproxy 拦截(看到了 `<< 200 OK` 并且脚本没有抛出任何异常报错), 但是 `exported_requests.sh` 文件里只有脚本初始化时写的 `bash` 头部, 却并没有 `curl` 命令.

造成这个现象的"罪魁祸首"是: Python 文件写入的块缓冲(Block Buffering)机制.

### 为什么会这样?

为了保证高并发下的极致性能, 我们在后台线程使用了 `open(..., "a")` 的默认行为, 它底层是块缓冲(通常是 4KB 或 8KB).
因为你仅发送了 3 个非常小的请求(几百个字节), 它们被写入了内存里的缓冲区, 还没有达到 4KB 的刷盘阈值. 如果你在 `mitmdump` 还在运行期间去 `cat` 或 `tail` 这个文件, 或者使用 `Ctrl+C` 强杀(没有触发优雅退出的 `done` 钩子), 这部分内存里的日志就会丢失, 导致你看到的文件是"空"的.

### 解决方案: 空闲刷盘 (Idle Flushing)

要在"高并发性能"和"实时可见性"之间寻找完美平衡, 我们只需要在 I/O 线程发现队列为空(网络空闲)时, 主动调用 `f.flush()` 将缓冲区的内容刷入硬盘即可.

这是一种非常经典的高性能日志落盘策略: "忙时全量吃内存, 闲时立即落磁盘".

下面是修复了缓冲刷盘逻辑的最终版脚本:

```python

```

### 验证修复

保存这个脚本并重新执行 `mitmdump`, 随便发一两个请求, 然后不要关闭 mitmdump, 直接在另外一个终端执行:

```bash
tail -f exported_requests.sh
```

你会发现, 只要请求一完成(甚至哪怕只有一个字节的流量), 只要后台线程检测到了那 `1.0` 秒的 `Timeout`, 它就会立刻调用 `f.flush()` 把你梦寐以求的 `curl` 命令展现在文件中!


------------------------------------------------------------------------------------------------

Q: 假设你是一位精通 mitmproxy 的高级开发人员, 现在我的项目是前后端分离的, 前端会通过 http://127.0.0.1:10000 访问后端的接口. 现在我想利用 mitmproxy 作为代理, 抓取所有前端向后端发起的请求, mitmproxy 启动之后监听 8080 端口. 我修改前端, 让前端通过 http://127.0.0.1:8080 访问 mitmprox, 我如何设置 mitmproxy 将请求转发到真正的后端  http://127.0.0.1:10000 上了

你所描述的这个场景, 在计算机网络和 `mitmproxy` 中有一个非常标准的名词, 叫做反向代理(Reverse Proxy)模式.

通常我们用 `mitmproxy` 抓取浏览器上网的流量时, 使用的是正向代理(Regular Proxy). 但在你的场景中, 前端把 `mitmproxy`(8080端口)当成了真正的后端服务器来直接发起请求. 这就要求 `mitmproxy` 必须扮演一个"网关"的角色, 把收到的流量无缝透传给真正的后端(10000端口).

作为高级开发者, 你有两种优雅的方式来实现这个需求: 原生命令行模式 和 Python 脚本动态路由模式.

---

### 方法一: 使用原生"反向代理"模式(最推荐、最简单)

`mitmproxy` 原生支持直接作为反向代理启动. 你完全不需要写任何代码, 只需要在启动时通过 `--mode` 参数指定目标地址即可.

在终端中运行以下命令:

```bash
# 使用 mitmweb (带网页界面的版本, 适合边看边抓)
mitmweb -p 8080 --mode reverse:http://127.0.0.1:10000

# 或者使用 mitmdump (无头纯命令行版本, 适合配合我们之前的自动导出脚本)
mitmdump -p 8080 --mode reverse:http://127.0.0.1:10000 -s high_perf_auto_curl.py
```

原理解析:

当你加上 `--mode reverse:http://127.0.0.1:10000` 后:

1. `mitmproxy` 监听 `8080` 端口.

2. 前端请求 `http://127.0.0.1:8080/api/users`.

3. `mitmproxy` 收到请求, 自动将其转发为 `http://127.0.0.1:10000/api/users`.

4. 响应原路返回给前端, 同时抓包记录成功生成.

---

### 方法二: 使用 Python 脚本实现"动态路由"(最灵活、适合复杂需求)

如果在你的实际项目中, 你不仅仅需要转发给 `10000` 端口, 还可能需要根据不同的 API 路径分发到不同的后端(比如 `/api/v1/*` 转给 `10000`, `/api/v2/*` 转给 `10001`), 那么利用 `mitmproxy` 的 Python API 动态修改请求是最佳选择.

你可以编写一个路由脚本 `router.py`, 挂载在 `request` 钩子上(注意, 这次是 `request` 而不是 `response`, 因为我们需要在请求发出去之前改变它的目标):

```python
from mitmproxy import http
import logging

def request(flow: http.HTTPFlow):
    # 我们只处理发往 127.0.0.1:8080 的请求
    if flow.request.pretty_host == "127.0.0.1" and flow.request.port == 8080:

        # 将请求的目标地址强行修改为真实的后端 10000 端口
        flow.request.host = "127.0.0.1"
        flow.request.port = 10000
        flow.request.scheme = "http"

        # [进阶细节: 修改 Host Header]
        # 默认情况下, 前端发过来的 HTTP 头里会带有 "Host: 127.0.0.1:8080".
        # 有些严格的后端框架(如 Spring Boot、Django 开启了 ALLOWED_HOSTS)
        # 校验到 Host 不等于 10000 端口就会拒绝请求(报 400 错误).
        # 所以作为一个严谨的网络开发者, 最好顺手把 Header 里的 Host 也改掉:
        flow.request.headers["Host"] = "127.0.0.1:10000"

        logging.info(f"请求已重定向: {flow.request.path} -> 127.0.0.1:10000")
```

运行方式:

由于是通过脚本修改目标, 你可以使用常规的正向代理模式启动(去掉 `--mode reverse`), 但因为前端是直接访问, 我们需要关闭 mitmproxy 对外部请求的严格检查:

```bash
mitmdump -p 8080 -s router.py
```

(注: 如果你的 mitmproxy 版本较高, 直接往它监听的端口发常规 HTTP 请求可能会报 "Invalid HTTP request form" 错误, 这时候强烈建议直接使用方法一的 `--mode reverse`.)

---

### ⚠️ 高级踩坑预警 (前后端分离中的 CORS 跨域问题)

既然你是前后端分离项目, 将前端请求目标从 `10000` 改为 `8080` 时, 大概率会触发浏览器的 CORS(跨域资源共享)拦截.

例如, 前端运行在 `http://localhost:3000`, 原本后端 `10000` 端口配置了允许来自 `3000` 的跨域. 现在请求发向了 `8080`, 如果后端返回的 `Access-Control-Allow-Origin` 不对, 浏览器就会报错.

利用 mitmproxy 秒解跨域问题:
如果你遇到了跨域报错, 连后端的代码都不用改! 我们直接在 `response` 阶段用 `mitmproxy` 强行注入允许跨域的 Header 即可. 你可以在刚才的脚本中加上:

```python
def response(flow: http.HTTPFlow):
    # 强行给所有后端的响应加上允许跨域的 Header, 彻底干掉 CORS 烦恼
    flow.response.headers["Access-Control-Allow-Origin"] = "*"
    flow.response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    flow.response.headers["Access-Control-Allow-Headers"] = "*"
```

总结建议:

直接使用 `mitmdump -p 8080 --mode reverse:http://127.0.0.1:10000 -s high_perf_auto_curl.py`(并结合上面的跨域注入机制, 如果需要的话), 这能让你不仅实现无缝抓包转发, 还能把我们之前写的"高性能并发导出 curl"功能一起跑起来!

------------------------------------------------------------------------------------------------

Q: 正向代理(Regular Proxy) 和 反向代理(Reverse Proxy) 有什么不一样, mitmproxy 实现他们有什么不一样

这个问题非常核心! 对于普通开发者来说, 可能觉得代理"能抓包就行"; 但对于精通网络和底层协议的高级开发者来说, 理解正向代理和反向代理的本质差异, 以及 `mitmproxy` 在 HTTP 协议层面的处理差异, 是排查网络疑难杂症的关键.

我们从概念模型、HTTP 协议底层差异, 以及 `mitmproxy` 的实现原理 三个维度来深度剖析.

---

### 一、核心概念差异: 到底是谁的"代理"?

一句话总结: 正向代理"代理"的是客户端, 反向代理"代理"的是服务端.

#### 1. 正向代理 (Regular / Forward Proxy)

* 立场: 站在客户端这一边.
* 感知度: 客户端是明确知道代理服务器存在的(通常需要配置操作系统的代理 IP, 或在浏览器/代码中显式指定 Proxy). 但服务端不知道真实的客户端是谁, 它以为代理服务器就是客户端.
* 应用场景: 科学上网(VPN)、企业内部网络管控、常规的网页抓包调试(Fiddler、Charles 默认模式).
* 拓扑模型: `Client -> (知道 Proxy) -> Proxy ---> (隐藏 Client) ---> Server`

#### 2. 反向代理 (Reverse Proxy)

* 立场: 站在服务端这一边.
* 感知度: 客户端完全不知道代理服务器的存在, 客户端以为它访问的代理服务器的 IP 就是真正的后端服务器. 服务端知道真实的客户端是谁(通常通过 `X-Forwarded-For` 头).
* 应用场景: 负载均衡(Nginx / HAProxy)、API 网关、CDN 加速、你的前后端分离本地调试.
* 拓扑模型: `Client -> (以为 Proxy 是 Server) -> Proxy ---> (隐藏真实 Server) ---> Real Server`

---

### 二、HTTP 协议底层的差异 (为什么 mitmproxy 需要区分模式? )

作为高级网络开发者, 你一定知道 HTTP 请求报文的第一行叫做 Request-Line (请求行).
正是这一行的格式差异, 决定了 `mitmproxy` 必须用不同的模式来处理它们.

#### 1. 正向代理模式下的 HTTP 请求

当你的前端代码或浏览器配置了正向代理时, 它发出的请求行中, URL 是绝对路径 (Absolute URI).

```http
# 客户端发给代理服务器的真实报文:
GET http://127.0.0.1:10000/api/users HTTP/1.1
Host: 127.0.0.1:10000
```

* mitmproxy 怎么处理: mitmproxy 解析请求行, 看到了完整的 `http://127.0.0.1:10000`. 它立刻明白: "哦, 客户端想要我去请求这个地址". 于是它自动解析这个地址, 代为发起连接.

#### 2. 反向代理模式下的 HTTP 请求 (直接请求)

在前后端分离中, 如果你让前端直接向 `127.0.0.1:8080` 发送请求(前端代码里没有配 proxy, 而是直接把 base_url 改成了 8080), 发出的请求行中, URL 是相对路径 (Origin-form URI).

```http
# 客户端直接发给 8080 的真实报文:
GET /api/users HTTP/1.1
Host: 127.0.0.1:8080
```

* mitmproxy 怎么处理: 如果 mitmproxy 此时运行在默认的正向模式, 它看到 `GET /api/users` 就会一脸懵逼: "你没告诉我服务器在哪, 只有一个相对路径, 你要我往哪里转发?" 此时, mitmproxy 就会报 400 Bad Request (Invalid HTTP request form).

这也就是为什么我们在上一题中, 必须使用 `--mode reverse:http://127.0.0.1:10000` 的原因.

---

### 三、mitmproxy 在实现上的具体不一样

除了 HTTP 协议解析上的差异, `mitmproxy` 在底层网络连接和 TLS/HTTPS 的处理上也有巨大的不同:

#### 1. 路由与 DNS 解析的区别

* Regular (正向):
  * `mitmproxy` 是一个"动态路由器".
  * 它根据客户端传来的不同目标地址(如 `baidu.com`、`google.com`), 动态进行 DNS 解析, 然后建立 TCP 连接. 它可以同时将流量转发给千千万万个不同的外部服务器.

* Reverse (反向):
  * `mitmproxy` 变成了一个"固定管道".
  * 所有的外部请求, 不管原本 Host 是什么, 一律无脑转发给你启动时在命令行里指定的那个唯一的 Target(例如 `127.0.0.1:10000`). 它不需要做动态的 DNS 解析, 目标是写死的.

#### 2. HTTPS/TLS 拦截机制的区别(最核心的技术难点)

* Regular (正向) 抓 HTTPS:
  * 浏览器配置代理后, 抓 HTTPS 流量时, 客户端会先向 mitmproxy 发送一个 `CONNECT` 方法的明文请求(`CONNECT api.github.com:443 HTTP/1.1`).
  * mitmproxy 收到 `CONNECT` 后, 动态伪造一张 `api.github.com` 的证书, 跟客户端完成 TLS 握手.

* Reverse (反向) 抓 HTTPS:
  * 客户端直接访问 `https://127.0.0.1:8080`, 没有 `CONNECT` 阶段, 一上来就是直接发起 Client Hello 进行 TLS 握手.
  * `mitmproxy` 必须提前准备好证书, 直接扮演 Server 与客户端握手. 在反向代理下, 你可以直接使用 `--certs` 参数将你真实的服务器私钥/证书喂给 mitmproxy, 让它实现真正的、不报不安全警告的 TLS 终结(TLS Termination).

### 总结对照表

| 特性               | 正向代理 (`--mode regular` 默认)          | 反向代理 (`--mode reverse:http://backend`) |
| :----------------- | :---------------------------------------- | :----------------------------------------- |
| 客户端如何发包 | 配置了 Proxy 环境, 发出代理报文           | 像访问普通服务器一样, 发出直连报文         |
| 请求行格式     | 绝对路径 (`GET http://api.com/ HTTP/1.1`) | 相对路径 (`GET / HTTP/1.1`)                |
| 目标服务器     | 动态(由客户端决定请求谁)                | 静态/固定(由 mitmproxy 启动参数决定)     |
| HTTPS 建立     | 依赖 HTTP `CONNECT` 隧道                  | 直接 TLS 握手 (Client Hello)               |
| 角色扮演       | 替客户端跑腿的"小弟"                      | 挡在服务端前面的"保安"                     |

在你的前后端分离架构中, 前端就是"直连"访问的, 它并不知道代理的存在, 所以采用 Reverse 反向代理模式 是符合网络协议底层逻辑的唯一正解.

------------------------------------------------------------------------------------------------


------------------------------------------------------------------------------------------------
