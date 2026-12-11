# 官方 GMS APK 分卷

三个官方 GMS APK（约 185 MB）按 5 MB 切分存放于此，便于通过 GitHub 单文件 100 MB 限制上传。

## 文件清单

| 文件 | 作用 |
|---|---|
| `gms-apks.part01` ~ `part36` | 36 个 5 MB 分卷（最后一个不足 5 MB） |
| `manifest.json` | 每个 APK 的尺寸 + SHA-256、分卷清单、合并后总哈希 |
| `SHA256SUMS.txt` | 36 个分卷的 SHA-256（`sha256sum -c` 可直接校验） |
| `restore.py` | 校验 → 合并 → 切回三个 APK → 逐个验证哈希 |

## 一键还原

```bash
cd modules/gms-official/apks
sha256sum -c SHA256SUMS.txt          # 36 个分卷全部 OK 再继续
python3 restore.py                   # 还原到 ./rebuilt/
```

输出：

```
rebuilt/GmsCore.apk                  115543710 bytes
rebuilt/Phonesky.apk                  62447827 bytes
rebuilt/GoogleServicesFramework.apk    7394360 bytes
```

`restore.py` 会逐个核对 APK 的 SHA-256，任何一个对不上都会报错退出。只用 Python 标准库。

## 打包成可刷模块

```bash
cd modules/gms-official
python3 build_module.py \
  apks/rebuilt/GmsCore.apk \
  apks/rebuilt/Phonesky.apk \
  apks/rebuilt/GoogleServicesFramework.apk \
  gms-official.zip
```

生成的 `gms-official.zip` 即为 Magisk 模块，按上层 `../README.md` 的步骤刷入。

## 版本与来源

还原出的 APK 版本以 `manifest.json` 中记录的哈希为准，来自真机（ZTE W202DS）Play 商店更新后的实际安装文件。这些是 Google 专有软件，仅供已有合法 Google 账号的用户在自有设备上重建 Magisk 模块使用。
