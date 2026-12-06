# gms-official —— 官方 Google Play 的 Magisk 模块

这是本项目中**真正成功**的官方 GMS 安装方案（2026-12-05 实测通过），对应主教程 7.1 节。
仓库里其他 `gms_*` 模块都是早期失败方案的记录，请勿使用。

## 原理一句话

系统分区是 erofs 只读，不能直接写；但 Magisk 的 **magic mount**（bind mount）可以把本模块里的
文件"盖"到 `/product/priv-app/`，配合 Google 官方权限白名单，让 GmsCore / Play 商店 / GSF
被系统识别为 `/product/priv-app/` 下的系统应用，从而拿到 `READ_DEVICE_CONFIG` 等特权权限。

## 目录结构

```
gms-official/
├── module.prop                                   # 模块标识
├── post-fs-data.sh                               # 仅写日志，magic mount 自动处理文件
├── build_module.py                               # 一键打包脚本
├── README.md                                     # 本文件
└── system/product/
    ├── etc/permissions/privapp-permissions-google.xml   # Google 官方特权权限白名单
    └── priv-app/                                 # ← 运行时自动生成，不入库
        ├── GmsCore/GmsCore.apk
        ├── Phonesky/Phonesky.apk
        └── GoogleServicesFramework/GoogleServicesFramework.apk
```

## 为什么不含 APK

GmsCore / Play 商店 / GSF 三个 APK 合计约 **185 MB**，属于 Google 专有软件，**本仓库不分发**。
请从你自己（或可信来源）的设备上提取，用 `build_module.py` 打包。这样也天然避开了版权和来源不明的问题。

## 使用步骤（傻瓜式）

### 1. 从已有官方 GMS 的设备提取三个 APK

```bash
# 在这台已装好官方 GMS 的设备上：
adb shell su -c 'pm path com.google.android.gms'   # 记下路径，通常是 /product/priv-app/GmsCore/GmsCore.apk
adb shell su -c 'pm path com.android.vending'
adb shell su -c 'pm path com.google.android.gsf'

# 逐个复制到 /sdcard 再拉到电脑（以 GmsCore 为例）
adb shell su -c 'cp /product/priv-app/GmsCore/GmsCore.apk /sdcard/GmsCore.apk'
adb pull /sdcard/GmsCore.apk .
# Phonesky.apk、GoogleServicesFramework.apk 同理
```

> 如果设备上是 Play 商店刚更新过的新版本，拉出来的就是新版本，直接用即可（本机实测 GMS 从
> 22.21.16 更新到 26.46.33 后重新打包仍然正常）。

### 2. 打包

```bash
cd modules/gms-official
python3 build_module.py GmsCore.apk Phonesky.apk GoogleServicesFramework.apk
# 生成 gms-official.zip，脚本会打印三个 APK 的 sha256 供核对
```

### 3. 卸载 microG / FakeStore（如果装过）

```bash
adb shell su -c 'pm uninstall --user 0 com.google.android.gms'
adb shell su -c 'pm uninstall --user 0 com.android.vending'
adb shell su -c 'pm uninstall --user 0 com.google.android.gsf'
adb shell su -c 'pm disable com.zte.heartyservice.strategy/.BootCompletedReceiver'
adb shell su -c 'pm disable com.zte.heartyservice.strategy/.PackageChangeReceiver'
```

### 4. 刷入并验证

```bash
adb push gms-official.zip /sdcard/
adb shell su -c 'magisk --install-module /sdcard/gms-official.zip'
adb reboot
adb wait-for-device
adb shell "for p in com.google.android.gms com.android.vending com.google.android.gsf; do echo -n \$p': '; dumpsys package \$p | grep -m1 versionName; done"
```

打开 Play 商店登录 Google 账号即可。此后商店可自行更新 GMS 与自身。

## 注意事项

- 不要用早期失败的 `gms_priv` bind 模块：它的 `post-fs-data.sh` 里 `cp -a /product/etc/permissions/.`
  会自引用，触发 Magisk bootloop 保护禁用全部模块（见主教程 8.3）。
- `privapp-permissions-google.xml` 覆盖 GMS/GSF/Play 所需的特权权限；如果目标机型的 GMS 版本差异很大，
  可能需要补充对应权限条目（报 `Permission denial` 时查 logcat 缺哪个权限）。
- 本方案解决的是"装商店、能自更新"；Play Protect 设备认证 / 强校验游戏属于另一回事，见主教程 7.8。
