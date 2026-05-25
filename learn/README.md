# mitmproxy

## install

* https://downloads.mitmproxy.org/12.2.3/mitmproxy-12.2.3-linux-x86_64.tar.gz

```bash
$ tar -zxvf mitmproxy-12.2.3-linux-x86_64.tar.gz
x mitmproxy
x mitmdump
x mitmweb

$ tree -a ./
./
├── mitmdump
├── mitmproxy
├── mitmproxy-12.2.3-linux-x86_64.tar.gz
└── mitmweb

1 directory, 4 files
$
```

## docker

* ./release/docker/Dockerfile

```bash
docker pull mitmproxy/mitmproxy:12.2.3

rm -rf ~/work/code/py_code/mitmproxy/learn/mitmproxy
rm -rf ~/work/code/py_code/mitmproxy/learn/export
mkdir -p ~/work/code/py_code/mitmproxy/learn/mitmproxy
mkdir -p ~/work/code/py_code/mitmproxy/learn/export

docker run --rm -it \
-v ~/work/code/py_code/mitmproxy/learn/mitmproxy:/home/mitmproxy/.mitmproxy \
-v ~/work/code/py_code/mitmproxy/learn/export:/export \
-p 8080:8080 mitmproxy/mitmproxy:12.2.3

docker run --rm -it \
-v ~/work/code/py_code/mitmproxy/learn/mitmproxy:/home/mitmproxy/.mitmproxy \
-v ~/work/code/py_code/mitmproxy/learn/export:/export \
-p 8089:8080 \
mitmproxy/mitmproxy:12.2.3 \
mitmproxy --listen-host 0.0.0.0 --listen-port 8080

docker run --rm -it \
-v ~/work/code/py_code/mitmproxy/learn/mitmproxy:/home/mitmproxy/.mitmproxy \
-v ~/work/code/py_code/mitmproxy/learn/export:/export \
-p 8089:8080 \
mitmproxy/mitmproxy:12.2.3 \
mitmdump --listen-host 0.0.0.0 --listen-port 8080

docker run --rm -it \
-v ~/work/code/py_code/mitmproxy/learn/mitmproxy:/home/mitmproxy/.mitmproxy \
-v ~/work/code/py_code/mitmproxy/learn/export:/export \
-v ~/work/code/py_code/mitmproxy/examples/addons:/addons \
-p 8089:8080 \
mitmproxy/mitmproxy:12.2.3 \
mitmdump --listen-host 0.0.0.0 --listen-port 8080 -s /addons/anatomy.py -s /addons/high_perf_auto_curl.py


```
