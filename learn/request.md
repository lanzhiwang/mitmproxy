

```bash
curl --proxy http://127.0.0.1:8089 "http://wttr.in/Dunedin?0"
curl --proxy http://127.0.0.1:8089 "http://wttr.in/Innsbruck?0"

# curl --proxy http://127.0.0.1:8089 -X POST "https://httpbin.org/delay/12" -H "accept: application/json" -k

curl --proxy http://127.0.0.1:8089 --cacert /Users/huzhi/work/code/py_code/mitmproxy/learn/mitmproxy/mitmproxy-ca-cert.pem -X POST "https://httpbin.org/delay/12" -H "accept: application/json"


```
