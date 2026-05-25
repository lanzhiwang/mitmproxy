Q: 假设你是一位精通密码学的高级开发人员, 我经常听到关于一些密码学的名词, 其中 `CN`, `SAN`, `SNI` 是其中比较常见的, 请问这三个缩写的含义是什么

你好! 很高兴以密码学开发者的身份来为你解答.

在网络安全、SSL/TLS 证书和 HTTPS 协议的语境下, `CN`、`SAN` 和 `SNI` 是三个非常核心且相互关联的概念. 简单来说, 它们解决了"你是谁"、"你还能是谁"以及"我想找谁"的问题.

以下是它们各自的具体含义和在实际应用中的作用:

### 1. CN (Common Name) -- 通用名称

* 全称: Common Name

* 含义: 在密码学中, 它是 X.509 数字证书里"主体(Subject)"字段的一部分. 最初, 当我们为一个网站申请 SSL/TLS 证书时, CN 字段填写的通常就是该网站的域名(例如: `www.example.com`).

* 现状(重点): 它已经被时代淘汰了. 过去, 浏览器通过检查证书的 CN 字段来确认该证书是否属于当前访问的域名. 但是, 这种做法有很大的局限性(一个证书只能对应一个 CN). 根据 RFC 2818 规范, 业界早已开始弃用 CN 来进行域名验证. 自 Chrome 58(2017年)起, 主流浏览器甚至会直接忽略证书中的 CN 字段. 现在它的存在更多是为了向下兼容一些极其老旧的系统, 或者仅仅作为证书的一个"显示名称".

### 2. SAN (Subject Alternative Name) -- 主题备用名称

* 全称: Subject Alternative Name

* 含义: 它是 X.509 证书的一个扩展属性(Extension). 正是它取代了前面提到的 CN. SAN 允许在一张证书中声明多个身份标识(不仅仅是单一域名).

* 作用: 通过 SAN, 你可以让一张证书同时保护:

  * 多个不同的域名(`example.com`, `example.org`)

  * 通配符域名(`*.example.com`)

  * 甚至是指定的 IP 地址(`192.168.1.1`)

* 现状: 它是现代域名验证的唯一标准. 现今的客户端(如现代浏览器、CURL 等)在验证证书时, 会直接去检查 SAN 扩展. 如果你的证书没有配置 SAN, 即使 CN 填对了, 浏览器也会报证书错误(如 `ERR_CERT_COMMON_NAME_INVALID`).

### 3. SNI (Server Name Indication) -- 服务器名称指示

* 全称: Server Name Indication

* 含义: 与 CN 和 SAN 属于"证书属性"不同, SNI 是 TLS 协议的一个扩展.

* 解决的痛点: 在早期的 HTTPS 中, TLS 握手发生在 HTTP 协议之前. 这意味着客户端连上服务器时, 服务器还不知道客户端到底想访问哪个域名(因为 HTTP 请求还没发), 服务器只能把配置在 IP 上的唯一一张默认证书发给客户端. 这导致一台服务器(一个 IP)只能托管一个 HTTPS 网站.

* 工作原理: 引入 SNI 后, 客户端在发起 TLS 握手的第一步(`ClientHello` 消息)时, 就会带上一个"明文"的扩展字段, 告诉服务器: "我准备访问的域名是 `www.example.com`". 服务器收到这个 SNI 后, 就会在自己的证书库里寻找匹配该域名的证书, 并下发给客户端. 这就是为什么现在同一个 IP 服务器可以挂载成百上千个拥有不同证书的 HTTPS 网站的原因.

---

### 总结: 它们是如何协同工作的?

为了让你更直观地理解, 我们可以把它们串在一次普通的 HTTPS 请求中:

1. [SNI 登场]: 你在浏览器输入 `www.a.com`, 浏览器在建立 TLS 握手时, 通过 SNI 告诉服务器: "嘿, 我要访问 `www.a.com`, 请给我相应的证书."

2. [服务器响应]: 服务器根据 SNI 找到了匹配的证书, 下发给浏览器.

3. [SAN 登场]: 浏览器收到证书, 直接去查看证书的 SAN 扩展列表, 发现里面包含 `www.a.com`, 验证通过! (此时, 浏览器根本懒得看 CN 里写了什么).

希望这个解释能帮你彻底理清这三个名词! 如果在实际开发中(比如配置 Nginx 或者用 OpenSSL 签发证书)遇到具体问题, 随时欢迎交流.

------------------------------------------------------------------------------------------------

Q: 我使用 curl 命令访问一个支持 HTTPS 协议的网站, 具体如下所示:
```
$ curl -vvvv -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
* Host httpbin.org:443 was resolved.
* IPv6: (none)
* IPv4: 54.208.27.201, 54.235.97.46, 52.6.238.107
* Trying 54.208.27.201:443...
* Connected to httpbin.org (54.208.27.201) port 443
* ALPN: curl offers h2,http/1.1
* (304) (OUT), TLS handshake, Client hello (1):
*  CAfile: /etc/ssl/cert.pem
*  CApath: none
* (304) (IN), TLS handshake, Server hello (2):
* TLSv1.2 (IN), TLS handshake, Certificate (11):
* TLSv1.2 (IN), TLS handshake, Server key exchange (12):
* TLSv1.2 (IN), TLS handshake, Server finished (14):
* TLSv1.2 (OUT), TLS handshake, Client key exchange (16):
* TLSv1.2 (OUT), TLS change cipher, Change cipher spec (1):
* TLSv1.2 (OUT), TLS handshake, Finished (20):
* TLSv1.2 (IN), TLS change cipher, Change cipher spec (1):
* TLSv1.2 (IN), TLS handshake, Finished (20):
* SSL connection using TLSv1.2 / ECDHE-RSA-AES128-GCM-SHA256 / [blank] / UNDEF
* ALPN: server accepted h2
* Server certificate:
*  subject: CN=httpbin.org
*  start date: Jul 20 00:00:00 2025 GMT
*  expire date: Aug 17 23:59:59 2026 GMT
*  subjectAltName: host "httpbin.org" matched cert's "httpbin.org"
*  issuer: C=US; O=Amazon; CN=Amazon RSA 2048 M03
*  SSL certificate verify ok.
* using HTTP/2
* [HTTP/2] [1] OPENED stream for https://httpbin.org/delay/12
* [HTTP/2] [1] [:method: POST]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: httpbin.org]
* [HTTP/2] [1] [:path: /delay/12]
* [HTTP/2] [1] [user-agent: curl/8.7.1]
* [HTTP/2] [1] [accept: application/json]
> POST /delay/12 HTTP/2
> Host: httpbin.org
> User-Agent: curl/8.7.1
> accept: application/json
>
* Request completely sent off
< HTTP/2 200
< date: Mon, 25 May 2026 03:49:42 GMT
< content-type: application/json
< content-length: 317
< server: gunicorn/19.9.0
< access-control-allow-origin: *
< access-control-allow-credentials: true
<
{
  "args": {},
  "data": "",
  "files": {},
  "form": {},
  "headers": {
    "Accept": "application/json",
    "Host": "httpbin.org",
    "User-Agent": "curl/8.7.1",
    "X-Amzn-Trace-Id": "Root=1-6a13c6cc-07c473393a4386572575c6c3"
  },
  "origin": "58.48.68.210",
  "url": "https://httpbin.org/delay/12"
}
* Connection #0 to host httpbin.org left intact
$
```
从输出可以看出, 服务端给客户端返回了证书, 并且客户端也验证了证书, 我想请问客户端是使用哪个 CA 证书验证的服务端证书, curl 如何找到这个证书

从你提供的 `curl -vvvv` 的详细输出日志中, 我们可以非常清晰地找到答案.

### 1. 客户端使用了哪个 CA 证书验证服务端证书?

在输出的这一段 TLS 握手日志中:
```text
* (304) (OUT), TLS handshake, Client hello (1):
*  CAfile: /etc/ssl/cert.pem
*  CApath: none
```
可以看到, 客户端使用的是 `/etc/ssl/cert.pem` 这个文件来验证服务端证书的.

需要补充说明的是:

* `/etc/ssl/cert.pem` 通常并不是一张单一的 CA 证书, 而是一个根证书包(CA Bundle). 它里面用文本格式拼接了操作系统或底层安全库(如 OpenSSL)默认信任的几十甚至上百张全球顶级根证书(Root CA).

* 看一下日志中的这一行: `* issuer: C=US; O=Amazon; CN=Amazon RSA 2048 M03`. 这说明 httpbin.org 的证书是亚马逊(Amazon)签发的.

* 验证过程: `curl` 在拿到服务端证书后, 会读取 `/etc/ssl/cert.pem` 里面的所有证书, 去寻找能够信任并签发了 `Amazon RSA 2048 M03`(或者它的上级 Amazon 根证书)的顶级根证书(比如 Amazon Root CA 1 或 Starfield Technologies Root CA). 找到并用它的公钥解密校验签名成功后, 就会输出后面的 `SSL certificate verify ok.`.

### 2. curl 是如何找到这个证书的?

在你的 `curl` 命令中, 并没有显式地使用参数去指定 CA 证书的路径, 因此 `curl` 是按照它的默认寻址规则找到它的. `curl` 寻找 CA 证书的优先级和机制通常如下:

1. 命令行参数(未被使用):

   如果你在命令中加了 `--cacert <file>`, `curl` 会优先使用你指定的文件; 如果加了 `--capath <dir>`, 就会去你指定的目录找(对应日志里的 `CApath`). 你的命令没用这些参数, 所以跳过.

2. 环境变量(可能被使用):

   `curl` 及底层的 TLS 库(如 OpenSSL)会读取环境变量. 如果你配置了环境变量 `CURL_CA_BUNDLE` 或者 `SSL_CERT_FILE`, `curl` 就会去读取环境变量指向的文件.

3. 编译时硬编码的系统默认路径(最可能的情况):

   如果上述都没配置, `curl` 在编译时(或者依赖的底层加密库在编译时)就已经写死了对应操作系统的标准 CA 证书存储路径. 常见的默认路径有:

   * macOS / FreeBSD / Alpine Linux: `/etc/ssl/cert.pem` (从你的日志路径来看, 你非常大概率使用的是 macOS)

   * Debian / Ubuntu: `/etc/ssl/certs/ca-certificates.crt`

   * CentOS / RHEL / Fedora: `/etc/pki/tls/certs/ca-bundle.crt`

总结来说:

`curl` 是通过底层的 TLS 库(如 OpenSSL、LibreSSL 或 macOS 的 SecureTransport), 直接读取了操作系统的默认信任根证书库(即 `/etc/ssl/cert.pem`), 并在这个包含了全球权威 CA 的"信任清单"里, 成功匹配并验证了服务端返回的亚马逊 CA 证书.

------------------------------------------------------------------------------------------------

Q: 在 macos 中, /etc/ssl/cert.pem 中包含众多证书, 如何从这些证书中精确找出验证 httpbin.org 的证书

作为一个高级开发人员, 你提出了一个非常硬核且贴近底层的问题.

要从 `/etc/ssl/cert.pem` 这个包含上百个顶级根证书(Root CA)的"大杂烩"中, 精确揪出验证 `httpbin.org` 的那一张, 我们需要按照"顺藤摸瓜"的逻辑来操作:

1. 查探底细: 先向服务端索要完整的"证书链", 看看到底是哪家顶级 CA 签发了它的证书.
2. 按图索骥: 拿着顶级 CA 的名字, 去 `/etc/ssl/cert.pem` 里精准提取.

以下是具体的实操步骤, 你可以直接在 macOS 的终端里跟着做:

---

### 第一步: 追踪完整的证书链, 找出 Root CA 的名字

在你之前的 `curl` 日志中, 我们只能看到服务器实体证书的签发者(Issuer)是 `Amazon RSA 2048 M03`(这是一个中间证书). 为了找到最终的顶级根证书, 我们需要用到 `openssl` 工具来打印完整的证书链.

运行以下命令:

```bash
openssl s_client -connect httpbin.org:443 -showcerts </dev/null
```

在输出的最前面, 你会看到类似这样的证书链(Certificate chain)信息:

```bash
$ openssl s_client -connect httpbin.org:443 -showcerts </dev/null
CONNECTED(00000006)
depth=2 C = US, O = Amazon, CN = Amazon Root CA 1
verify return:1
depth=1 C = US, O = Amazon, CN = Amazon RSA 2048 M03
verify return:1
depth=0 CN = httpbin.org
verify return:1
write W BLOCK
---
Certificate chain
 0 s:/CN=httpbin.org
   i:/C=US/O=Amazon/CN=Amazon RSA 2048 M03
-----BEGIN CERTIFICATE-----
MIIFxzCCBK+gAwIBAgIQDiVY1JJyjpwBqNre3AXRPTANBgkqhkiG9w0BAQsFADA8
MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRwwGgYDVQQDExNBbWF6b24g
UlNBIDIwNDggTTAzMB4XDTI1MDcyMDAwMDAwMFoXDTI2MDgxNzIzNTk1OVowFjEU
MBIGA1UEAxMLaHR0cGJpbi5vcmcwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEK
AoIBAQCcH0ok1QTzBJkqo+rrvWdCibAbdOXiv78XmyQy/8sMENwJTfMLt8fNgzwp
LenWlcJBEvcdzFBXqtP7UW29TVVSAIuqGuK651lMhoDsd4/GaQllsFMdgparkpeX
movqkXEMicyrvB4B6U1Eum2WEfJZ2TUh9S0Joa/sr9AYr0mCP7BVunfPt6n0cQdI
tBXgrqc6UqvaO9GWRrVjo1Ai1OCYRaq8Fd6+b2WsLUDbAsPqp/UteZj7DsgbWuEO
kOt3FIfjjMDb6oNuUdouscdJ3898/CTY2TYbf1gmYd/f7+9vx/Hzw/xLSZzI7ld0
CvD7DA3fUEA/KW7GjP2JqogPZYkXAgMBAAGjggLpMIIC5TAfBgNVHSMEGDAWgBRV
2Rhf0hzMAeFYtL6r2VVCAdcuAjAdBgNVHQ4EFgQU+ioieldSUDHJdUY69z0jY81B
OrwwJQYDVR0RBB4wHIILaHR0cGJpbi5vcmeCDSouaHR0cGJpbi5vcmcwEwYDVR0g
BAwwCjAIBgZngQwBAgEwDgYDVR0PAQH/BAQDAgWgMBMGA1UdJQQMMAoGCCsGAQUF
BwMBMDsGA1UdHwQ0MDIwMKAuoCyGKmh0dHA6Ly9jcmwucjJtMDMuYW1hem9udHJ1
c3QuY29tL3IybTAzLmNybDB1BggrBgEFBQcBAQRpMGcwLQYIKwYBBQUHMAGGIWh0
dHA6Ly9vY3NwLnIybTAzLmFtYXpvbnRydXN0LmNvbTA2BggrBgEFBQcwAoYqaHR0
cDovL2NydC5yMm0wMy5hbWF6b250cnVzdC5jb20vcjJtMDMuY2VyMAwGA1UdEwEB
/wQCMAAwggF+BgorBgEEAdZ5AgQCBIIBbgSCAWoBaAB2ANgJVTuUT3r/yBYZb5RP
hauw+Pxeh1UmDxXRLnK7RUsUAAABmCXg2gAAAAQDAEcwRQIgI8UPmxMjJeIZZTiq
K2gNIKtXv32y8+ehIV5tqMjTvAYCIQCMC82DGumDMCcht971NQ2ypa6It+wcEsA2
+ImmUxdnWQB2AMIxfldFGaNF7n843rKQQevHwiFaIr9/1bWtdprZDlLNAAABmCXg
2fAAAAQDAEcwRQIhAPDm9pqy0Fi+rjzfhVkyfxjeC0BpGzJSCCZWHBGpqlTKAiB4
H5+u62XBpMlOU7yWFghstZ4Flllw/QXeF7yCVqO/sgB2AJROQ4f67MHvgfMZJCao
GGUBx9NfOAIBP3JnfVU3LhnYAAABmCXg2f8AAAQDAEcwRQIgdNyG1N2uMHo6Cu6b
1Siv++SBDwc6eox4IAPohCRnOakCIQD3FhAaEU23/0a9QX2PzPpL0tpGqTahsbRa
mvDHIat3aDANBgkqhkiG9w0BAQsFAAOCAQEADgsH5oeHeTXSXdLdhvG77wY9kK/F
k5Aa+E6Ws1K8PAPNj11HD/kut10K8XLlrVCL7aSgyxQkMmKcvy1PWsoG4aSVNL2b
kP0zBHGKGpqbScfpxmmOrqTQzWVEeJ3YLDlmp6XajqsD5lJ41YUfTpzOv4/s6wqW
QWlZJY6rJncryiCEv3m9Y5VRQZk4GjMoN+AiLBaA07esT13MceAby2zW63J7fGot
V/d7DrfkH5jHU6j6Pl5VV6SHn6IidHq/cb00SjwgVnuDh6QR+Tn0DscGc2Gwn1B9
2bZQ4lj3QED20nEQlrM5HDV6HiWCkgCQlU5i08cn6g6nBtV/FSQev0Xmnw==
-----END CERTIFICATE-----
 1 s:/C=US/O=Amazon/CN=Amazon RSA 2048 M03
   i:/C=US/O=Amazon/CN=Amazon Root CA 1
-----BEGIN CERTIFICATE-----
MIIEXjCCA0agAwIBAgITB3MSTNQG0mfAmRzdKZqfODF5hTANBgkqhkiG9w0BAQsF
ADA5MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRkwFwYDVQQDExBBbWF6
b24gUm9vdCBDQSAxMB4XDTIyMDgyMzIyMjYwNFoXDTMwMDgyMzIyMjYwNFowPDEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEcMBoGA1UEAxMTQW1hem9uIFJT
QSAyMDQ4IE0wMzCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALd/pVko
8vuM475Tf45HV3BbCl/B9Jy89G1CRkFjcPY06WA9lS+7dWbUA7GtWUKoksr69hKM
wcMsNpxlw7b3jeXFgxB09/nmalcAWtnLzF+LaDKEA5DQmvKzuh1nfIfqEiKCQSmX
Xh09Xs+dO7cm5qbaL2hhNJCSAejciwcvOFgFNgEMR42wm6KIFHsQW28jhA+1u/M0
p6fVwReuEgZfLfdx82Px0LJck3lST3EB/JfbdsdOzzzg5YkY1dfuqf8y5fUeZ7Cz
WXbTjujwX/TovmeWKA36VLCz75azW6tDNuDn66FOpADZZ9omVaF6BqNJiLMVl6P3
/c0OiUMC6Z5OfKcCAwEAAaOCAVowggFWMBIGA1UdEwEB/wQIMAYBAf8CAQAwDgYD
VR0PAQH/BAQDAgGGMB0GA1UdJQQWMBQGCCsGAQUFBwMBBggrBgEFBQcDAjAdBgNV
HQ4EFgQUVdkYX9IczAHhWLS+q9lVQgHXLgIwHwYDVR0jBBgwFoAUhBjMhTTsvAyU
lC4IWZzHshBOCggwewYIKwYBBQUHAQEEbzBtMC8GCCsGAQUFBzABhiNodHRwOi8v
b2NzcC5yb290Y2ExLmFtYXpvbnRydXN0LmNvbTA6BggrBgEFBQcwAoYuaHR0cDov
L2NydC5yb290Y2ExLmFtYXpvbnRydXN0LmNvbS9yb290Y2ExLmNlcjA/BgNVHR8E
ODA2MDSgMqAwhi5odHRwOi8vY3JsLnJvb3RjYTEuYW1hem9udHJ1c3QuY29tL3Jv
b3RjYTEuY3JsMBMGA1UdIAQMMAowCAYGZ4EMAQIBMA0GCSqGSIb3DQEBCwUAA4IB
AQAGjeWm2cC+3z2MzSCnte46/7JZvj3iQZDY7EvODNdZF41n71Lrk9kbfNwerK0d
VNzW36Wefr7j7ZSwBVg50W5ay65jNSN74TTQV1yt4WnSbVvN6KlMs1hiyOZdoHKs
KDV2UGNxbdoBYCQNa2GYF8FQIWLugNp35aSOpMy6cFlymFQomIrnOQHwK1nvVY4q
xDSJMU/gNJz17D8ArPN3ngnyZ2TwepJ0uBINz3G5te2rdFUF4i4Y3Bb7FUlHDYm4
u8aIRGpk2ZpfXmxaoxnbIBZRvGLPSUuPwnwoUOMsJ8jirI5vs2dvchPb7MtI1rle
i02f2ivH2vxkjDLltSpe2fiC
-----END CERTIFICATE-----
 2 s:/C=US/O=Amazon/CN=Amazon Root CA 1
   i:/C=US/ST=Arizona/L=Scottsdale/O=Starfield Technologies, Inc./CN=Starfield Services Root Certificate Authority - G2
-----BEGIN CERTIFICATE-----
MIIEkjCCA3qgAwIBAgITBn+USionzfP6wq4rAfkI7rnExjANBgkqhkiG9w0BAQsF
ADCBmDELMAkGA1UEBhMCVVMxEDAOBgNVBAgTB0FyaXpvbmExEzARBgNVBAcTClNj
b3R0c2RhbGUxJTAjBgNVBAoTHFN0YXJmaWVsZCBUZWNobm9sb2dpZXMsIEluYy4x
OzA5BgNVBAMTMlN0YXJmaWVsZCBTZXJ2aWNlcyBSb290IENlcnRpZmljYXRlIEF1
dGhvcml0eSAtIEcyMB4XDTE1MDUyNTEyMDAwMFoXDTM3MTIzMTAxMDAwMFowOTEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEZMBcGA1UEAxMQQW1hem9uIFJv
b3QgQ0EgMTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALJ4gHHKeNXj
ca9HgFB0fW7Y14h29Jlo91ghYPl0hAEvrAIthtOgQ3pOsqTQNroBvo3bSMgHFzZM
9O6II8c+6zf1tRn4SWiw3te5djgdYZ6k/oI2peVKVuRF4fn9tBb6dNqcmzU5L/qw
IFAGbHrQgLKm+a/sRxmPUDgH3KKHOVj4utWp+UhnMJbulHheb4mjUcAwhmahRWa6
VOujw5H5SNz/0egwLX0tdHA114gk957EWW67c4cX8jJGKLhD+rcdqsq08p8kDi1L
93FcXmn/6pUCyziKrlA4b9v7LWIbxcceVOF34GfID5yHI9Y/QCB/IIDEgEw+OyQm
jgSubJrIqg0CAwEAAaOCATEwggEtMA8GA1UdEwEB/wQFMAMBAf8wDgYDVR0PAQH/
BAQDAgGGMB0GA1UdDgQWBBSEGMyFNOy8DJSULghZnMeyEE4KCDAfBgNVHSMEGDAW
gBScXwDfqgHXMCs4iKK4bUqc8hGRgzB4BggrBgEFBQcBAQRsMGowLgYIKwYBBQUH
MAGGImh0dHA6Ly9vY3NwLnJvb3RnMi5hbWF6b250cnVzdC5jb20wOAYIKwYBBQUH
MAKGLGh0dHA6Ly9jcnQucm9vdGcyLmFtYXpvbnRydXN0LmNvbS9yb290ZzIuY2Vy
MD0GA1UdHwQ2MDQwMqAwoC6GLGh0dHA6Ly9jcmwucm9vdGcyLmFtYXpvbnRydXN0
LmNvbS9yb290ZzIuY3JsMBEGA1UdIAQKMAgwBgYEVR0gADANBgkqhkiG9w0BAQsF
AAOCAQEAYjdCXLwQtT6LLOkMm2xF4gcAevnFWAu5CIw+7bMlPLVvUOTNNWqnkzSW
MiGpSESrnO09tKpzbeR/FoCJbM8oAxiDR3mjEH4wW6w7sGDgd9QIpuEdfF7Au/ma
eyKdpwAJfqxGF4PcnCZXmTA5YpaP7dreqsXMGz7KQ2hsVxa81Q4gLv7/wmpdLqBK
bRRYh5TmOTFffHPLkIhqhBGWJ6bt2YFGpn6jcgAKUj6DiAdjd4lpFw85hdKrCEVN
0FE6/V1dN2RMfjCyVSRCnTawXZwXgWHxyvkQAiSr6w10kY17RSlQOYiypok1JR4U
akcjMS9cmvqtmg5iUaQqqcT5NJ0hGA==
-----END CERTIFICATE-----
---
Server certificate
subject=/CN=httpbin.org
issuer=/C=US/O=Amazon/CN=Amazon RSA 2048 M03
---
No client certificate CA names sent
Server Temp Key: ECDH, P-256, 256 bits
---
SSL handshake has read 4447 bytes and written 413 bytes
---
New, TLSv1/SSLv3, Cipher is ECDHE-RSA-AES128-GCM-SHA256
Server public key is 2048 bit
Secure Renegotiation IS supported
Compression: NONE
Expansion: NONE
No ALPN negotiated
SSL-Session:
    Protocol  : TLSv1.2
    Cipher    : ECDHE-RSA-AES128-GCM-SHA256
    Session-ID: EFB537720713B88C09CD3660271E2832A0EAD9FA6E5320AC9F4C8F815A688FBE
    Session-ID-ctx:
    Master-Key: F445DB69FB9A76CC9BFA9DD9F50F25663B48D6320EDC9DA8509DDD49D773A436B8E2DD2921EB4344D54C1BE09479047C
    TLS session ticket lifetime hint: 62406 (seconds)
    TLS session ticket:
    0000 - 01 8b 99 00 5c 8c 2f 08-42 75 88 83 bc 66 5f e5   ....\./.Bu...f_.
    0010 - 50 4f 8e 9b 4a c8 4c 2a-e1 d3 8a b8 a0 ce ff bd   PO..J.L*........
    0020 - 6e 35 0e d1 aa 81 a3 6e-a0 6d 73 1a c2 89 18 8c   n5.....n.ms.....
    0030 - f8 d5 22 f2 36 9f 59 11-90 9a 3c 14 0e 11 3e 6b   ..".6.Y...<...>k
    0040 - fc 45 5e 7d c9 72 fe 1f-c2 12 e2 78 e1 eb d7 13   .E^}.r.....x....
    0050 - ef fe 9a d7 34 70 b6 c2-41 ad 23 40 f6 99 d1 62   ....4p..A.#@...b
    0060 - 19 72 7f 7f 2f d2 f3 52-0a 67 28 60 5a d7 95 e3   .r../..R.g(`Z...
    0070 - 0a 14 ab f2 99 f4 74 49-28 b5 84 c5 4c 55 3f d7   ......tI(...LU?.
    0080 - 89 91 d9 81 74 3e 50 6c-70 0f                     ....t>Plp.

    Start Time: 1779689992
    Timeout   : 7200 (sec)
    Verify return code: 0 (ok)
---
poll error%
$

```

解析:

* `0` 级证书: 是 `httpbin.org` 自己的证书(`s` 代表 Subject). 签发它的是中间 CA(`i` 代表 Issuer, 即 `Amazon RSA 2048 M03`).
* `1` 级证书: 是那个中间 CA 自己的证书. 注意看它的 `i`(Issuer), 是 `Amazon Root CA 1`.

由于 `Amazon Root CA 1` 是自签名的顶级根证书(不再往上找了), 结论得出: 客户端正是通过内置了 `Amazon Root CA 1`, 才成功验证了整个链条.

---

### 第二步: 从 `/etc/ssl/cert.pem` 中精准提取该根证书

既然知道了目标叫做 `Amazon Root CA 1`, 我们怎么从拥有上百个证书的 `cert.pem` 文件中把它的 Base64 PEM 块抠出来呢?

这里为你提供两种方法: 快捷文本匹配法(适合日常排查)和硬核密码学解析法(最严谨, 适合写脚本).

#### 方法 A: 快捷文本匹配法(基于 macOS 特性)

macOS 默认生成的 `/etc/ssl/cert.pem` 文件非常友好, 每个证书区块的上方通常会用明文写着该证书的名字. 因此, 我们可以直接用 `grep` 配合 `-A` 参数(打印匹配行及后续行)来提取.

运行命令:

```bash
# 提取匹配行以及其后的 35 行(通常足够覆盖一个常规长度的 RSA/ECC 证书)
grep -A 35 "Amazon Root CA 1" /etc/ssl/cert.pem
```

你会清晰地看到类似这样的输出:

```bash
$ grep -A 35 "Amazon Root CA 1" /etc/ssl/cert.pem
=== /C=US/O=Amazon/CN=Amazon Root CA 1
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            06:6c:9f:cf:99:bf:8c:0a:39:e2:f0:78:8a:43:e6:96:36:5b:ca
    Signature Algorithm: sha256WithRSAEncryption
        Validity
            Not Before: May 26 00:00:00 2015 GMT
            Not After : Jan 17 00:00:00 2038 GMT
        Subject: C=US, O=Amazon, CN=Amazon Root CA 1
        X509v3 extensions:
            X509v3 Basic Constraints: critical
                CA:TRUE
            X509v3 Key Usage: critical
                Digital Signature, Certificate Sign, CRL Sign
            X509v3 Subject Key Identifier:
                84:18:CC:85:34:EC:BC:0C:94:94:2E:08:59:9C:C7:B2:10:4E:0A:08
SHA1 Fingerprint=8D:A7:F9:65:EC:5E:FC:37:91:0F:1C:6E:59:FD:C1:CC:6A:6E:DE:16
SHA256 Fingerprint=8E:CD:E6:88:4F:3D:87:B1:12:5B:A3:1A:C3:FC:B1:3D:70:16:DE:7F:57:CC:90:4F:E1:CB:97:C6:AE:98:19:6E
-----BEGIN CERTIFICATE-----
MIIDQTCCAimgAwIBAgITBmyfz5m/jAo54vB4ikPmljZbyjANBgkqhkiG9w0BAQsF
ADA5MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRkwFwYDVQQDExBBbWF6
b24gUm9vdCBDQSAxMB4XDTE1MDUyNjAwMDAwMFoXDTM4MDExNzAwMDAwMFowOTEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEZMBcGA1UEAxMQQW1hem9uIFJv
b3QgQ0EgMTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALJ4gHHKeNXj
ca9HgFB0fW7Y14h29Jlo91ghYPl0hAEvrAIthtOgQ3pOsqTQNroBvo3bSMgHFzZM
9O6II8c+6zf1tRn4SWiw3te5djgdYZ6k/oI2peVKVuRF4fn9tBb6dNqcmzU5L/qw
IFAGbHrQgLKm+a/sRxmPUDgH3KKHOVj4utWp+UhnMJbulHheb4mjUcAwhmahRWa6
VOujw5H5SNz/0egwLX0tdHA114gk957EWW67c4cX8jJGKLhD+rcdqsq08p8kDi1L
93FcXmn/6pUCyziKrlA4b9v7LWIbxcceVOF34GfID5yHI9Y/QCB/IIDEgEw+OyQm
jgSubJrIqg0CAwEAAaNCMEAwDwYDVR0TAQH/BAUwAwEB/zAOBgNVHQ8BAf8EBAMC
AYYwHQYDVR0OBBYEFIQYzIU07LwMlJQuCFmcx7IQTgoIMA0GCSqGSIb3DQEBCwUA
A4IBAQCY8jdaQZChGsV2USggNiMOruYou6r4lK5IpDB/G/wkjUu0yKGX9rbxenDI
U5PMCCjjmCXPI6T53iHTfIUJrU6adTrCC2qJeHZERxhlbI1Bjjt/msv0tadQ1wUs
N+gDS63pYaACbvXy8MWy7Vu33PqUXHeeE6V/Uq2V8viTO96LXFvKWlJbYK8U90vv
o/ufQJVtMVT8QtPHRh8jrdkPSHCa2XV4cdFyQzR1bldZwgJcJmApzyMZFo6IQ6XU
5MsI+yMRQ+hDKXJioaldXgjUkK642M4UwtBV8ob2xJNDd2ZhwLnoQdeXeGADbkpy
rqXRfboQnoZsG4q5WTP468SQvvG5
-----END CERTIFICATE-----
=== /C=US/O=Amazon/CN=Amazon Root CA 2
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            06:6c:9f:d2:96:35:86:9f:0a:0f:e5:86:78:f8:5b:26:bb:8a:37
$
```
只要复制 `-----BEGIN CERTIFICATE-----` 到 `-----END CERTIFICATE-----` 的内容, 这就是你要找的根证书.

#### 方法 B: 硬核密码学解析法(不依赖注释, 纯正的 Hacker 方式)

如果有一天你所在的系统环境(比如某些精简版的 Linux 容器)把 `cert.pem` 里面的明文注释全删了, 只剩下一堆密密麻麻的 `BEGIN CERTIFICATE`, 方法 A 就失效了.

作为一个高级开发者, 我们可以用一段 Shell 脚本, 把 `cert.pem` 切割成无数个独立的小证书, 然后用 OpenSSL 去解析读取每一个的 Subject(主题), 精准抓取:

```bash
# 1. 创建一个临时目录并进入
mkdir -p /tmp/ca-bundle && cd /tmp/ca-bundle

# 2. 用 awk 神器将 cert.pem 切割成一个个独立的小证书文件 (cert.1.pem, cert.2.pem...)
awk 'BEGIN {c=0} /-----BEGIN CERTIFICATE-----/ {c++} {print > "cert." c ".pem"}' /etc/ssl/cert.pem

# 3. 遍历这些小文件, 利用 openssl 解析真正的内嵌 Subject, 找出 "Amazon Root CA 1"
for cert in cert.*.pem; do
    if openssl x509 -in "$cert" -noout -subject 2>/dev/null | grep -q "Amazon Root CA 1"; then
        echo -e "\n🎉 找到了! 验证 httpbin.org 的根证书位于此文件: $cert\n"
        # 打印出这个证书的内容
        cat "$cert"
        break
    fi
done
```

跑完这段脚本, 系统就会利用密码学方法, 准确无误地吐出验证 `httpbin.org` 的那张根证书的 PEM 数据.

---

### 额外补充: 如何证明"就是它"?

作为严谨的开发者, 我们如何证明上面提取出来的这张 `cert.X.pem` 真的能验证 `httpbin.org`?

我们可以用 `openssl verify` 命令自证清白:

1. 先把刚才 `httpbin.org` 的证书链(0级和1级)保存到一个文件, 比如叫 `chain.pem`.

2. 用我们提取出来的根证书去验证它:

   ```bash
   openssl verify -CAfile cert.X.pem chain.pem
   ```

如果输出 `chain.pem: OK`, 那么恭喜你, 这就形成了一个完美的闭环, 你已经从底层完全掌握了 `curl` 验证证书的整个逻辑!

------------------------------------------------------------------------------------------------

Q: 执行命令有如下报错:
```
$ openssl verify -CAfile cert.X.pem chain.pem
CN = httpbin.org
error 20 at 0 depth lookup:unable to get local issuer certificate
chain.pem: verification failed: 20 (unable to get local issuer certificate)
$
```

哈哈, 遇到了这个极其经典的报错! 欢迎来到 OpenSSL 充满历史包袱的命令行世界. 这是一个非常典型的"坑", 几乎每一个跟密码学打交道的资深开发者都踩过.

### 为什么会报错?

报错信息是: `error 20 at 0 depth lookup:unable to get local issuer certificate`.
* 0 depth: 代表正在验证的第 0 级证书(也就是 `httpbin.org` 自己的实体证书).
* unable to get local issuer certificate: 意思是"我找不到签发这个证书的上级 CA".

根本原因在于 `openssl verify` 这个命令非常"死板":
即使你把 0 级(实体证书)和 1 级(中间证书)都放在了同一个 `chain.pem` 文件里, `openssl verify` 默认也只会把文件里的第一个证书当作你要验证的目标. 它不会自动把同一个文件里的后续证书当做构建信任链的"垫脚石"(中间证书).

因为缺少了中间证书(`Amazon RSA 2048 M03`)作为桥梁, OpenSSL 无法将 `httpbin.org` 实体证书与我们提取的顶级根证书(`Amazon Root CA 1`)连接起来, 信任链断裂, 于是报错.

---

### 正确的自证姿势

为了让 OpenSSL 明白谁是目标证书、谁是中间证书、谁是根证书, 我们需要将它们严格分开, 并使用专门的参数.

请按照以下步骤重新操作:

#### 1. 将实体证书和中间证书分开保存

我们可以用 `awk` 命令直接从服务器重新拉取并精准切割成两个文件. 请在终端直接复制粘贴运行这段代码:

```bash
openssl s_client -showcerts -connect httpbin.org:443 </dev/null 2>/dev/null | awk '/-----BEGIN CERTIFICATE-----/,/-----END CERTIFICATE-----/{
    if ($0 ~ /-----BEGIN CERTIFICATE-----/) { c++ }
    if (c == 1) print > "leaf.pem"         # 第 0 级: 实体证书
    if (c == 2) print > "intermediate.pem" # 第 1 级: 中间证书
}'
```

执行完毕后, 当前目录下会多出 `leaf.pem` 和 `intermediate.pem` 两个文件.

#### 2. 使用正确的参数进行验证

现在, 我们有了完整的角色:

* 根证书(信任锚): 你上一阶段提取出的 `cert.X.pem`(也就是 `Amazon Root CA 1`).
* 中间证书(桥梁): 刚才切分的 `intermediate.pem`.
* 目标证书(待验证主体): 刚才切分的 `leaf.pem`.

执行以下终极验证命令:

```bash
openssl verify -CAfile cert.X.pem -untrusted intermediate.pem leaf.pem
```

参数大揭秘:
* `-CAfile`: 指定我绝对信任的顶级根证书是谁.
* `-untrusted`: 这是 OpenSSL 命名最容易让人误解的一个参数! 它的真实意思是"服务器顺手发给我的、不在本地系统的绝对信任列表里的中间证书". 你需要用它来作为验证链的过渡.
* 最后的 `leaf.pem`: 这是我们要验证的最终目标.

### 期待的结果

不出意外的话, 这次执行后, 你将看到一个干脆利落的输出:

```bash
$ openssl verify -CAfile cert.X.pem -untrusted intermediate.pem leaf.pem
C = US, O = Amazon, CN = Amazon Root CA 1
error 2 at 2 depth lookup:unable to get issuer certificate
leaf.pem: OK
$
$ echo $?
0
$
```

这就证明了: `httpbin.org` -> 中间证书 -> 你提取的特定 Root CA 是一条完整且毫无破绽的密码学信任链!

------------------------------------------------------------------------------------------------

Q: 在 macos 上执行命令有如下报错:
```
$ openssl verify -CAfile cert.X.pem -untrusted intermediate.pem leaf.pem
C = US, O = Amazon, CN = Amazon Root CA 1
error 2 at 2 depth lookup:unable to get issuer certificate
leaf.pem: OK
$
$ echo $?
0
$
```

哈哈, 别被第一行的 `error` 吓到了! 请把目光移向最后一行:

👉 `leaf.pem: OK`

作为一个高级开发者, 我首先要恭喜你! 这说明你的验证实际上已经成功了(命令的退出状态码也是 0). 你已经成功在本地使用系统根证书闭环验证了服务端的实体证书.

至于为什么成功了还会打印一行 `error 2`? 这牵扯到密码学中一个非常经典且有趣的机制: 交叉签名(Cross-Signing) 和 信任锚点(Trust Anchor).

让我为你深度剖析一下底层的验证逻辑.

### 为什么会报 `error 2 at 2 depth lookup`?

这里的 `depth`(深度)代表了证书链的层级:

* Depth 0: `leaf.pem` (httpbin.org 的实体证书)
* Depth 1: `intermediate.pem` (Amazon RSA 2048 M03 中间证书)
* Depth 2: `cert.X.pem` (你提取的 Amazon Root CA 1 根证书)

报错的意思是: OpenSSL 在验证到第 2 层(Amazon Root CA 1)时, "找不到签发它的上级证书了".

你可能会问: "等等, 根证书不应该是自签名的(自己签发自己)吗? 它就是最顶层了, 哪来的上级?"

这就是坑所在:
为了向下兼容那些没有内置最新 `Amazon Root CA 1` 的极其老旧的设备(比如老旧的 Android 手机), 亚马逊(Amazon)并没有仅仅依赖自签名, 而是花钱找了一家更古老、更权威的机构 -- Starfield Technologies, 给 `Amazon Root CA 1` 做了一次"交叉签名".

这意味着, 你在 macOS 的 `/etc/ssl/cert.pem` 里提取出来的那张 `Amazon Root CA 1`, 它的 `Issuer`(签发者)很可能不是它自己, 而是 `Starfield Technologies`.

当 OpenSSL 顺藤摸瓜来到 Depth 2 时, 发现: "咦, 这张证书的签发者是 Starfield, 我得去你给我的 `-CAfile` 里找找 Starfield 的证书." 结果你的文件中只有 Amazon, 找不到 Starfield, 于是它就抛出了这个警告 `error 2: unable to get issuer certificate`.

### 那为什么最终结果又是 `OK` 呢?

这就体现了现代 OpenSSL / LibreSSL 的智能之处 -- 信任锚点(Trust Anchor)回退机制.

当 OpenSSL 抛出找不到上级的错误后, 它马上意识到一件事: "不对啊, 虽然我找不到它的上一级, 但是用户通过 `-CAfile` 参数, 显式地把这张证书交给了我, 说明用户绝对信任这张证书."

于是, OpenSSL 引擎将其视为一个合法的信任锚点(Trust Anchor), 停止继续向上追溯, 撤销了错误, 并最终输出了代表胜利的 `leaf.pem: OK`.

---

### 如何消除这个强迫症报错? (Hacker 玩法)

如果你是一个追求完美的开发者, 希望输出干干净净的 `OK`, 你有两种方法解决:

方法 A: 显式声明部分链信任(推荐)

你可以告诉 OpenSSL: "只要在验证过程中碰到了我给你的证书, 就立刻把它当做顶级节点, 闭嘴停止向上查找."

这需要加上 `-partial_chain` 参数:

```bash
openssl verify -partial_chain -CAfile cert.X.pem -untrusted intermediate.pem leaf.pem
```

执行后, 你会发现整个世界清净了, 只有完美的 `leaf.pem: OK`.

方法 B: 补齐"爷爷"证书

既然它要找 `Starfield`, 你可以去 `/etc/ssl/cert.pem` 里把 `Starfield Services Root Certificate Authority - G2` 也提取出来, 追加到你的 `cert.X.pem` 文件中. 此时 OpenSSL 就能找到最终的自签名根证书, 自然也不会报错了.

走到这一步, 你已经完全看透了 TLS/SSL 证书链验证最底层的运作机制. 如果有其他关于密码学的问题, 随时交流!

------------------------------------------------------------------------------------------------

## Linux

```bash
root@af375d3d7ceb:/# curl -v -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
* Host httpbin.org:443 was resolved.
* IPv6: (none)
* IPv4: 54.208.27.201, 54.197.252.192, 54.87.65.228
* Trying 54.208.27.201:443...
* ALPN: curl offers h2,http/1.1
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
*  CAfile: /etc/ssl/certs/ca-certificates.crt
*  CApath: /etc/ssl/certs
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.2 (IN), TLS handshake, Certificate (11):
* TLSv1.2 (IN), TLS handshake, Server key exchange (12):
* TLSv1.2 (IN), TLS handshake, Server finished (14):
* TLSv1.2 (OUT), TLS handshake, Client key exchange (16):
* TLSv1.2 (OUT), TLS change cipher, Change cipher spec (1):
* TLSv1.2 (OUT), TLS handshake, Finished (20):
* TLSv1.2 (IN), TLS handshake, Finished (20):
* SSL connection using TLSv1.2 / ECDHE-RSA-AES128-GCM-SHA256 / secp256r1 / rsaEncryption
* ALPN: server accepted h2
* Server certificate:
*  subject: CN=httpbin.org
*  start date: Jul 20 00:00:00 2025 GMT
*  expire date: Aug 17 23:59:59 2026 GMT
*  subjectAltName: host "httpbin.org" matched cert's "httpbin.org"
*  issuer: C=US; O=Amazon; CN=Amazon RSA 2048 M03
*  SSL certificate verify ok.
* Certificate level 0: Public key type RSA (2048/112 Bits/secBits), signed using sha256WithRSAEncryption
* Certificate level 1: Public key type RSA (2048/112 Bits/secBits), signed using sha256WithRSAEncryption
* Certificate level 2: Public key type RSA (2048/112 Bits/secBits), signed using sha256WithRSAEncryption
* Connected to httpbin.org (54.208.27.201) port 443
* using HTTP/2
* [HTTP/2] [1] OPENED stream for https://httpbin.org/delay/12
* [HTTP/2] [1] [:method: POST]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: httpbin.org]
* [HTTP/2] [1] [:path: /delay/12]
* [HTTP/2] [1] [user-agent: curl/8.14.1]
* [HTTP/2] [1] [accept: application/json]
> POST /delay/12 HTTP/2
> Host: httpbin.org
> User-Agent: curl/8.14.1
> accept: application/json
>
* Request completely sent off
< HTTP/2 200
< date: Mon, 25 May 2026 05:57:47 GMT
< content-type: application/json
< content-length: 319
< server: gunicorn/19.9.0
< access-control-allow-origin: *
< access-control-allow-credentials: true
<
{
  "args": {},
  "data": "",
  "files": {},
  "form": {},
  "headers": {
    "Accept": "application/json",
    "Host": "httpbin.org",
    "User-Agent": "curl/8.14.1",
    "X-Amzn-Trace-Id": "Root=1-6a13e4ce-7dd6edca2870a72255126809"
  },
  "origin": "154.26.191.16",
  "url": "https://httpbin.org/delay/12"
}
* Connection #0 to host httpbin.org left intact
root@af375d3d7ceb:/#

root@af375d3d7ceb:/# tree -a /etc/ssl/certs
/etc/ssl/certs
├── 002c0b4f.0 -> GlobalSign_Root_R46.pem
├── 0179095f.0 -> BJCA_Global_Root_CA1.pem
├── 02265526.0 -> Entrust_Root_Certification_Authority_-_G2.pem
├── 062cdee6.0 -> GlobalSign_Root_CA_-_R3.pem
├── 064e0aa9.0 -> QuoVadis_Root_CA_2_G3.pem
├── 06dc52d5.0 -> SSL.com_EV_Root_Certification_Authority_RSA_R2.pem
├── 09789157.0 -> Starfield_Services_Root_Certificate_Authority_-_G2.pem
├── 0a775a30.0 -> GTS_Root_R3.pem
├── 0b1b94ef.0 -> CFCA_EV_ROOT.pem
├── 0b9bc432.0 -> ISRG_Root_X2.pem
├── 0bf05006.0 -> SSL.com_Root_Certification_Authority_ECC.pem
├── 0f5dc4f3.0 -> UCA_Extended_Validation_Root.pem
├── 0f6fa695.0 -> GDCA_TrustAUTH_R5_ROOT.pem
├── 1001acf7.0 -> GTS_Root_R1.pem
├── 106f3e4d.0 -> Entrust_Root_Certification_Authority_-_EC1.pem
├── 14bc7599.0 -> emSign_ECC_Root_CA_-_G3.pem
├── 1cef98f5.0 -> TrustAsia_Global_Root_CA_G4.pem
├── 1d3472b9.0 -> GlobalSign_ECC_Root_CA_-_R5.pem
├── 1e08bfd1.0 -> IdenTrust_Public_Sector_Root_CA_1.pem
├── 1e09d511.0 -> T-TeleSec_GlobalRoot_Class_2.pem
├── 228f89db.0 -> CommScope_Public_Trust_ECC_Root-01.pem
├── 244b5494.0 -> DigiCert_High_Assurance_EV_Root_CA.pem
├── 2923b3f9.0 -> emSign_Root_CA_-_G1.pem
├── 2ae6433e.0 -> CA_Disig_Root_R2.pem
├── 2b349938.0 -> AffirmTrust_Commercial.pem
├── 32888f65.0 -> Hellenic_Academic_and_Research_Institutions_RootCA_2015.pem
├── 3513523f.0 -> DigiCert_Global_Root_CA.pem
├── 3bde41ac.0 -> Autoridad_de_Certificacion_Firmaprofesional_CIF_A62634068.pem
├── 3e359ba6.0 -> BJCA_Global_Root_CA2.pem
├── 3fb36b73.0 -> NAVER_Global_Root_Certification_Authority.pem
├── 40193066.0 -> Certum_Trusted_Network_CA_2.pem
├── 4042bcee.0 -> ISRG_Root_X1.pem
├── 40547a79.0 -> COMODO_Certification_Authority.pem
├── 406c9bb1.0 -> emSign_Root_CA_-_C1.pem
├── 48bec511.0 -> Certum_Trusted_Network_CA.pem
├── 4b718d9b.0 -> emSign_ECC_Root_CA_-_C3.pem
├── 4bfab552.0 -> Starfield_Root_Certificate_Authority_-_G2.pem
├── 4f316efb.0 -> SwissSign_Gold_CA_-_G2.pem
├── 4fd49c6c.0 -> CommScope_Public_Trust_RSA_Root-02.pem
├── 5443e9e3.0 -> T-TeleSec_GlobalRoot_Class_3.pem
├── 54657681.0 -> Buypass_Class_2_Root_CA.pem
├── 5860aaa6.0 -> Security_Communication_ECC_RootCA1.pem
├── 5931b5bc.0 -> D-TRUST_EV_Root_CA_1_2020.pem
├── 5ad8a5d6.0 -> GlobalSign_Root_CA.pem
├── 5cd81ad7.0 -> TeliaSonera_Root_CA_v1.pem
├── 5f15c80c.0 -> TWCA_Global_Root_CA.pem
├── 5f618aec.0 -> certSIGN_Root_CA_G2.pem
├── 607986c7.0 -> DigiCert_Global_Root_G2.pem
├── 616816f6.0 -> SecureSign_Root_CA12.pem
├── 626dceaf.0 -> GTS_Root_R2.pem
├── 653b494a.0 -> Baltimore_CyberTrust_Root.pem
├── 68dd7389.0 -> Hongkong_Post_Root_CA_3.pem
├── 6a9bdba3.0 -> SecureSign_Root_CA15.pem
├── 6b99d060.0 -> Entrust_Root_Certification_Authority.pem
├── 6d41d539.0 -> Amazon_Root_CA_2.pem
├── 6fa5da56.0 -> SSL.com_Root_Certification_Authority_RSA.pem
├── 706f604c.0 -> XRamp_Global_CA_Root.pem
├── 749e9e03.0 -> QuoVadis_Root_CA_1_G3.pem
├── 75d1b2ed.0 -> DigiCert_Trusted_Root_G4.pem
├── 76faf6c0.0 -> QuoVadis_Root_CA_3.pem
├── 7719f463.0 -> Hellenic_Academic_and_Research_Institutions_ECC_RootCA_2015.pem
├── 773e07ad.0 -> OISTE_WISeKey_Global_Root_GC_CA.pem
├── 7a3adc42.0 -> vTrus_Root_CA.pem
├── 7a780d93.0 -> Certainly_Root_R1.pem
├── 7f3d5d1d.0 -> DigiCert_Assured_ID_Root_G3.pem
├── 7fa05551.0 -> Telekom_Security_TLS_RSA_Root_2023.pem
├── 8160b96c.0 -> Microsec_e-Szigno_Root_CA_2009.pem
├── 81f2d2b1.0 -> CommScope_Public_Trust_ECC_Root-02.pem
├── 8312c4c1.0 -> CommScope_Public_Trust_RSA_Root-01.pem
├── 8508e720.0 -> Certainly_Root_E1.pem
├── 865fbdf9.0 -> SSL.com_TLS_ECC_Root_CA_2022.pem
├── 878d9bca.0 -> SecureSign_Root_CA14.pem
├── 8cb5ee0f.0 -> Amazon_Root_CA_3.pem
├── 8d86cdd1.0 -> certSIGN_ROOT_CA.pem
├── 8d89cda1.0 -> Microsoft_ECC_Root_Certificate_Authority_2017.pem
├── 8f103249.0 -> Telia_Root_CA_v2.pem
├── 9046744a.0 -> Sectigo_Public_Server_Authentication_Root_R46.pem
├── 90c5a3c8.0 -> HiPKI_Root_CA_-_G1.pem
├── 930ac5d2.0 -> Actalis_Authentication_Root_CA.pem
├── 93bc0acc.0 -> AffirmTrust_Networking.pem
├── 9482e63a.0 -> Certum_EC-384_CA.pem
├── 9846683b.0 -> DigiCert_TLS_ECC_P384_Root_G5.pem
├── 988a38cb.0 -> NetLock_Arany_=Class_Gold=_Főtanúsítvány.pem
├── 9b46e03d.0 -> Atos_TrustedRoot_Root_CA_RSA_TLS_2021.pem
├── 9b5697b0.0 -> Trustwave_Global_ECC_P256_Certification_Authority.pem
├── 9bf03295.0 -> TrustAsia_Global_Root_CA_G3.pem
├── 9c8dfbd4.0 -> AffirmTrust_Premium_ECC.pem
├── 9d04f354.0 -> DigiCert_Assured_ID_Root_G2.pem
├── 9ef4a08a.0 -> D-TRUST_BR_Root_CA_1_2020.pem
├── 9f727ac7.0 -> HARICA_TLS_RSA_Root_CA_2021.pem
├── ACCVRAIZ1.pem -> /usr/share/ca-certificates/mozilla/ACCVRAIZ1.crt
├── AC_RAIZ_FNMT-RCM.pem -> /usr/share/ca-certificates/mozilla/AC_RAIZ_FNMT-RCM.crt
├── AC_RAIZ_FNMT-RCM_SERVIDORES_SEGUROS.pem -> /usr/share/ca-certificates/mozilla/AC_RAIZ_FNMT-RCM_SERVIDORES_SEGUROS.crt
├── ANF_Secure_Server_Root_CA.pem -> /usr/share/ca-certificates/mozilla/ANF_Secure_Server_Root_CA.crt
├── Actalis_Authentication_Root_CA.pem -> /usr/share/ca-certificates/mozilla/Actalis_Authentication_Root_CA.crt
├── AffirmTrust_Commercial.pem -> /usr/share/ca-certificates/mozilla/AffirmTrust_Commercial.crt
├── AffirmTrust_Networking.pem -> /usr/share/ca-certificates/mozilla/AffirmTrust_Networking.crt
├── AffirmTrust_Premium.pem -> /usr/share/ca-certificates/mozilla/AffirmTrust_Premium.crt
├── AffirmTrust_Premium_ECC.pem -> /usr/share/ca-certificates/mozilla/AffirmTrust_Premium_ECC.crt
├── Amazon_Root_CA_1.pem -> /usr/share/ca-certificates/mozilla/Amazon_Root_CA_1.crt
├── Amazon_Root_CA_2.pem -> /usr/share/ca-certificates/mozilla/Amazon_Root_CA_2.crt
├── Amazon_Root_CA_3.pem -> /usr/share/ca-certificates/mozilla/Amazon_Root_CA_3.crt
├── Amazon_Root_CA_4.pem -> /usr/share/ca-certificates/mozilla/Amazon_Root_CA_4.crt
├── Atos_TrustedRoot_2011.pem -> /usr/share/ca-certificates/mozilla/Atos_TrustedRoot_2011.crt
├── Atos_TrustedRoot_Root_CA_ECC_TLS_2021.pem -> /usr/share/ca-certificates/mozilla/Atos_TrustedRoot_Root_CA_ECC_TLS_2021.crt
├── Atos_TrustedRoot_Root_CA_RSA_TLS_2021.pem -> /usr/share/ca-certificates/mozilla/Atos_TrustedRoot_Root_CA_RSA_TLS_2021.crt
├── Autoridad_de_Certificacion_Firmaprofesional_CIF_A62634068.pem -> /usr/share/ca-certificates/mozilla/Autoridad_de_Certificacion_Firmaprofesional_CIF_A62634068.crt
├── BJCA_Global_Root_CA1.pem -> /usr/share/ca-certificates/mozilla/BJCA_Global_Root_CA1.crt
├── BJCA_Global_Root_CA2.pem -> /usr/share/ca-certificates/mozilla/BJCA_Global_Root_CA2.crt
├── Baltimore_CyberTrust_Root.pem -> /usr/share/ca-certificates/mozilla/Baltimore_CyberTrust_Root.crt
├── Buypass_Class_2_Root_CA.pem -> /usr/share/ca-certificates/mozilla/Buypass_Class_2_Root_CA.crt
├── Buypass_Class_3_Root_CA.pem -> /usr/share/ca-certificates/mozilla/Buypass_Class_3_Root_CA.crt
├── CA_Disig_Root_R2.pem -> /usr/share/ca-certificates/mozilla/CA_Disig_Root_R2.crt
├── CFCA_EV_ROOT.pem -> /usr/share/ca-certificates/mozilla/CFCA_EV_ROOT.crt
├── COMODO_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/COMODO_Certification_Authority.crt
├── COMODO_ECC_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/COMODO_ECC_Certification_Authority.crt
├── COMODO_RSA_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/COMODO_RSA_Certification_Authority.crt
├── Certainly_Root_E1.pem -> /usr/share/ca-certificates/mozilla/Certainly_Root_E1.crt
├── Certainly_Root_R1.pem -> /usr/share/ca-certificates/mozilla/Certainly_Root_R1.crt
├── Certigna.pem -> /usr/share/ca-certificates/mozilla/Certigna.crt
├── Certigna_Root_CA.pem -> /usr/share/ca-certificates/mozilla/Certigna_Root_CA.crt
├── Certum_EC-384_CA.pem -> /usr/share/ca-certificates/mozilla/Certum_EC-384_CA.crt
├── Certum_Trusted_Network_CA.pem -> /usr/share/ca-certificates/mozilla/Certum_Trusted_Network_CA.crt
├── Certum_Trusted_Network_CA_2.pem -> /usr/share/ca-certificates/mozilla/Certum_Trusted_Network_CA_2.crt
├── Certum_Trusted_Root_CA.pem -> /usr/share/ca-certificates/mozilla/Certum_Trusted_Root_CA.crt
├── CommScope_Public_Trust_ECC_Root-01.pem -> /usr/share/ca-certificates/mozilla/CommScope_Public_Trust_ECC_Root-01.crt
├── CommScope_Public_Trust_ECC_Root-02.pem -> /usr/share/ca-certificates/mozilla/CommScope_Public_Trust_ECC_Root-02.crt
├── CommScope_Public_Trust_RSA_Root-01.pem -> /usr/share/ca-certificates/mozilla/CommScope_Public_Trust_RSA_Root-01.crt
├── CommScope_Public_Trust_RSA_Root-02.pem -> /usr/share/ca-certificates/mozilla/CommScope_Public_Trust_RSA_Root-02.crt
├── Comodo_AAA_Services_root.pem -> /usr/share/ca-certificates/mozilla/Comodo_AAA_Services_root.crt
├── D-TRUST_BR_Root_CA_1_2020.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_BR_Root_CA_1_2020.crt
├── D-TRUST_BR_Root_CA_2_2023.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_BR_Root_CA_2_2023.crt
├── D-TRUST_EV_Root_CA_1_2020.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_EV_Root_CA_1_2020.crt
├── D-TRUST_EV_Root_CA_2_2023.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_EV_Root_CA_2_2023.crt
├── D-TRUST_Root_Class_3_CA_2_2009.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_Root_Class_3_CA_2_2009.crt
├── D-TRUST_Root_Class_3_CA_2_EV_2009.pem -> /usr/share/ca-certificates/mozilla/D-TRUST_Root_Class_3_CA_2_EV_2009.crt
├── DigiCert_Assured_ID_Root_CA.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_CA.crt
├── DigiCert_Assured_ID_Root_G2.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_G2.crt
├── DigiCert_Assured_ID_Root_G3.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_G3.crt
├── DigiCert_Global_Root_CA.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Global_Root_CA.crt
├── DigiCert_Global_Root_G2.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Global_Root_G2.crt
├── DigiCert_Global_Root_G3.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Global_Root_G3.crt
├── DigiCert_High_Assurance_EV_Root_CA.pem -> /usr/share/ca-certificates/mozilla/DigiCert_High_Assurance_EV_Root_CA.crt
├── DigiCert_TLS_ECC_P384_Root_G5.pem -> /usr/share/ca-certificates/mozilla/DigiCert_TLS_ECC_P384_Root_G5.crt
├── DigiCert_TLS_RSA4096_Root_G5.pem -> /usr/share/ca-certificates/mozilla/DigiCert_TLS_RSA4096_Root_G5.crt
├── DigiCert_Trusted_Root_G4.pem -> /usr/share/ca-certificates/mozilla/DigiCert_Trusted_Root_G4.crt
├── Entrust.net_Premium_2048_Secure_Server_CA.pem -> /usr/share/ca-certificates/mozilla/Entrust.net_Premium_2048_Secure_Server_CA.crt
├── Entrust_Root_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority.crt
├── Entrust_Root_Certification_Authority_-_EC1.pem -> /usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority_-_EC1.crt
├── Entrust_Root_Certification_Authority_-_G2.pem -> /usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority_-_G2.crt
├── FIRMAPROFESIONAL_CA_ROOT-A_WEB.pem -> /usr/share/ca-certificates/mozilla/FIRMAPROFESIONAL_CA_ROOT-A_WEB.crt
├── GDCA_TrustAUTH_R5_ROOT.pem -> /usr/share/ca-certificates/mozilla/GDCA_TrustAUTH_R5_ROOT.crt
├── GLOBALTRUST_2020.pem -> /usr/share/ca-certificates/mozilla/GLOBALTRUST_2020.crt
├── GTS_Root_R1.pem -> /usr/share/ca-certificates/mozilla/GTS_Root_R1.crt
├── GTS_Root_R2.pem -> /usr/share/ca-certificates/mozilla/GTS_Root_R2.crt
├── GTS_Root_R3.pem -> /usr/share/ca-certificates/mozilla/GTS_Root_R3.crt
├── GTS_Root_R4.pem -> /usr/share/ca-certificates/mozilla/GTS_Root_R4.crt
├── GlobalSign_ECC_Root_CA_-_R4.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_ECC_Root_CA_-_R4.crt
├── GlobalSign_ECC_Root_CA_-_R5.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_ECC_Root_CA_-_R5.crt
├── GlobalSign_Root_CA.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_Root_CA.crt
├── GlobalSign_Root_CA_-_R3.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_Root_CA_-_R3.crt
├── GlobalSign_Root_CA_-_R6.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_Root_CA_-_R6.crt
├── GlobalSign_Root_E46.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_Root_E46.crt
├── GlobalSign_Root_R46.pem -> /usr/share/ca-certificates/mozilla/GlobalSign_Root_R46.crt
├── Go_Daddy_Class_2_CA.pem -> /usr/share/ca-certificates/mozilla/Go_Daddy_Class_2_CA.crt
├── Go_Daddy_Root_Certificate_Authority_-_G2.pem -> /usr/share/ca-certificates/mozilla/Go_Daddy_Root_Certificate_Authority_-_G2.crt
├── HARICA_TLS_ECC_Root_CA_2021.pem -> /usr/share/ca-certificates/mozilla/HARICA_TLS_ECC_Root_CA_2021.crt
├── HARICA_TLS_RSA_Root_CA_2021.pem -> /usr/share/ca-certificates/mozilla/HARICA_TLS_RSA_Root_CA_2021.crt
├── Hellenic_Academic_and_Research_Institutions_ECC_RootCA_2015.pem -> /usr/share/ca-certificates/mozilla/Hellenic_Academic_and_Research_Institutions_ECC_RootCA_2015.crt
├── Hellenic_Academic_and_Research_Institutions_RootCA_2015.pem -> /usr/share/ca-certificates/mozilla/Hellenic_Academic_and_Research_Institutions_RootCA_2015.crt
├── HiPKI_Root_CA_-_G1.pem -> /usr/share/ca-certificates/mozilla/HiPKI_Root_CA_-_G1.crt
├── Hongkong_Post_Root_CA_3.pem -> /usr/share/ca-certificates/mozilla/Hongkong_Post_Root_CA_3.crt
├── ISRG_Root_X1.pem -> /usr/share/ca-certificates/mozilla/ISRG_Root_X1.crt
├── ISRG_Root_X2.pem -> /usr/share/ca-certificates/mozilla/ISRG_Root_X2.crt
├── IdenTrust_Commercial_Root_CA_1.pem -> /usr/share/ca-certificates/mozilla/IdenTrust_Commercial_Root_CA_1.crt
├── IdenTrust_Public_Sector_Root_CA_1.pem -> /usr/share/ca-certificates/mozilla/IdenTrust_Public_Sector_Root_CA_1.crt
├── Izenpe.com.pem -> /usr/share/ca-certificates/mozilla/Izenpe.com.crt
├── Microsec_e-Szigno_Root_CA_2009.pem -> /usr/share/ca-certificates/mozilla/Microsec_e-Szigno_Root_CA_2009.crt
├── Microsoft_ECC_Root_Certificate_Authority_2017.pem -> /usr/share/ca-certificates/mozilla/Microsoft_ECC_Root_Certificate_Authority_2017.crt
├── Microsoft_RSA_Root_Certificate_Authority_2017.pem -> /usr/share/ca-certificates/mozilla/Microsoft_RSA_Root_Certificate_Authority_2017.crt
├── NAVER_Global_Root_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/NAVER_Global_Root_Certification_Authority.crt
├── NetLock_Arany_=Class_Gold=_Főtanúsítvány.pem -> /usr/share/ca-certificates/mozilla/NetLock_Arany_=Class_Gold=_Főtanúsítvány.crt
├── OISTE_WISeKey_Global_Root_GB_CA.pem -> /usr/share/ca-certificates/mozilla/OISTE_WISeKey_Global_Root_GB_CA.crt
├── OISTE_WISeKey_Global_Root_GC_CA.pem -> /usr/share/ca-certificates/mozilla/OISTE_WISeKey_Global_Root_GC_CA.crt
├── QuoVadis_Root_CA_1_G3.pem -> /usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_1_G3.crt
├── QuoVadis_Root_CA_2.pem -> /usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_2.crt
├── QuoVadis_Root_CA_2_G3.pem -> /usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_2_G3.crt
├── QuoVadis_Root_CA_3.pem -> /usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_3.crt
├── QuoVadis_Root_CA_3_G3.pem -> /usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_3_G3.crt
├── SSL.com_EV_Root_Certification_Authority_ECC.pem -> /usr/share/ca-certificates/mozilla/SSL.com_EV_Root_Certification_Authority_ECC.crt
├── SSL.com_EV_Root_Certification_Authority_RSA_R2.pem -> /usr/share/ca-certificates/mozilla/SSL.com_EV_Root_Certification_Authority_RSA_R2.crt
├── SSL.com_Root_Certification_Authority_ECC.pem -> /usr/share/ca-certificates/mozilla/SSL.com_Root_Certification_Authority_ECC.crt
├── SSL.com_Root_Certification_Authority_RSA.pem -> /usr/share/ca-certificates/mozilla/SSL.com_Root_Certification_Authority_RSA.crt
├── SSL.com_TLS_ECC_Root_CA_2022.pem -> /usr/share/ca-certificates/mozilla/SSL.com_TLS_ECC_Root_CA_2022.crt
├── SSL.com_TLS_RSA_Root_CA_2022.pem -> /usr/share/ca-certificates/mozilla/SSL.com_TLS_RSA_Root_CA_2022.crt
├── SZAFIR_ROOT_CA2.pem -> /usr/share/ca-certificates/mozilla/SZAFIR_ROOT_CA2.crt
├── Sectigo_Public_Server_Authentication_Root_E46.pem -> /usr/share/ca-certificates/mozilla/Sectigo_Public_Server_Authentication_Root_E46.crt
├── Sectigo_Public_Server_Authentication_Root_R46.pem -> /usr/share/ca-certificates/mozilla/Sectigo_Public_Server_Authentication_Root_R46.crt
├── SecureSign_Root_CA12.pem -> /usr/share/ca-certificates/mozilla/SecureSign_Root_CA12.crt
├── SecureSign_Root_CA14.pem -> /usr/share/ca-certificates/mozilla/SecureSign_Root_CA14.crt
├── SecureSign_Root_CA15.pem -> /usr/share/ca-certificates/mozilla/SecureSign_Root_CA15.crt
├── SecureTrust_CA.pem -> /usr/share/ca-certificates/mozilla/SecureTrust_CA.crt
├── Secure_Global_CA.pem -> /usr/share/ca-certificates/mozilla/Secure_Global_CA.crt
├── Security_Communication_ECC_RootCA1.pem -> /usr/share/ca-certificates/mozilla/Security_Communication_ECC_RootCA1.crt
├── Security_Communication_RootCA2.pem -> /usr/share/ca-certificates/mozilla/Security_Communication_RootCA2.crt
├── Starfield_Class_2_CA.pem -> /usr/share/ca-certificates/mozilla/Starfield_Class_2_CA.crt
├── Starfield_Root_Certificate_Authority_-_G2.pem -> /usr/share/ca-certificates/mozilla/Starfield_Root_Certificate_Authority_-_G2.crt
├── Starfield_Services_Root_Certificate_Authority_-_G2.pem -> /usr/share/ca-certificates/mozilla/Starfield_Services_Root_Certificate_Authority_-_G2.crt
├── SwissSign_Gold_CA_-_G2.pem -> /usr/share/ca-certificates/mozilla/SwissSign_Gold_CA_-_G2.crt
├── T-TeleSec_GlobalRoot_Class_2.pem -> /usr/share/ca-certificates/mozilla/T-TeleSec_GlobalRoot_Class_2.crt
├── T-TeleSec_GlobalRoot_Class_3.pem -> /usr/share/ca-certificates/mozilla/T-TeleSec_GlobalRoot_Class_3.crt
├── TUBITAK_Kamu_SM_SSL_Kok_Sertifikasi_-_Surum_1.pem -> /usr/share/ca-certificates/mozilla/TUBITAK_Kamu_SM_SSL_Kok_Sertifikasi_-_Surum_1.crt
├── TWCA_CYBER_Root_CA.pem -> /usr/share/ca-certificates/mozilla/TWCA_CYBER_Root_CA.crt
├── TWCA_Global_Root_CA.pem -> /usr/share/ca-certificates/mozilla/TWCA_Global_Root_CA.crt
├── TWCA_Root_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/TWCA_Root_Certification_Authority.crt
├── Telekom_Security_TLS_ECC_Root_2020.pem -> /usr/share/ca-certificates/mozilla/Telekom_Security_TLS_ECC_Root_2020.crt
├── Telekom_Security_TLS_RSA_Root_2023.pem -> /usr/share/ca-certificates/mozilla/Telekom_Security_TLS_RSA_Root_2023.crt
├── TeliaSonera_Root_CA_v1.pem -> /usr/share/ca-certificates/mozilla/TeliaSonera_Root_CA_v1.crt
├── Telia_Root_CA_v2.pem -> /usr/share/ca-certificates/mozilla/Telia_Root_CA_v2.crt
├── TrustAsia_Global_Root_CA_G3.pem -> /usr/share/ca-certificates/mozilla/TrustAsia_Global_Root_CA_G3.crt
├── TrustAsia_Global_Root_CA_G4.pem -> /usr/share/ca-certificates/mozilla/TrustAsia_Global_Root_CA_G4.crt
├── Trustwave_Global_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/Trustwave_Global_Certification_Authority.crt
├── Trustwave_Global_ECC_P256_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/Trustwave_Global_ECC_P256_Certification_Authority.crt
├── Trustwave_Global_ECC_P384_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/Trustwave_Global_ECC_P384_Certification_Authority.crt
├── TunTrust_Root_CA.pem -> /usr/share/ca-certificates/mozilla/TunTrust_Root_CA.crt
├── UCA_Extended_Validation_Root.pem -> /usr/share/ca-certificates/mozilla/UCA_Extended_Validation_Root.crt
├── UCA_Global_G2_Root.pem -> /usr/share/ca-certificates/mozilla/UCA_Global_G2_Root.crt
├── USERTrust_ECC_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/USERTrust_ECC_Certification_Authority.crt
├── USERTrust_RSA_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/USERTrust_RSA_Certification_Authority.crt
├── XRamp_Global_CA_Root.pem -> /usr/share/ca-certificates/mozilla/XRamp_Global_CA_Root.crt
├── a09a51ae.0 -> D-TRUST_EV_Root_CA_2_2023.pem
├── a3418fda.0 -> GTS_Root_R4.pem
├── a89d74c2.0 -> SSL.com_TLS_RSA_Root_CA_2022.pem
├── a94d09e5.0 -> ACCVRAIZ1.pem
├── aee5f10d.0 -> Entrust.net_Premium_2048_Secure_Server_CA.pem
├── b0e59380.0 -> GlobalSign_ECC_Root_CA_-_R4.pem
├── b1159c4c.0 -> DigiCert_Assured_ID_Root_CA.pem
├── b433981b.0 -> ANF_Secure_Server_Root_CA.pem
├── b66938e9.0 -> Secure_Global_CA.pem
├── b727005e.0 -> AffirmTrust_Premium.pem
├── b7a5b843.0 -> TWCA_Root_Certification_Authority.pem
├── b81b93f0.0 -> AC_RAIZ_FNMT-RCM_SERVIDORES_SEGUROS.pem
├── b8d25de6.0 -> TWCA_CYBER_Root_CA.pem
├── ba8887ce.0 -> FIRMAPROFESIONAL_CA_ROOT-A_WEB.pem
├── bf53fb88.0 -> Microsoft_RSA_Root_Certificate_Authority_2017.pem
├── c01eb047.0 -> UCA_Global_G2_Root.pem
├── c28a8a30.0 -> D-TRUST_Root_Class_3_CA_2_2009.pem
├── ca-certificates.crt
├── ca6e4ad9.0 -> ePKI_Root_Certification_Authority.pem
├── cbf06781.0 -> Go_Daddy_Root_Certificate_Authority_-_G2.pem
├── cc450945.0 -> Izenpe.com.pem
├── cd58d51e.0 -> Security_Communication_RootCA2.pem
├── cd8c0d63.0 -> AC_RAIZ_FNMT-RCM.pem
├── ce5e74ef.0 -> Amazon_Root_CA_1.pem
├── certSIGN_ROOT_CA.pem -> /usr/share/ca-certificates/mozilla/certSIGN_ROOT_CA.crt
├── certSIGN_Root_CA_G2.pem -> /usr/share/ca-certificates/mozilla/certSIGN_Root_CA_G2.crt
├── d4dae3dd.0 -> D-TRUST_Root_Class_3_CA_2_EV_2009.pem
├── d52c538d.0 -> DigiCert_TLS_RSA4096_Root_G5.pem
├── d6325660.0 -> COMODO_RSA_Certification_Authority.pem
├── d7e8dc79.0 -> QuoVadis_Root_CA_2.pem
├── d887a5bb.0 -> Trustwave_Global_ECC_P384_Certification_Authority.pem
├── da0cfd1d.0 -> Sectigo_Public_Server_Authentication_Root_E46.pem
├── dc4d6a89.0 -> GlobalSign_Root_CA_-_R6.pem
├── dd8e9d41.0 -> DigiCert_Global_Root_G3.pem
├── ddcda989.0 -> Telekom_Security_TLS_ECC_Root_2020.pem
├── de6d66f3.0 -> Amazon_Root_CA_4.pem
├── e-Szigno_Root_CA_2017.pem -> /usr/share/ca-certificates/mozilla/e-Szigno_Root_CA_2017.crt
├── e113c810.0 -> Certigna.pem
├── e18bfb83.0 -> QuoVadis_Root_CA_3_G3.pem
├── e35234b1.0 -> Certum_Trusted_Root_CA.pem
├── e36a6752.0 -> Atos_TrustedRoot_2011.pem
├── e73d606e.0 -> OISTE_WISeKey_Global_Root_GB_CA.pem
├── e868b802.0 -> e-Szigno_Root_CA_2017.pem
├── e8de2f56.0 -> Buypass_Class_3_Root_CA.pem
├── ePKI_Root_Certification_Authority.pem -> /usr/share/ca-certificates/mozilla/ePKI_Root_Certification_Authority.crt
├── ecccd8db.0 -> HARICA_TLS_ECC_Root_CA_2021.pem
├── ed858448.0 -> vTrus_ECC_Root_CA.pem
├── ee64a828.0 -> Comodo_AAA_Services_root.pem
├── eed8c118.0 -> COMODO_ECC_Certification_Authority.pem
├── ef954a4e.0 -> IdenTrust_Commercial_Root_CA_1.pem
├── emSign_ECC_Root_CA_-_C3.pem -> /usr/share/ca-certificates/mozilla/emSign_ECC_Root_CA_-_C3.crt
├── emSign_ECC_Root_CA_-_G3.pem -> /usr/share/ca-certificates/mozilla/emSign_ECC_Root_CA_-_G3.crt
├── emSign_Root_CA_-_C1.pem -> /usr/share/ca-certificates/mozilla/emSign_Root_CA_-_C1.crt
├── emSign_Root_CA_-_G1.pem -> /usr/share/ca-certificates/mozilla/emSign_Root_CA_-_G1.crt
├── f081611a.0 -> Go_Daddy_Class_2_CA.pem
├── f0c70a8d.0 -> SSL.com_EV_Root_Certification_Authority_ECC.pem
├── f249de83.0 -> Trustwave_Global_Certification_Authority.pem
├── f30dd6ad.0 -> USERTrust_ECC_Certification_Authority.pem
├── f387163d.0 -> Starfield_Class_2_CA.pem
├── f39fc864.0 -> SecureTrust_CA.pem
├── f51bb24c.0 -> Certigna_Root_CA.pem
├── fa5da96b.0 -> GLOBALTRUST_2020.pem
├── fb717492.0 -> Atos_TrustedRoot_Root_CA_ECC_TLS_2021.pem
├── fc5a8f99.0 -> USERTrust_RSA_Certification_Authority.pem
├── fd64f3fc.0 -> TunTrust_Root_CA.pem
├── fe8a2cd8.0 -> SZAFIR_ROOT_CA2.pem
├── feffd413.0 -> GlobalSign_Root_E46.pem
├── ff34af3f.0 -> TUBITAK_Kamu_SM_SSL_Kok_Sertifikasi_-_Surum_1.pem
├── ffdd40f9.0 -> D-TRUST_BR_Root_CA_2_2023.pem
├── vTrus_ECC_Root_CA.pem -> /usr/share/ca-certificates/mozilla/vTrus_ECC_Root_CA.crt
└── vTrus_Root_CA.pem -> /usr/share/ca-certificates/mozilla/vTrus_Root_CA.crt

1 directory, 301 files
root@af375d3d7ceb:/#

root@af375d3d7ceb:/# dpkg -L ca-certificates
/.
/etc
/etc/ca-certificates
/etc/ca-certificates/update.d
/etc/ssl
/etc/ssl/certs
/usr
/usr/sbin
/usr/sbin/update-ca-certificates
/usr/share
/usr/share/ca-certificates
/usr/share/ca-certificates/mozilla
/usr/share/ca-certificates/mozilla/ACCVRAIZ1.crt
/usr/share/ca-certificates/mozilla/AC_RAIZ_FNMT-RCM.crt
/usr/share/ca-certificates/mozilla/AC_RAIZ_FNMT-RCM_SERVIDORES_SEGUROS.crt
/usr/share/ca-certificates/mozilla/ANF_Secure_Server_Root_CA.crt
/usr/share/ca-certificates/mozilla/Actalis_Authentication_Root_CA.crt
/usr/share/ca-certificates/mozilla/AffirmTrust_Commercial.crt
/usr/share/ca-certificates/mozilla/AffirmTrust_Networking.crt
/usr/share/ca-certificates/mozilla/AffirmTrust_Premium.crt
/usr/share/ca-certificates/mozilla/AffirmTrust_Premium_ECC.crt
/usr/share/ca-certificates/mozilla/Amazon_Root_CA_1.crt
/usr/share/ca-certificates/mozilla/Amazon_Root_CA_2.crt
/usr/share/ca-certificates/mozilla/Amazon_Root_CA_3.crt
/usr/share/ca-certificates/mozilla/Amazon_Root_CA_4.crt
/usr/share/ca-certificates/mozilla/Atos_TrustedRoot_2011.crt
/usr/share/ca-certificates/mozilla/Atos_TrustedRoot_Root_CA_ECC_TLS_2021.crt
/usr/share/ca-certificates/mozilla/Atos_TrustedRoot_Root_CA_RSA_TLS_2021.crt
/usr/share/ca-certificates/mozilla/Autoridad_de_Certificacion_Firmaprofesional_CIF_A62634068.crt
/usr/share/ca-certificates/mozilla/BJCA_Global_Root_CA1.crt
/usr/share/ca-certificates/mozilla/BJCA_Global_Root_CA2.crt
/usr/share/ca-certificates/mozilla/Baltimore_CyberTrust_Root.crt
/usr/share/ca-certificates/mozilla/Buypass_Class_2_Root_CA.crt
/usr/share/ca-certificates/mozilla/Buypass_Class_3_Root_CA.crt
/usr/share/ca-certificates/mozilla/CA_Disig_Root_R2.crt
/usr/share/ca-certificates/mozilla/CFCA_EV_ROOT.crt
/usr/share/ca-certificates/mozilla/COMODO_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/COMODO_ECC_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/COMODO_RSA_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/Certainly_Root_E1.crt
/usr/share/ca-certificates/mozilla/Certainly_Root_R1.crt
/usr/share/ca-certificates/mozilla/Certigna.crt
/usr/share/ca-certificates/mozilla/Certigna_Root_CA.crt
/usr/share/ca-certificates/mozilla/Certum_EC-384_CA.crt
/usr/share/ca-certificates/mozilla/Certum_Trusted_Network_CA.crt
/usr/share/ca-certificates/mozilla/Certum_Trusted_Network_CA_2.crt
/usr/share/ca-certificates/mozilla/Certum_Trusted_Root_CA.crt
/usr/share/ca-certificates/mozilla/CommScope_Public_Trust_ECC_Root-01.crt
/usr/share/ca-certificates/mozilla/CommScope_Public_Trust_ECC_Root-02.crt
/usr/share/ca-certificates/mozilla/CommScope_Public_Trust_RSA_Root-01.crt
/usr/share/ca-certificates/mozilla/CommScope_Public_Trust_RSA_Root-02.crt
/usr/share/ca-certificates/mozilla/Comodo_AAA_Services_root.crt
/usr/share/ca-certificates/mozilla/D-TRUST_BR_Root_CA_1_2020.crt
/usr/share/ca-certificates/mozilla/D-TRUST_BR_Root_CA_2_2023.crt
/usr/share/ca-certificates/mozilla/D-TRUST_EV_Root_CA_1_2020.crt
/usr/share/ca-certificates/mozilla/D-TRUST_EV_Root_CA_2_2023.crt
/usr/share/ca-certificates/mozilla/D-TRUST_Root_Class_3_CA_2_2009.crt
/usr/share/ca-certificates/mozilla/D-TRUST_Root_Class_3_CA_2_EV_2009.crt
/usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_CA.crt
/usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_G2.crt
/usr/share/ca-certificates/mozilla/DigiCert_Assured_ID_Root_G3.crt
/usr/share/ca-certificates/mozilla/DigiCert_Global_Root_CA.crt
/usr/share/ca-certificates/mozilla/DigiCert_Global_Root_G2.crt
/usr/share/ca-certificates/mozilla/DigiCert_Global_Root_G3.crt
/usr/share/ca-certificates/mozilla/DigiCert_High_Assurance_EV_Root_CA.crt
/usr/share/ca-certificates/mozilla/DigiCert_TLS_ECC_P384_Root_G5.crt
/usr/share/ca-certificates/mozilla/DigiCert_TLS_RSA4096_Root_G5.crt
/usr/share/ca-certificates/mozilla/DigiCert_Trusted_Root_G4.crt
/usr/share/ca-certificates/mozilla/Entrust.net_Premium_2048_Secure_Server_CA.crt
/usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority_-_EC1.crt
/usr/share/ca-certificates/mozilla/Entrust_Root_Certification_Authority_-_G2.crt
/usr/share/ca-certificates/mozilla/FIRMAPROFESIONAL_CA_ROOT-A_WEB.crt
/usr/share/ca-certificates/mozilla/GDCA_TrustAUTH_R5_ROOT.crt
/usr/share/ca-certificates/mozilla/GLOBALTRUST_2020.crt
/usr/share/ca-certificates/mozilla/GTS_Root_R1.crt
/usr/share/ca-certificates/mozilla/GTS_Root_R2.crt
/usr/share/ca-certificates/mozilla/GTS_Root_R3.crt
/usr/share/ca-certificates/mozilla/GTS_Root_R4.crt
/usr/share/ca-certificates/mozilla/GlobalSign_ECC_Root_CA_-_R4.crt
/usr/share/ca-certificates/mozilla/GlobalSign_ECC_Root_CA_-_R5.crt
/usr/share/ca-certificates/mozilla/GlobalSign_Root_CA.crt
/usr/share/ca-certificates/mozilla/GlobalSign_Root_CA_-_R3.crt
/usr/share/ca-certificates/mozilla/GlobalSign_Root_CA_-_R6.crt
/usr/share/ca-certificates/mozilla/GlobalSign_Root_E46.crt
/usr/share/ca-certificates/mozilla/GlobalSign_Root_R46.crt
/usr/share/ca-certificates/mozilla/Go_Daddy_Class_2_CA.crt
/usr/share/ca-certificates/mozilla/Go_Daddy_Root_Certificate_Authority_-_G2.crt
/usr/share/ca-certificates/mozilla/HARICA_TLS_ECC_Root_CA_2021.crt
/usr/share/ca-certificates/mozilla/HARICA_TLS_RSA_Root_CA_2021.crt
/usr/share/ca-certificates/mozilla/Hellenic_Academic_and_Research_Institutions_ECC_RootCA_2015.crt
/usr/share/ca-certificates/mozilla/Hellenic_Academic_and_Research_Institutions_RootCA_2015.crt
/usr/share/ca-certificates/mozilla/HiPKI_Root_CA_-_G1.crt
/usr/share/ca-certificates/mozilla/Hongkong_Post_Root_CA_3.crt
/usr/share/ca-certificates/mozilla/ISRG_Root_X1.crt
/usr/share/ca-certificates/mozilla/ISRG_Root_X2.crt
/usr/share/ca-certificates/mozilla/IdenTrust_Commercial_Root_CA_1.crt
/usr/share/ca-certificates/mozilla/IdenTrust_Public_Sector_Root_CA_1.crt
/usr/share/ca-certificates/mozilla/Izenpe.com.crt
/usr/share/ca-certificates/mozilla/Microsec_e-Szigno_Root_CA_2009.crt
/usr/share/ca-certificates/mozilla/Microsoft_ECC_Root_Certificate_Authority_2017.crt
/usr/share/ca-certificates/mozilla/Microsoft_RSA_Root_Certificate_Authority_2017.crt
/usr/share/ca-certificates/mozilla/NAVER_Global_Root_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/NetLock_Arany_=Class_Gold=_Főtanúsítvány.crt
/usr/share/ca-certificates/mozilla/OISTE_WISeKey_Global_Root_GB_CA.crt
/usr/share/ca-certificates/mozilla/OISTE_WISeKey_Global_Root_GC_CA.crt
/usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_1_G3.crt
/usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_2.crt
/usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_2_G3.crt
/usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_3.crt
/usr/share/ca-certificates/mozilla/QuoVadis_Root_CA_3_G3.crt
/usr/share/ca-certificates/mozilla/SSL.com_EV_Root_Certification_Authority_ECC.crt
/usr/share/ca-certificates/mozilla/SSL.com_EV_Root_Certification_Authority_RSA_R2.crt
/usr/share/ca-certificates/mozilla/SSL.com_Root_Certification_Authority_ECC.crt
/usr/share/ca-certificates/mozilla/SSL.com_Root_Certification_Authority_RSA.crt
/usr/share/ca-certificates/mozilla/SSL.com_TLS_ECC_Root_CA_2022.crt
/usr/share/ca-certificates/mozilla/SSL.com_TLS_RSA_Root_CA_2022.crt
/usr/share/ca-certificates/mozilla/SZAFIR_ROOT_CA2.crt
/usr/share/ca-certificates/mozilla/Sectigo_Public_Server_Authentication_Root_E46.crt
/usr/share/ca-certificates/mozilla/Sectigo_Public_Server_Authentication_Root_R46.crt
/usr/share/ca-certificates/mozilla/SecureSign_Root_CA12.crt
/usr/share/ca-certificates/mozilla/SecureSign_Root_CA14.crt
/usr/share/ca-certificates/mozilla/SecureSign_Root_CA15.crt
/usr/share/ca-certificates/mozilla/SecureTrust_CA.crt
/usr/share/ca-certificates/mozilla/Secure_Global_CA.crt
/usr/share/ca-certificates/mozilla/Security_Communication_ECC_RootCA1.crt
/usr/share/ca-certificates/mozilla/Security_Communication_RootCA2.crt
/usr/share/ca-certificates/mozilla/Starfield_Class_2_CA.crt
/usr/share/ca-certificates/mozilla/Starfield_Root_Certificate_Authority_-_G2.crt
/usr/share/ca-certificates/mozilla/Starfield_Services_Root_Certificate_Authority_-_G2.crt
/usr/share/ca-certificates/mozilla/SwissSign_Gold_CA_-_G2.crt
/usr/share/ca-certificates/mozilla/T-TeleSec_GlobalRoot_Class_2.crt
/usr/share/ca-certificates/mozilla/T-TeleSec_GlobalRoot_Class_3.crt
/usr/share/ca-certificates/mozilla/TUBITAK_Kamu_SM_SSL_Kok_Sertifikasi_-_Surum_1.crt
/usr/share/ca-certificates/mozilla/TWCA_CYBER_Root_CA.crt
/usr/share/ca-certificates/mozilla/TWCA_Global_Root_CA.crt
/usr/share/ca-certificates/mozilla/TWCA_Root_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/Telekom_Security_TLS_ECC_Root_2020.crt
/usr/share/ca-certificates/mozilla/Telekom_Security_TLS_RSA_Root_2023.crt
/usr/share/ca-certificates/mozilla/TeliaSonera_Root_CA_v1.crt
/usr/share/ca-certificates/mozilla/Telia_Root_CA_v2.crt
/usr/share/ca-certificates/mozilla/TrustAsia_Global_Root_CA_G3.crt
/usr/share/ca-certificates/mozilla/TrustAsia_Global_Root_CA_G4.crt
/usr/share/ca-certificates/mozilla/Trustwave_Global_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/Trustwave_Global_ECC_P256_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/Trustwave_Global_ECC_P384_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/TunTrust_Root_CA.crt
/usr/share/ca-certificates/mozilla/UCA_Extended_Validation_Root.crt
/usr/share/ca-certificates/mozilla/UCA_Global_G2_Root.crt
/usr/share/ca-certificates/mozilla/USERTrust_ECC_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/USERTrust_RSA_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/XRamp_Global_CA_Root.crt
/usr/share/ca-certificates/mozilla/certSIGN_ROOT_CA.crt
/usr/share/ca-certificates/mozilla/certSIGN_Root_CA_G2.crt
/usr/share/ca-certificates/mozilla/e-Szigno_Root_CA_2017.crt
/usr/share/ca-certificates/mozilla/ePKI_Root_Certification_Authority.crt
/usr/share/ca-certificates/mozilla/emSign_ECC_Root_CA_-_C3.crt
/usr/share/ca-certificates/mozilla/emSign_ECC_Root_CA_-_G3.crt
/usr/share/ca-certificates/mozilla/emSign_Root_CA_-_C1.crt
/usr/share/ca-certificates/mozilla/emSign_Root_CA_-_G1.crt
/usr/share/ca-certificates/mozilla/vTrus_ECC_Root_CA.crt
/usr/share/ca-certificates/mozilla/vTrus_Root_CA.crt
/usr/share/doc
/usr/share/doc/ca-certificates
/usr/share/doc/ca-certificates/README.Debian
/usr/share/doc/ca-certificates/changelog.gz
/usr/share/doc/ca-certificates/copyright
/usr/share/doc/ca-certificates/examples
/usr/share/doc/ca-certificates/examples/ca-certificates-local
/usr/share/doc/ca-certificates/examples/ca-certificates-local/Makefile
/usr/share/doc/ca-certificates/examples/ca-certificates-local/README
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/ca-certificates-local.triggers
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/changelog
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/compat
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/control
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/copyright
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/postrm
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/rules
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/source
/usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/source/format
/usr/share/doc/ca-certificates/examples/ca-certificates-local/local
/usr/share/doc/ca-certificates/examples/ca-certificates-local/local/Local_Root_CA.crt
/usr/share/doc/ca-certificates/examples/ca-certificates-local/local/Makefile
/usr/share/man
/usr/share/man/man8
/usr/share/man/man8/update-ca-certificates.8.gz
root@af375d3d7ceb:/#

curl -v --cacert /etc/ssl/certs/Amazon_Root_CA_1.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
curl -v --cacert /etc/ssl/certs/Amazon_Root_CA_2.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
curl -v --cacert /etc/ssl/certs/Amazon_Root_CA_3.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
curl -v --cacert /etc/ssl/certs/Amazon_Root_CA_4.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
curl -v --cacert /etc/ssl/certs/AffirmTrust_Premium.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"

$ mkdir -p /tmp/ca-bundle && cd /tmp/ca-bundle
$ pwd
/tmp/ca-bundle
$ ls
$ awk 'BEGIN {c=0} /-----BEGIN CERTIFICATE-----/ {c++} {print > "cert." c ".pem"}' /etc/ssl/certs/ca-certificates.crt
$ ls
cert.1.pem    cert.11.pem   cert.120.pem  cert.131.pem	cert.142.pem  cert.18.pem  cert.29.pem	cert.4.pem   cert.50.pem  cert.61.pem  cert.72.pem  cert.83.pem  cert.94.pem
cert.10.pem   cert.110.pem  cert.121.pem  cert.132.pem	cert.143.pem  cert.19.pem  cert.3.pem	cert.40.pem  cert.51.pem  cert.62.pem  cert.73.pem  cert.84.pem  cert.95.pem
cert.100.pem  cert.111.pem  cert.122.pem  cert.133.pem	cert.144.pem  cert.2.pem   cert.30.pem	cert.41.pem  cert.52.pem  cert.63.pem  cert.74.pem  cert.85.pem  cert.96.pem
cert.101.pem  cert.112.pem  cert.123.pem  cert.134.pem	cert.145.pem  cert.20.pem  cert.31.pem	cert.42.pem  cert.53.pem  cert.64.pem  cert.75.pem  cert.86.pem  cert.97.pem
cert.102.pem  cert.113.pem  cert.124.pem  cert.135.pem	cert.146.pem  cert.21.pem  cert.32.pem	cert.43.pem  cert.54.pem  cert.65.pem  cert.76.pem  cert.87.pem  cert.98.pem
cert.103.pem  cert.114.pem  cert.125.pem  cert.136.pem	cert.147.pem  cert.22.pem  cert.33.pem	cert.44.pem  cert.55.pem  cert.66.pem  cert.77.pem  cert.88.pem  cert.99.pem
cert.104.pem  cert.115.pem  cert.126.pem  cert.137.pem	cert.148.pem  cert.23.pem  cert.34.pem	cert.45.pem  cert.56.pem  cert.67.pem  cert.78.pem  cert.89.pem
cert.105.pem  cert.116.pem  cert.127.pem  cert.138.pem	cert.149.pem  cert.24.pem  cert.35.pem	cert.46.pem  cert.57.pem  cert.68.pem  cert.79.pem  cert.9.pem
cert.106.pem  cert.117.pem  cert.128.pem  cert.139.pem	cert.15.pem   cert.25.pem  cert.36.pem	cert.47.pem  cert.58.pem  cert.69.pem  cert.8.pem   cert.90.pem
cert.107.pem  cert.118.pem  cert.129.pem  cert.14.pem	cert.150.pem  cert.26.pem  cert.37.pem	cert.48.pem  cert.59.pem  cert.7.pem   cert.80.pem  cert.91.pem
cert.108.pem  cert.119.pem  cert.13.pem   cert.140.pem	cert.16.pem   cert.27.pem  cert.38.pem	cert.49.pem  cert.6.pem   cert.70.pem  cert.81.pem  cert.92.pem
cert.109.pem  cert.12.pem   cert.130.pem  cert.141.pem	cert.17.pem   cert.28.pem  cert.39.pem	cert.5.pem   cert.60.pem  cert.71.pem  cert.82.pem  cert.93.pem

$ for cert in cert.*.pem; do
    if openssl x509 -in "$cert" -noout -subject 2>/dev/null | grep -q "Amazon Root CA 1"; then
        echo -e "\n🎉 找到了! 验证 httpbin.org 的根证书位于此文件: $cert\n"
        # 打印出这个证书的内容
        cat "$cert"
        break
    fi
done

🎉 找到了! 验证 httpbin.org 的根证书位于此文件: cert.10.pem

-----BEGIN CERTIFICATE-----
MIIDQTCCAimgAwIBAgITBmyfz5m/jAo54vB4ikPmljZbyjANBgkqhkiG9w0BAQsF
ADA5MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRkwFwYDVQQDExBBbWF6
b24gUm9vdCBDQSAxMB4XDTE1MDUyNjAwMDAwMFoXDTM4MDExNzAwMDAwMFowOTEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEZMBcGA1UEAxMQQW1hem9uIFJv
b3QgQ0EgMTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALJ4gHHKeNXj
ca9HgFB0fW7Y14h29Jlo91ghYPl0hAEvrAIthtOgQ3pOsqTQNroBvo3bSMgHFzZM
9O6II8c+6zf1tRn4SWiw3te5djgdYZ6k/oI2peVKVuRF4fn9tBb6dNqcmzU5L/qw
IFAGbHrQgLKm+a/sRxmPUDgH3KKHOVj4utWp+UhnMJbulHheb4mjUcAwhmahRWa6
VOujw5H5SNz/0egwLX0tdHA114gk957EWW67c4cX8jJGKLhD+rcdqsq08p8kDi1L
93FcXmn/6pUCyziKrlA4b9v7LWIbxcceVOF34GfID5yHI9Y/QCB/IIDEgEw+OyQm
jgSubJrIqg0CAwEAAaNCMEAwDwYDVR0TAQH/BAUwAwEB/zAOBgNVHQ8BAf8EBAMC
AYYwHQYDVR0OBBYEFIQYzIU07LwMlJQuCFmcx7IQTgoIMA0GCSqGSIb3DQEBCwUA
A4IBAQCY8jdaQZChGsV2USggNiMOruYou6r4lK5IpDB/G/wkjUu0yKGX9rbxenDI
U5PMCCjjmCXPI6T53iHTfIUJrU6adTrCC2qJeHZERxhlbI1Bjjt/msv0tadQ1wUs
N+gDS63pYaACbvXy8MWy7Vu33PqUXHeeE6V/Uq2V8viTO96LXFvKWlJbYK8U90vv
o/ufQJVtMVT8QtPHRh8jrdkPSHCa2XV4cdFyQzR1bldZwgJcJmApzyMZFo6IQ6XU
5MsI+yMRQ+hDKXJioaldXgjUkK642M4UwtBV8ob2xJNDd2ZhwLnoQdeXeGADbkpy
rqXRfboQnoZsG4q5WTP468SQvvG5
-----END CERTIFICATE-----

cat cert.10.pem
-----BEGIN CERTIFICATE-----
MIIDQTCCAimgAwIBAgITBmyfz5m/jAo54vB4ikPmljZbyjANBgkqhkiG9w0BAQsF
ADA5MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRkwFwYDVQQDExBBbWF6
b24gUm9vdCBDQSAxMB4XDTE1MDUyNjAwMDAwMFoXDTM4MDExNzAwMDAwMFowOTEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEZMBcGA1UEAxMQQW1hem9uIFJv
b3QgQ0EgMTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALJ4gHHKeNXj
ca9HgFB0fW7Y14h29Jlo91ghYPl0hAEvrAIthtOgQ3pOsqTQNroBvo3bSMgHFzZM
9O6II8c+6zf1tRn4SWiw3te5djgdYZ6k/oI2peVKVuRF4fn9tBb6dNqcmzU5L/qw
IFAGbHrQgLKm+a/sRxmPUDgH3KKHOVj4utWp+UhnMJbulHheb4mjUcAwhmahRWa6
VOujw5H5SNz/0egwLX0tdHA114gk957EWW67c4cX8jJGKLhD+rcdqsq08p8kDi1L
93FcXmn/6pUCyziKrlA4b9v7LWIbxcceVOF34GfID5yHI9Y/QCB/IIDEgEw+OyQm
jgSubJrIqg0CAwEAAaNCMEAwDwYDVR0TAQH/BAUwAwEB/zAOBgNVHQ8BAf8EBAMC
AYYwHQYDVR0OBBYEFIQYzIU07LwMlJQuCFmcx7IQTgoIMA0GCSqGSIb3DQEBCwUA
A4IBAQCY8jdaQZChGsV2USggNiMOruYou6r4lK5IpDB/G/wkjUu0yKGX9rbxenDI
U5PMCCjjmCXPI6T53iHTfIUJrU6adTrCC2qJeHZERxhlbI1Bjjt/msv0tadQ1wUs
N+gDS63pYaACbvXy8MWy7Vu33PqUXHeeE6V/Uq2V8viTO96LXFvKWlJbYK8U90vv
o/ufQJVtMVT8QtPHRh8jrdkPSHCa2XV4cdFyQzR1bldZwgJcJmApzyMZFo6IQ6XU
5MsI+yMRQ+hDKXJioaldXgjUkK642M4UwtBV8ob2xJNDd2ZhwLnoQdeXeGADbkpy
rqXRfboQnoZsG4q5WTP468SQvvG5
-----END CERTIFICATE-----

$ openssl x509 -in cert.10.pem -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            06:6c:9f:cf:99:bf:8c:0a:39:e2:f0:78:8a:43:e6:96:36:5b:ca
        Signature Algorithm: sha256WithRSAEncryption
        Issuer: C=US, O=Amazon, CN=Amazon Root CA 1
        Validity
            Not Before: May 26 00:00:00 2015 GMT
            Not After : Jan 17 00:00:00 2038 GMT
        Subject: C=US, O=Amazon, CN=Amazon Root CA 1
        Subject Public Key Info:
            Public Key Algorithm: rsaEncryption
                Public-Key: (2048 bit)
                Modulus:
                    00:b2:78:80:71:ca:78:d5:e3:71:af:47:80:50:74:
                    7d:6e:d8:d7:88:76:f4:99:68:f7:58:21:60:f9:74:
                    84:01:2f:ac:02:2d:86:d3:a0:43:7a:4e:b2:a4:d0:
                    36:ba:01:be:8d:db:48:c8:07:17:36:4c:f4:ee:88:
                    23:c7:3e:eb:37:f5:b5:19:f8:49:68:b0:de:d7:b9:
                    76:38:1d:61:9e:a4:fe:82:36:a5:e5:4a:56:e4:45:
                    e1:f9:fd:b4:16:fa:74:da:9c:9b:35:39:2f:fa:b0:
                    20:50:06:6c:7a:d0:80:b2:a6:f9:af:ec:47:19:8f:
                    50:38:07:dc:a2:87:39:58:f8:ba:d5:a9:f9:48:67:
                    30:96:ee:94:78:5e:6f:89:a3:51:c0:30:86:66:a1:
                    45:66:ba:54:eb:a3:c3:91:f9:48:dc:ff:d1:e8:30:
                    2d:7d:2d:74:70:35:d7:88:24:f7:9e:c4:59:6e:bb:
                    73:87:17:f2:32:46:28:b8:43:fa:b7:1d:aa:ca:b4:
                    f2:9f:24:0e:2d:4b:f7:71:5c:5e:69:ff:ea:95:02:
                    cb:38:8a:ae:50:38:6f:db:fb:2d:62:1b:c5:c7:1e:
                    54:e1:77:e0:67:c8:0f:9c:87:23:d6:3f:40:20:7f:
                    20:80:c4:80:4c:3e:3b:24:26:8e:04:ae:6c:9a:c8:
                    aa:0d
                Exponent: 65537 (0x10001)
        X509v3 extensions:
            X509v3 Basic Constraints: critical
                CA:TRUE
            X509v3 Key Usage: critical
                Digital Signature, Certificate Sign, CRL Sign
            X509v3 Subject Key Identifier:
                84:18:CC:85:34:EC:BC:0C:94:94:2E:08:59:9C:C7:B2:10:4E:0A:08
    Signature Algorithm: sha256WithRSAEncryption
    Signature Value:
        98:f2:37:5a:41:90:a1:1a:c5:76:51:28:20:36:23:0e:ae:e6:
        28:bb:aa:f8:94:ae:48:a4:30:7f:1b:fc:24:8d:4b:b4:c8:a1:
        97:f6:b6:f1:7a:70:c8:53:93:cc:08:28:e3:98:25:cf:23:a4:
        f9:de:21:d3:7c:85:09:ad:4e:9a:75:3a:c2:0b:6a:89:78:76:
        44:47:18:65:6c:8d:41:8e:3b:7f:9a:cb:f4:b5:a7:50:d7:05:
        2c:37:e8:03:4b:ad:e9:61:a0:02:6e:f5:f2:f0:c5:b2:ed:5b:
        b7:dc:fa:94:5c:77:9e:13:a5:7f:52:ad:95:f2:f8:93:3b:de:
        8b:5c:5b:ca:5a:52:5b:60:af:14:f7:4b:ef:a3:fb:9f:40:95:
        6d:31:54:fc:42:d3:c7:46:1f:23:ad:d9:0f:48:70:9a:d9:75:
        78:71:d1:72:43:34:75:6e:57:59:c2:02:5c:26:60:29:cf:23:
        19:16:8e:88:43:a5:d4:e4:cb:08:fb:23:11:43:e8:43:29:72:
        62:a1:a9:5d:5e:08:d4:90:ae:b8:d8:ce:14:c2:d0:55:f2:86:
        f6:c4:93:43:77:66:61:c0:b9:e8:41:d7:97:78:60:03:6e:4a:
        72:ae:a5:d1:7d:ba:10:9e:86:6c:1b:8a:b9:59:33:f8:eb:c4:
        90:be:f1:b9
$

$ curl -v --cacert /tmp/ca-bundle/cert.10.pem --capath /root/ -X POST "https://httpbin.org/delay/12" -H "accept: application/json"







root@af375d3d7ceb:/tmp/ca-bundle# openssl s_client -connect httpbin.org:443 -showcerts </dev/null
Connecting to 52.54.122.173
CONNECTED(00000003)
depth=2 C=US, O=Amazon, CN=Amazon Root CA 1
verify return:1
depth=1 C=US, O=Amazon, CN=Amazon RSA 2048 M03
verify return:1
depth=0 CN=httpbin.org
verify return:1
---
Certificate chain
 0 s:CN=httpbin.org
   i:C=US, O=Amazon, CN=Amazon RSA 2048 M03
   a:PKEY: RSA, 2048 (bit); sigalg: sha256WithRSAEncryption
   v:NotBefore: Jul 20 00:00:00 2025 GMT; NotAfter: Aug 17 23:59:59 2026 GMT
-----BEGIN CERTIFICATE-----
MIIFxzCCBK+gAwIBAgIQDiVY1JJyjpwBqNre3AXRPTANBgkqhkiG9w0BAQsFADA8
MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRwwGgYDVQQDExNBbWF6b24g
UlNBIDIwNDggTTAzMB4XDTI1MDcyMDAwMDAwMFoXDTI2MDgxNzIzNTk1OVowFjEU
MBIGA1UEAxMLaHR0cGJpbi5vcmcwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEK
AoIBAQCcH0ok1QTzBJkqo+rrvWdCibAbdOXiv78XmyQy/8sMENwJTfMLt8fNgzwp
LenWlcJBEvcdzFBXqtP7UW29TVVSAIuqGuK651lMhoDsd4/GaQllsFMdgparkpeX
movqkXEMicyrvB4B6U1Eum2WEfJZ2TUh9S0Joa/sr9AYr0mCP7BVunfPt6n0cQdI
tBXgrqc6UqvaO9GWRrVjo1Ai1OCYRaq8Fd6+b2WsLUDbAsPqp/UteZj7DsgbWuEO
kOt3FIfjjMDb6oNuUdouscdJ3898/CTY2TYbf1gmYd/f7+9vx/Hzw/xLSZzI7ld0
CvD7DA3fUEA/KW7GjP2JqogPZYkXAgMBAAGjggLpMIIC5TAfBgNVHSMEGDAWgBRV
2Rhf0hzMAeFYtL6r2VVCAdcuAjAdBgNVHQ4EFgQU+ioieldSUDHJdUY69z0jY81B
OrwwJQYDVR0RBB4wHIILaHR0cGJpbi5vcmeCDSouaHR0cGJpbi5vcmcwEwYDVR0g
BAwwCjAIBgZngQwBAgEwDgYDVR0PAQH/BAQDAgWgMBMGA1UdJQQMMAoGCCsGAQUF
BwMBMDsGA1UdHwQ0MDIwMKAuoCyGKmh0dHA6Ly9jcmwucjJtMDMuYW1hem9udHJ1
c3QuY29tL3IybTAzLmNybDB1BggrBgEFBQcBAQRpMGcwLQYIKwYBBQUHMAGGIWh0
dHA6Ly9vY3NwLnIybTAzLmFtYXpvbnRydXN0LmNvbTA2BggrBgEFBQcwAoYqaHR0
cDovL2NydC5yMm0wMy5hbWF6b250cnVzdC5jb20vcjJtMDMuY2VyMAwGA1UdEwEB
/wQCMAAwggF+BgorBgEEAdZ5AgQCBIIBbgSCAWoBaAB2ANgJVTuUT3r/yBYZb5RP
hauw+Pxeh1UmDxXRLnK7RUsUAAABmCXg2gAAAAQDAEcwRQIgI8UPmxMjJeIZZTiq
K2gNIKtXv32y8+ehIV5tqMjTvAYCIQCMC82DGumDMCcht971NQ2ypa6It+wcEsA2
+ImmUxdnWQB2AMIxfldFGaNF7n843rKQQevHwiFaIr9/1bWtdprZDlLNAAABmCXg
2fAAAAQDAEcwRQIhAPDm9pqy0Fi+rjzfhVkyfxjeC0BpGzJSCCZWHBGpqlTKAiB4
H5+u62XBpMlOU7yWFghstZ4Flllw/QXeF7yCVqO/sgB2AJROQ4f67MHvgfMZJCao
GGUBx9NfOAIBP3JnfVU3LhnYAAABmCXg2f8AAAQDAEcwRQIgdNyG1N2uMHo6Cu6b
1Siv++SBDwc6eox4IAPohCRnOakCIQD3FhAaEU23/0a9QX2PzPpL0tpGqTahsbRa
mvDHIat3aDANBgkqhkiG9w0BAQsFAAOCAQEADgsH5oeHeTXSXdLdhvG77wY9kK/F
k5Aa+E6Ws1K8PAPNj11HD/kut10K8XLlrVCL7aSgyxQkMmKcvy1PWsoG4aSVNL2b
kP0zBHGKGpqbScfpxmmOrqTQzWVEeJ3YLDlmp6XajqsD5lJ41YUfTpzOv4/s6wqW
QWlZJY6rJncryiCEv3m9Y5VRQZk4GjMoN+AiLBaA07esT13MceAby2zW63J7fGot
V/d7DrfkH5jHU6j6Pl5VV6SHn6IidHq/cb00SjwgVnuDh6QR+Tn0DscGc2Gwn1B9
2bZQ4lj3QED20nEQlrM5HDV6HiWCkgCQlU5i08cn6g6nBtV/FSQev0Xmnw==
-----END CERTIFICATE-----
 1 s:C=US, O=Amazon, CN=Amazon RSA 2048 M03
   i:C=US, O=Amazon, CN=Amazon Root CA 1
   a:PKEY: RSA, 2048 (bit); sigalg: sha256WithRSAEncryption
   v:NotBefore: Aug 23 22:26:04 2022 GMT; NotAfter: Aug 23 22:26:04 2030 GMT
-----BEGIN CERTIFICATE-----
MIIEXjCCA0agAwIBAgITB3MSTNQG0mfAmRzdKZqfODF5hTANBgkqhkiG9w0BAQsF
ADA5MQswCQYDVQQGEwJVUzEPMA0GA1UEChMGQW1hem9uMRkwFwYDVQQDExBBbWF6
b24gUm9vdCBDQSAxMB4XDTIyMDgyMzIyMjYwNFoXDTMwMDgyMzIyMjYwNFowPDEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEcMBoGA1UEAxMTQW1hem9uIFJT
QSAyMDQ4IE0wMzCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALd/pVko
8vuM475Tf45HV3BbCl/B9Jy89G1CRkFjcPY06WA9lS+7dWbUA7GtWUKoksr69hKM
wcMsNpxlw7b3jeXFgxB09/nmalcAWtnLzF+LaDKEA5DQmvKzuh1nfIfqEiKCQSmX
Xh09Xs+dO7cm5qbaL2hhNJCSAejciwcvOFgFNgEMR42wm6KIFHsQW28jhA+1u/M0
p6fVwReuEgZfLfdx82Px0LJck3lST3EB/JfbdsdOzzzg5YkY1dfuqf8y5fUeZ7Cz
WXbTjujwX/TovmeWKA36VLCz75azW6tDNuDn66FOpADZZ9omVaF6BqNJiLMVl6P3
/c0OiUMC6Z5OfKcCAwEAAaOCAVowggFWMBIGA1UdEwEB/wQIMAYBAf8CAQAwDgYD
VR0PAQH/BAQDAgGGMB0GA1UdJQQWMBQGCCsGAQUFBwMBBggrBgEFBQcDAjAdBgNV
HQ4EFgQUVdkYX9IczAHhWLS+q9lVQgHXLgIwHwYDVR0jBBgwFoAUhBjMhTTsvAyU
lC4IWZzHshBOCggwewYIKwYBBQUHAQEEbzBtMC8GCCsGAQUFBzABhiNodHRwOi8v
b2NzcC5yb290Y2ExLmFtYXpvbnRydXN0LmNvbTA6BggrBgEFBQcwAoYuaHR0cDov
L2NydC5yb290Y2ExLmFtYXpvbnRydXN0LmNvbS9yb290Y2ExLmNlcjA/BgNVHR8E
ODA2MDSgMqAwhi5odHRwOi8vY3JsLnJvb3RjYTEuYW1hem9udHJ1c3QuY29tL3Jv
b3RjYTEuY3JsMBMGA1UdIAQMMAowCAYGZ4EMAQIBMA0GCSqGSIb3DQEBCwUAA4IB
AQAGjeWm2cC+3z2MzSCnte46/7JZvj3iQZDY7EvODNdZF41n71Lrk9kbfNwerK0d
VNzW36Wefr7j7ZSwBVg50W5ay65jNSN74TTQV1yt4WnSbVvN6KlMs1hiyOZdoHKs
KDV2UGNxbdoBYCQNa2GYF8FQIWLugNp35aSOpMy6cFlymFQomIrnOQHwK1nvVY4q
xDSJMU/gNJz17D8ArPN3ngnyZ2TwepJ0uBINz3G5te2rdFUF4i4Y3Bb7FUlHDYm4
u8aIRGpk2ZpfXmxaoxnbIBZRvGLPSUuPwnwoUOMsJ8jirI5vs2dvchPb7MtI1rle
i02f2ivH2vxkjDLltSpe2fiC
-----END CERTIFICATE-----
 2 s:C=US, O=Amazon, CN=Amazon Root CA 1
   i:C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Services Root Certificate Authority - G2
   a:PKEY: RSA, 2048 (bit); sigalg: sha256WithRSAEncryption
   v:NotBefore: May 25 12:00:00 2015 GMT; NotAfter: Dec 31 01:00:00 2037 GMT
-----BEGIN CERTIFICATE-----
MIIEkjCCA3qgAwIBAgITBn+USionzfP6wq4rAfkI7rnExjANBgkqhkiG9w0BAQsF
ADCBmDELMAkGA1UEBhMCVVMxEDAOBgNVBAgTB0FyaXpvbmExEzARBgNVBAcTClNj
b3R0c2RhbGUxJTAjBgNVBAoTHFN0YXJmaWVsZCBUZWNobm9sb2dpZXMsIEluYy4x
OzA5BgNVBAMTMlN0YXJmaWVsZCBTZXJ2aWNlcyBSb290IENlcnRpZmljYXRlIEF1
dGhvcml0eSAtIEcyMB4XDTE1MDUyNTEyMDAwMFoXDTM3MTIzMTAxMDAwMFowOTEL
MAkGA1UEBhMCVVMxDzANBgNVBAoTBkFtYXpvbjEZMBcGA1UEAxMQQW1hem9uIFJv
b3QgQ0EgMTCCASIwDQYJKoZIhvcNAQEBBQADggEPADCCAQoCggEBALJ4gHHKeNXj
ca9HgFB0fW7Y14h29Jlo91ghYPl0hAEvrAIthtOgQ3pOsqTQNroBvo3bSMgHFzZM
9O6II8c+6zf1tRn4SWiw3te5djgdYZ6k/oI2peVKVuRF4fn9tBb6dNqcmzU5L/qw
IFAGbHrQgLKm+a/sRxmPUDgH3KKHOVj4utWp+UhnMJbulHheb4mjUcAwhmahRWa6
VOujw5H5SNz/0egwLX0tdHA114gk957EWW67c4cX8jJGKLhD+rcdqsq08p8kDi1L
93FcXmn/6pUCyziKrlA4b9v7LWIbxcceVOF34GfID5yHI9Y/QCB/IIDEgEw+OyQm
jgSubJrIqg0CAwEAAaOCATEwggEtMA8GA1UdEwEB/wQFMAMBAf8wDgYDVR0PAQH/
BAQDAgGGMB0GA1UdDgQWBBSEGMyFNOy8DJSULghZnMeyEE4KCDAfBgNVHSMEGDAW
gBScXwDfqgHXMCs4iKK4bUqc8hGRgzB4BggrBgEFBQcBAQRsMGowLgYIKwYBBQUH
MAGGImh0dHA6Ly9vY3NwLnJvb3RnMi5hbWF6b250cnVzdC5jb20wOAYIKwYBBQUH
MAKGLGh0dHA6Ly9jcnQucm9vdGcyLmFtYXpvbnRydXN0LmNvbS9yb290ZzIuY2Vy
MD0GA1UdHwQ2MDQwMqAwoC6GLGh0dHA6Ly9jcmwucm9vdGcyLmFtYXpvbnRydXN0
LmNvbS9yb290ZzIuY3JsMBEGA1UdIAQKMAgwBgYEVR0gADANBgkqhkiG9w0BAQsF
AAOCAQEAYjdCXLwQtT6LLOkMm2xF4gcAevnFWAu5CIw+7bMlPLVvUOTNNWqnkzSW
MiGpSESrnO09tKpzbeR/FoCJbM8oAxiDR3mjEH4wW6w7sGDgd9QIpuEdfF7Au/ma
eyKdpwAJfqxGF4PcnCZXmTA5YpaP7dreqsXMGz7KQ2hsVxa81Q4gLv7/wmpdLqBK
bRRYh5TmOTFffHPLkIhqhBGWJ6bt2YFGpn6jcgAKUj6DiAdjd4lpFw85hdKrCEVN
0FE6/V1dN2RMfjCyVSRCnTawXZwXgWHxyvkQAiSr6w10kY17RSlQOYiypok1JR4U
akcjMS9cmvqtmg5iUaQqqcT5NJ0hGA==
-----END CERTIFICATE-----
---
Server certificate
subject=CN=httpbin.org
issuer=C=US, O=Amazon, CN=Amazon RSA 2048 M03
---
No client certificate CA names sent
Peer signing digest: SHA256
Peer signature type: rsa_pkcs1_sha256
Peer Temp Key: ECDH, prime256v1, 256 bits
---
SSL handshake has read 4455 bytes and written 1679 bytes
Verification: OK
---
New, TLSv1.2, Cipher is ECDHE-RSA-AES128-GCM-SHA256
Protocol: TLSv1.2
Server public key is 2048 bit
Secure Renegotiation IS supported
Compression: NONE
Expansion: NONE
No ALPN negotiated
SSL-Session:
    Protocol  : TLSv1.2
    Cipher    : ECDHE-RSA-AES128-GCM-SHA256
    Session-ID: AF0920817DFFDED36D8622BB5B695406A3778EF44843C333E531D502612A7D4B
    Session-ID-ctx:
    Master-Key: C19D11F2CBA7ABA7D63131EA2EA01E00DE522A28879956C2E84B124A5B03DDC5C5B6AA7589660BD79FEEA44D1FB76F5B
    PSK identity: None
    PSK identity hint: None
    SRP username: None
    TLS session ticket lifetime hint: 61426 (seconds)
    TLS session ticket:
    0000 - 01 9b c6 8f 6e d1 18 77-4e 79 01 f4 79 ee 37 6f   ....n..wNy..y.7o
    0010 - b4 0c cd 4f 04 2a 51 e5-cb 73 80 07 b2 b9 6a 64   ...O.*Q..s....jd
    0020 - d6 e7 cd 78 0d b7 33 a3-86 ad da 17 1f f9 3f 2e   ...x..3.......?.
    0030 - 37 c3 c9 b8 f1 0b 64 4c-fd 7d ed ea d8 c2 64 71   7.....dL.}....dq
    0040 - 19 89 22 41 26 68 ab 76-92 62 47 24 91 1f af 7c   .."A&h.v.bG$...|
    0050 - 16 6a c7 08 90 ea 0c 14-7f a5 49 87 48 cc dd 4e   .j........I.H..N
    0060 - ba 3e ed 1a 56 3a d1 2c-be 2c f0 85 36 95 04 5a   .>..V:.,.,..6..Z
    0070 - a7 e4 1e b4 72 b0 e1 d4-09 dd e0 88 32 87 6a 46   ....r.......2.jF
    0080 - ad ca bd ab cc e9 95 9a-ac 7b                     .........{

    Start Time: 1779693073
    Timeout   : 7200 (sec)
    Verify return code: 0 (ok)
    Extended master secret: yes
---
DONE
root@af375d3d7ceb:/tmp/ca-bundle#

root@af375d3d7ceb:/tmp/ca-bundle# openssl x509 -in httpbin.org.pem -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            0e:25:58:d4:92:72:8e:9c:01:a8:da:de:dc:05:d1:3d
        Signature Algorithm: sha256WithRSAEncryption
        Issuer: C=US, O=Amazon, CN=Amazon RSA 2048 M03
        Validity
            Not Before: Jul 20 00:00:00 2025 GMT
            Not After : Aug 17 23:59:59 2026 GMT
        Subject: CN=httpbin.org
        Subject Public Key Info:
            Public Key Algorithm: rsaEncryption
                Public-Key: (2048 bit)
                Modulus:
                    00:9c:1f:4a:24:d5:04:f3:04:99:2a:a3:ea:eb:bd:
                    67:42:89:b0:1b:74:e5:e2:bf:bf:17:9b:24:32:ff:
                    cb:0c:10:dc:09:4d:f3:0b:b7:c7:cd:83:3c:29:2d:
                    e9:d6:95:c2:41:12:f7:1d:cc:50:57:aa:d3:fb:51:
                    6d:bd:4d:55:52:00:8b:aa:1a:e2:ba:e7:59:4c:86:
                    80:ec:77:8f:c6:69:09:65:b0:53:1d:82:96:ab:92:
                    97:97:9a:8b:ea:91:71:0c:89:cc:ab:bc:1e:01:e9:
                    4d:44:ba:6d:96:11:f2:59:d9:35:21:f5:2d:09:a1:
                    af:ec:af:d0:18:af:49:82:3f:b0:55:ba:77:cf:b7:
                    a9:f4:71:07:48:b4:15:e0:ae:a7:3a:52:ab:da:3b:
                    d1:96:46:b5:63:a3:50:22:d4:e0:98:45:aa:bc:15:
                    de:be:6f:65:ac:2d:40:db:02:c3:ea:a7:f5:2d:79:
                    98:fb:0e:c8:1b:5a:e1:0e:90:eb:77:14:87:e3:8c:
                    c0:db:ea:83:6e:51:da:2e:b1:c7:49:df:cf:7c:fc:
                    24:d8:d9:36:1b:7f:58:26:61:df:df:ef:ef:6f:c7:
                    f1:f3:c3:fc:4b:49:9c:c8:ee:57:74:0a:f0:fb:0c:
                    0d:df:50:40:3f:29:6e:c6:8c:fd:89:aa:88:0f:65:
                    89:17
                Exponent: 65537 (0x10001)
        X509v3 extensions:
            X509v3 Authority Key Identifier:
                55:D9:18:5F:D2:1C:CC:01:E1:58:B4:BE:AB:D9:55:42:01:D7:2E:02
            X509v3 Subject Key Identifier:
                FA:2A:22:7A:57:52:50:31:C9:75:46:3A:F7:3D:23:63:CD:41:3A:BC
            X509v3 Subject Alternative Name:
                DNS:httpbin.org, DNS:*.httpbin.org
            X509v3 Certificate Policies:
                Policy: 2.23.140.1.2.1
            X509v3 Key Usage: critical
                Digital Signature, Key Encipherment
            X509v3 Extended Key Usage:
                TLS Web Server Authentication
            X509v3 CRL Distribution Points:
                Full Name:
                  URI:http://crl.r2m03.amazontrust.com/r2m03.crl

            Authority Information Access:
                OCSP - URI:http://ocsp.r2m03.amazontrust.com
                CA Issuers - URI:http://crt.r2m03.amazontrust.com/r2m03.cer
            X509v3 Basic Constraints: critical
                CA:FALSE
            CT Precertificate SCTs:
                Signed Certificate Timestamp:
                    Version   : v1 (0x0)
                    Log ID    : D8:09:55:3B:94:4F:7A:FF:C8:16:19:6F:94:4F:85:AB:
                                B0:F8:FC:5E:87:55:26:0F:15:D1:2E:72:BB:45:4B:14
                    Timestamp : Jul 20 03:29:09.632 2025 GMT
                    Extensions: none
                    Signature : ecdsa-with-SHA256
                                30:45:02:20:23:C5:0F:9B:13:23:25:E2:19:65:38:AA:
                                2B:68:0D:20:AB:57:BF:7D:B2:F3:E7:A1:21:5E:6D:A8:
                                C8:D3:BC:06:02:21:00:8C:0B:CD:83:1A:E9:83:30:27:
                                21:B7:DE:F5:35:0D:B2:A5:AE:88:B7:EC:1C:12:C0:36:
                                F8:89:A6:53:17:67:59
                Signed Certificate Timestamp:
                    Version   : v1 (0x0)
                    Log ID    : C2:31:7E:57:45:19:A3:45:EE:7F:38:DE:B2:90:41:EB:
                                C7:C2:21:5A:22:BF:7F:D5:B5:AD:76:9A:D9:0E:52:CD
                    Timestamp : Jul 20 03:29:09.616 2025 GMT
                    Extensions: none
                    Signature : ecdsa-with-SHA256
                                30:45:02:21:00:F0:E6:F6:9A:B2:D0:58:BE:AE:3C:DF:
                                85:59:32:7F:18:DE:0B:40:69:1B:32:52:08:26:56:1C:
                                11:A9:AA:54:CA:02:20:78:1F:9F:AE:EB:65:C1:A4:C9:
                                4E:53:BC:96:16:08:6C:B5:9E:05:96:59:70:FD:05:DE:
                                17:BC:82:56:A3:BF:B2
                Signed Certificate Timestamp:
                    Version   : v1 (0x0)
                    Log ID    : 94:4E:43:87:FA:EC:C1:EF:81:F3:19:24:26:A8:18:65:
                                01:C7:D3:5F:38:02:01:3F:72:67:7D:55:37:2E:19:D8
                    Timestamp : Jul 20 03:29:09.631 2025 GMT
                    Extensions: none
                    Signature : ecdsa-with-SHA256
                                30:45:02:20:74:DC:86:D4:DD:AE:30:7A:3A:0A:EE:9B:
                                D5:28:AF:FB:E4:81:0F:07:3A:7A:8C:78:20:03:E8:84:
                                24:67:39:A9:02:21:00:F7:16:10:1A:11:4D:B7:FF:46:
                                BD:41:7D:8F:CC:FA:4B:D2:DA:46:A9:36:A1:B1:B4:5A:
                                9A:F0:C7:21:AB:77:68
    Signature Algorithm: sha256WithRSAEncryption
    Signature Value:
        0e:0b:07:e6:87:87:79:35:d2:5d:d2:dd:86:f1:bb:ef:06:3d:
        90:af:c5:93:90:1a:f8:4e:96:b3:52:bc:3c:03:cd:8f:5d:47:
        0f:f9:2e:b7:5d:0a:f1:72:e5:ad:50:8b:ed:a4:a0:cb:14:24:
        32:62:9c:bf:2d:4f:5a:ca:06:e1:a4:95:34:bd:9b:90:fd:33:
        04:71:8a:1a:9a:9b:49:c7:e9:c6:69:8e:ae:a4:d0:cd:65:44:
        78:9d:d8:2c:39:66:a7:a5:da:8e:ab:03:e6:52:78:d5:85:1f:
        4e:9c:ce:bf:8f:ec:eb:0a:96:41:69:59:25:8e:ab:26:77:2b:
        ca:20:84:bf:79:bd:63:95:51:41:99:38:1a:33:28:37:e0:22:
        2c:16:80:d3:b7:ac:4f:5d:cc:71:e0:1b:cb:6c:d6:eb:72:7b:
        7c:6a:2d:57:f7:7b:0e:b7:e4:1f:98:c7:53:a8:fa:3e:5e:55:
        57:a4:87:9f:a2:22:74:7a:bf:71:bd:34:4a:3c:20:56:7b:83:
        87:a4:11:f9:39:f4:0e:c7:06:73:61:b0:9f:50:7d:d9:b6:50:
        e2:58:f7:40:40:f6:d2:71:10:96:b3:39:1c:35:7a:1e:25:82:
        92:00:90:95:4e:62:d3:c7:27:ea:0e:a7:06:d5:7f:15:24:1e:
        bf:45:e6:9f
root@af375d3d7ceb:/tmp/ca-bundle#

```

------------------------------------------------------------------------------------------------

Q: mitmproxy 启动之后, 会自动生成如下和加密解密, 证书相关的文件,
```bash
$ ls -al
total 48
drwxr-xr-x  8 huzhi  staff   256  5 25 15:22 .
drwxr-xr-x  9 huzhi  staff   288  5 25 15:17 ..
-rw-r--r--  1 huzhi  staff  1172  5 25 15:22 mitmproxy-ca-cert.cer
-rw-r--r--  1 huzhi  staff  1035  5 25 15:22 mitmproxy-ca-cert.p12
-rw-r--r--  1 huzhi  staff  1172  5 25 15:22 mitmproxy-ca-cert.pem
-rw-------  1 huzhi  staff  2386  5 25 15:22 mitmproxy-ca.p12
-rw-------  1 huzhi  staff  2851  5 25 15:22 mitmproxy-ca.pem
-rw-r--r--  1 huzhi  staff   770  5 25 15:22 mitmproxy-dhparam.pem
$
```
请问这些都是什么文件, 如何查看其中的内容, 他们的作用是什么

这是一个非常经典且实用的密码学工程问题. 作为一个密码学开发者, 看到你提供的 `ls -al` 输出, 我首先注意到的是文件大小和文件权限(Permissions).

在解释这些文件之前, 我们需要先理解 `mitmproxy` 抓取 HTTPS 流量的核心原理: 动态中间人攻击(MITM).
当你的客户端(如浏览器、curl)尝试通过 HTTPS 连接 `https://example.com` 时, `mitmproxy` 会拦截这个请求, 然后实时伪造一张 `example.com` 的证书发给客户端.
为了让客户端"乖乖信任"这张伪造的证书, `mitmproxy` 需要扮演一个 "根证书颁发机构(Root CA)" 的角色.

你看到的这些文件, 正是 `mitmproxy` 自动生成的专属个人根 CA 基础设施.

为了让你更容易理解, 我将这 6 个文件分为 三大类 来深度解析:

---

### 第一类: 核心机密(绝对不能泄露)

注意看 `ls` 输出中这两个文件的权限是 `-rw-------`(仅所有者可读写), 这在安全规范中意味着它们包含私钥(Private Key).

#### 1. `mitmproxy-ca.pem` (2851 bytes)

* 这是什么: 这是整个 mitmproxy 运作的"心脏". 它是一个 PEM 格式(Base64 编码的纯文本)的文件, 里面同时包含了 Root CA 的私钥和公钥证书.

* 它的作用: mitmproxy 程序在后台运行时会将其加载到内存中. 每当拦截到一个新的 HTTPS 请求, mitmproxy 就会用这里的私钥, 实时"签名(签发)"一张伪造的服务器证书. 如果你把这个文件泄露了, 黑客就可以伪造任何网站的证书, 且你的设备会完全信任!

* 如何查看内容:

    里面有两部分, 可以分别查看:

    ```bash
    # 查看公钥证书部分细节:
    openssl x509 -in mitmproxy-ca.pem -text -noout

    # 查看 RSA 私钥的结构:
    openssl rsa -in mitmproxy-ca.pem -check -noout
    ```

#### 2. `mitmproxy-ca.p12` (2386 bytes)

* 这是什么: 内容与 `mitmproxy-ca.pem` 完全一样(包含私钥和公钥), 只是被打包成了 PKCS#12 格式(二进制加密存储格式).

* 它的作用: 某些系统(如 Windows IIS、某些企业级网关或 Java Keystore)不支持直接导入纯文本的 PEM 私钥, 需要 `.p12` 格式. 这是为了跨平台兼容准备的备用文件, 普通用户几乎用不到.

* 如何查看内容:

    ```bash
    # 解析 p12 库(通常默认密码为空, 直接回车即可):
    openssl pkcs12 -in mitmproxy-ca.p12 -info -nodes
    ```

---

### 第二类: 信任锚点(用于分发给客户端)

注意这三个文件的权限是 `-rw-r--r--`(所有人可读), 因为它们只包含公钥(Public Certificate). 你需要把它们安装到你要抓包的手机或电脑上.

#### 3. `mitmproxy-ca-cert.pem` (1172 bytes)

* 这是什么: 这是 `mitmproxy` 根 CA 的纯公钥证书. 仔细看, 它的大小正好是 `mitmproxy-ca.pem` 的一半左右, 因为它里面抽离了敏感的私钥.

* 它的作用: 这就是我们要安装到操作系统(macOS Keychain)、浏览器(Firefox)或者传给命令行工具的信任文件. 例如, 结合你上一个问题, 你可以这样用:

    `curl --cacert mitmproxy-ca-cert.pem https://httpbin.org`

* 如何查看内容:

    ```bash
    openssl x509 -in mitmproxy-ca-cert.pem -text -noout
    ```

#### 4. `mitmproxy-ca-cert.cer` (1172 bytes)

* 这是什么: 如果你对比文件大小, 会发现它和 `.pem` 完全一样(都是 1172 字节). 实际上, 它就是 `mitmproxy-ca-cert.pem` 的直接重命名副本.

* 它的作用: 纯粹是为了系统兼容性. Windows、Android 和部分老旧的 iOS 系统, 在点击下载后缀为 `.cer` 或 `.crt` 的文件时, 会自动唤起系统的"安装证书向导", 而对 `.pem` 可能会当成文本文件用记事本打开.

* 如何查看内容:

    同上, 使用 `openssl x509 -in mitmproxy-ca-cert.cer -text -noout`.

#### 5. `mitmproxy-ca-cert.p12` (1035 bytes)

* 这是什么: 只包含公钥证书的 PKCS#12 二进制文件.

* 它的作用: Windows 系统在导入根证书到"受信任的根证书颁发机构"区域时, 对于 `.p12` 格式的支持非常原生且友好. 如果你用 `.cer` 在 Windows 上装不上, 用这个往往能解决.

---

### 第三类: 密码学参数(与身份无关, 与握手相关)

#### 6. `mitmproxy-dhparam.pem` (770 bytes)

* 这是什么: 这是 Diffie-Hellman (DH) 密钥交换参数. 它里面并没有证书, 也没有谁的身份信息, 只有一对生成的极其庞大的质数(Prime numbers)和生成元(Generator).

* 它的作用: 在现代 TLS 握手中, 为了实现前向保密(PFS, Perfect Forward Secrecy), 服务端和客户端在协商对称加密密钥时, 会使用 Diffie-Hellman 算法(如 DHE 密码套件). 每次生成 DH 参数极其耗费 CPU, 所以 `mitmproxy` 在启动时预先生成了一组安全的素数参数存成文件, 后面每次与客户端或服务端建立 TLS 连接时直接复用, 极大提升了抓包时的加解密性能.

* 如何查看内容:

    你可以清晰地看到里面壮观的大素数:

    ```bash
    openssl dhparam -in mitmproxy-dhparam.pem -text -noout
    ```

### 总结与实战建议

作为高级开发者, 如果你在使用 `mitmproxy`:

1. 你要好好保护: `mitmproxy-ca.pem`, 千万不要不小心把它传到公开的 GitHub 仓库里!

2. 你要发给测试设备的: 通常是 `mitmproxy-ca-cert.pem` (Linux/macOS) 或者 `mitmproxy-ca-cert.cer` (Windows/Android).

3. 当你在 macOS 双击 `mitmproxy-ca-cert.pem` 导入系统钥匙串(Keychain)并双击设置为"始终信任"后, 你的 macOS 就会像信任你上一个问题里的 `Amazon Root CA 1` 一样, 完全信任 mitmproxy 伪造的任何网站证书, 从而成功抓取明文数据.

```bash
$ curl -vvvv --proxy http://127.0.0.1:8089 --cacert /Users/huzhi/work/code/py_code/mitmproxy/learn/mitmproxy/mitmproxy-ca-cert.pem -X POST "https://httpbin.org/delay/12" -H "accept: application/json"
*   Trying 127.0.0.1:8089...
* Connected to 127.0.0.1 (127.0.0.1) port 8089
* CONNECT tunnel: HTTP/1.1 negotiated
* allocate connect buffer
* Establish HTTP proxy tunnel to httpbin.org:443
> CONNECT httpbin.org:443 HTTP/1.1
> Host: httpbin.org:443
> User-Agent: curl/8.7.1
> Proxy-Connection: Keep-Alive
>
< HTTP/1.1 200 Connection established
<
* CONNECT phase completed
* CONNECT tunnel established, response 200
* ALPN: curl offers h2,http/1.1
* (304) (OUT), TLS handshake, Client hello (1):
*  CAfile: /Users/huzhi/work/code/py_code/mitmproxy/learn/mitmproxy/mitmproxy-ca-cert.pem
*  CApath: none
* (304) (IN), TLS handshake, Server hello (2):
* (304) (IN), TLS handshake, Unknown (8):
* (304) (IN), TLS handshake, Certificate (11):
* (304) (IN), TLS handshake, CERT verify (15):
* (304) (IN), TLS handshake, Finished (20):
* (304) (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.3 / AEAD-AES256-GCM-SHA384 / [blank] / UNDEF
* ALPN: server accepted h2
* Server certificate:
*  subject: CN=httpbin.org
*  start date: May 23 07:50:11 2026 GMT
*  expire date: Dec  8 07:50:11 2026 GMT
*  subjectAltName: host "httpbin.org" matched cert's "httpbin.org"
*  issuer: CN=mitmproxy; O=mitmproxy
*  SSL certificate verify ok.
* using HTTP/2
* [HTTP/2] [1] OPENED stream for https://httpbin.org/delay/12
* [HTTP/2] [1] [:method: POST]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: httpbin.org]
* [HTTP/2] [1] [:path: /delay/12]
* [HTTP/2] [1] [user-agent: curl/8.7.1]
* [HTTP/2] [1] [accept: application/json]
> POST /delay/12 HTTP/2
> Host: httpbin.org
> User-Agent: curl/8.7.1
> accept: application/json
>
* Request completely sent off
< HTTP/2 200
< date: Mon, 25 May 2026 07:51:16 GMT
< content-type: application/json
< content-length: 318
< server: gunicorn/19.9.0
< access-control-allow-origin: *
< access-control-allow-credentials: true
<
{
  "args": {},
  "data": "",
  "files": {},
  "form": {},
  "headers": {
    "Accept": "application/json",
    "Host": "httpbin.org",
    "User-Agent": "curl/8.7.1",
    "X-Amzn-Trace-Id": "Root=1-6a13ff69-67ce94f578769fa945c42c6c"
  },
  "origin": "154.26.191.16",
  "url": "https://httpbin.org/delay/12"
}
* Connection #0 to host 127.0.0.1 left intact
$
```

------------------------------------------------------------------------------------------------


------------------------------------------------------------------------------------------------

