# BF1 可部署野战炮（Deployable FK96 Field Gun）

把《战地1》支援兵的 **迫击炮（高爆）** 改成可以放下来的 **FK96 野战炮**：拿出装备 → 放下 → 按 E 上炮开火。

- 不新建资产，不加新解锁项
- 比机枪版多一步：Complete Bundles 之后要手动补 **6 个动画资源**，否则开局就闪退
- 离线版 + BF1BOT 环境实测通过：西奈沙漠、亚眠、武普库夫山口（征服）。其他地图和模式没有测过

同系列：[BF1-Deployable-MG](https://github.com/luochenggongcn/BF1-Deployable-MG)（机枪）、[BF1-Deployable-BL9](https://github.com/luochenggongcn/BF1-Deployable-BL9)（BL 9.2 攻城炮）。

> **English summary**
> Point the `Vehicle` field of the HE mortar's `VehicleProjectileEntityData`
> (`Gameplay/Gadgets/Support/Mortar/Mortar_HE`) at `GER_FK_96`, run **Bundle Manager → Complete Bundles**,
> then add the six FK96 `AnimTrackData` RES files to `weaponsbundlecommon` by hand (Complete Bundles
> misses them and the game crashes at round start). Tested on three Conquest maps. Offline use only.

## 需要的东西

| 东西 | 说明 |
|---|---|
| 《战地1》PC 版 | 能用 `-dataPath "ModData/Editor"` 加载 Frosty 生成的 ModData |
| Frosty Editor 1.0.6.3 | BF1 配置 |
| Bundle Manager 插件 | 需要为 BF1 改过，改动点见 [机枪版说明](https://github.com/luochenggongcn/BF1-Deployable-MG#bundle-manager-在-bf1-上要改的地方) |
| 往资源包里加 RES 的办法 | 本仓库脚本用 FrostyMcpPlugin + Python 3 + `pip install mcp` |

## 安装步骤

### 1. 改 `Vehicle` 字段

资产 `Gameplay/Gadgets/Support/Mortar/Mortar_HE`，对象 `VehicleProjectileEntityData`
（实例 GUID `75ac3b23-4d9c-88d1-baa4-52f32abfdd4d`），`Vehicle` 指向：

| 项 | 值 |
|---|---|
| 资产 | `Gameplay/Vehicles/GER_FK96/GER_FK_96` |
| file GUID | `206bd00f-85f0-11e4-b1f0-b8d26a2e845e` |
| class GUID | `e7825334-17d9-3ba1-d59c-8497155b8dbb` |

FK96 蓝图本身保持原版即可。

### 2. 补全资源包

**Tools → Bundle Manager → Complete Bundles**。⚠️ **绝对不要点 Clear Bundles。**

### 3. 补 6 个动画资源（关键）

把下面 6 个 **RES**（目录 `gameplay/vehicles/ger_fk96/animtrackdata/`）加进
`win32/gameplay/weapons/bundling/weaponsbundlecommon`：

```
d3e076ba-94d2-42e9-ab91-937c06e982a6_base_fireanimation
d3e076ba-94d2-42e9-ab91-937c06e982a6_basetop_fireanimation
d3e076ba-94d2-42e9-ab91-937c06e982a6_barrel_fireanimation
d3e076ba-94d2-42e9-ab91-937c06e982a6_barrelbase_fireanimation
a5125ae2-d936-4ef2-9277-3e79a3f864c5_reloadbox
a5125ae2-d936-4ef2-9277-3e79a3f864c5_reloadhandle
```

**以后每次重跑 Complete Bundles，这 6 个都要重新加。**

### 4. 保存、生成、进游戏

Ctrl+S → 工具栏 **Launch** → 用 `-dataPath "ModData/Editor"` 启动游戏。
支援兵带「迫击炮（高爆）」，按 4 拿出，放下。炮会出现在你站的位置，按 E 上炮开火。

## 用脚本做（可选）

先打开 Frosty 和你的项目：

```powershell
$env:FROSTY_MCP_SERVER = "<FrostyMcpPlugin 目录>\MCP_Server\mcp_frosty.py"
```

```powershell
python apply_fk96.py vehicle
```

在 Frosty 里手动跑 Complete Bundles，然后：

```powershell
python apply_fk96.py res
```

再 Ctrl+S、Launch。

想要加强版数值，在 Complete Bundles **之前** 多跑一条：

```powershell
python apply_fk96.py buffs
```

| 数值 | 原版 | 加强后 |
|---|---|---|
| 装填时间（秒） | 4 | 2 |
| 炮弹初速 | 225 / 350 | 450 |
| 重力 | -9.81 | -5 |
| 弹匣 | 1 | 2 |
| 四面血量 | 2000 | 10000 |

加强版里放下时只装 1 发，打空后按 R 装到 2 发。血量改在 `GER_FK_96` 上，地图自带的 FK96 也会一起变。
装弹和开火在游戏里确认过；血量、初速、重力的实际效果没有单独验证。

## 两种闪退的原因

| 现象 | 原因 | 解决 |
|---|---|---|
| 跑过 Complete Bundles 后开局闪退（`BF1OFFLINE+0xaf4d30`） | FK96 的 `TransformPartPropertyTrackData.Resource` 引用的 6 个 AnimTrackData RES 没被补进通用包 | 第 3 步 |
| 拿出迫击炮时闪退（`fb::Twinkle::getLayout` 空指针） | 改了 `Vehicle` 但没有为 FK96 跑 Complete Bundles | 第 2、3 步 |

维克斯机枪没有这类轨道动画，所以机枪版不需要第 3 步。换其他载具时，先查它有没有 `TransformPartPropertyTrackData`。

## 已知限制

- 占用高爆迫击炮这个装备，和机枪版、BL9 版三选一；空爆迫击炮不受影响。
- 部署界面的名称和图标仍是迫击炮的。
- 用 BF1BOT 的话建议禁止机器人使用 `U_Mortar_HE`。

## 致谢与许可

- B站 UP 主 [**bili_19547018715**](https://www.bilibili.com/video/BV1GQ1yzLEXg)

说明文档和 `apply_fk96.py` 以 MIT 许可发布（见 `LICENSE`）。游戏资源版权归 EA / DICE 所有。

**仅限离线单机使用，请勿用于任何联网对战。**
