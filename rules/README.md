# 手机规则中心

小火箭只需添加一次 [Home-V4.sgmodule](https://raw.githubusercontent.com/gang-voidspark/gangnetwork/main/Home-V4.sgmodule)。以下文件用于维护，按表格顺序合并。

| 分类 | 用途 |
| --- | --- |
| [01 加密 DNS](01-dns.conf) | 默认、备用、直连与代理解析 |
| [02 白名单](02-allow.list) | 强制直连的例外，优先用精确域名 |
| [03 广告拦截](03-ads.list) | 按厂商拦截广告 |
| [04 追踪拦截](04-tracking.list) | 拦截统计和追踪请求 |
| [05 国内直连](05-direct.list) | 按应用直连 |
| [06 代理访问](06-proxy.list) | 按应用走代理 |

保留厂商注释，每行一条规则。DOMAIN 只匹配本域，DOMAIN-SUFFIX 同时匹配子域。更具体的子域放在父域前面。跨分类移动规则时请同时删除旧条目。仓库公开，请勿写入节点、密钥、私人域名或订阅凭据。

在仓库根目录运行 python3 build.py，生成并检查 Home-V4.sgmodule，分类文件与生成结果一起提交。编译器遇到重复域名、策略错误或前面的父域覆盖后续规则时会中止。恢复旧版本时同时恢复源文件和模块。
