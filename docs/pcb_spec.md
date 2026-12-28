# curcur40 PCB・回路設計仕様書 (`pcb_spec.md`)

本書は、**curcur40 v3** の左右メイン基板（`curcur40-left`, `curcur40-right`）、トラックボールセンサーサブ基板（`curcur40-pmw3360`）、および 3-in-1 統合 PCBA パネル（`curcur40-panel-3in1`）の回路構成・物理ルール・ピンアサイン・実装部品（LCSC）・設計根拠を定義します。

- 対象環境: KiCad **10.0**（10.0.7 以降）
- 対応スクリプト: [`scripts/export_jlcpcb.py`](../scripts/export_jlcpcb.py)
- 関連仕様書: 固定穴座標と筐体スタックアップは [`docs/case_spec.md`](./case_spec.md)、トラックボール光学系は [`docs/trackball_spec.md`](./trackball_spec.md)、検証コマンド詳細は [`scripts/README.md`](../scripts/README.md) を参照してください。

---

## 1. 基板ファイル・カスタムライブラリ構成

### 1.1 プロジェクト構成（全3基板 ＋ 3-in-1 パネル：すべて板厚 `1.60 mm` FR-4 裏面 PCBA）

左右メイン基板および 3-in-1 パネルはファイル名サフィックス **`-choc`**（Kailh Choc V2 用ソケット `CPG135001S30`）と **`-mx`**（Cherry MX 用ソケット `CPG151101S11`）でフラットに分離し、センサーサブ基板（`curcur40-pmw3360`）は両バリアント完全共通です。ホットスワップソケット（計 40個）は JLCPCB での在庫切れを回避するため手ハンダ対象（PCBA の BOM / CPL から除外）とし、[`export_jlcpcb.py`](../scripts/export_jlcpcb.py)（`--variant choc|mx|all`）により各バリアントの 3-in-1 パネル `curcur40-panel-3in1-{choc,mx}.kicad_pcb` および製造データが自動生成されます。

| 区分 | 左手メイン (`pcbs/left/`) | 右手メイン (`pcbs/right/`) | TBセンサー (`pcbs/pmw3360/` 共通) |
| :--- | :--- | :--- | :--- |
| **Choc V2 (`-choc`)** | `curcur40-left-choc.{kicad_pro,kicad_sch,kicad_pcb}` | `curcur40-right-choc.{kicad_pro,kicad_sch,kicad_pcb}` | `curcur40-pmw3360.{kicad_pro,kicad_sch,kicad_pcb}` |
| **Cherry MX (`-mx`)** | `curcur40-left-mx.{kicad_pro,kicad_sch,kicad_pcb}` | `curcur40-right-mx.{kicad_pro,kicad_sch,kicad_pcb}` | *(同上・共通)* |
| **3-in-1 パネル** | `pcbs/panel/curcur40-panel-3in1-{choc,mx}.kicad_pcb`（製造データ: 配下 `jlcpcb/production_files/`） | — | — |

### 1.2 ローカルライブラリ管理ポリシー（標準ライブラリ上書き禁止）
汎用部品（`RP2040`, `SM06B-SRSS-TB`, `SolderJumper_3_Bridged12`, 受動部品・ダイオード等）はすべて KiCad 10.0 公式標準ライブラリを直接参照し、プロジェクトローカルの `sym-lib-table` / `fp-lib-table` で標準ライブラリをシャドウイングしてはなりません。ローカル登録は [`pcbs/common/kbd/`](../pcbs/common/kbd/) 配下の固有定義のみとします：

- **回路図シンボル（2ライブラリ）**:
  - [`kbd.kicad_sym`](../pcbs/common/kbd/kicad-symbols/kbd.kicad_sym)（由来: `foostan/kbd`, MIT）: 右手用電源シンボル（`+1V1R`, `+3V3R`, `+5VR`, `GNDR`, `VBUSR`）、逆付け RGB LED `YS-SK6812MINI-E`（Pin 2 `DOUT` を `output` に整合済）。
  - [`pmw3360_pcb.kicad_sym`](../pcbs/common/kbd/kicad-symbols/pmw3360_pcb.kicad_sym)（由来: `siderakb/pmw3360-pcb`, CERN-OHL-P v2）: `PMW3360DM-T2QU`（Pin 3 `VDDPIX` を内部レギュレータ出力 `power_out` に修正済）、`TLV74318PDBVR`。
- **フットプリント（`kbd.pretty` 計 7種・3Dモデル相対パス設定済）**:
  1. [`keyswitch_choc12_hotswap_1u.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/keyswitch_choc12_hotswap_1u.kicad_mod): Kailh Choc V2 ホットスワップソケット `CPG135001S30`（LCSC `C5333465`）。
  2. [`keyswitch_cherrymx_hotswap_1u.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/keyswitch_cherrymx_hotswap_1u.kicad_mod): Kailh Cherry MX ホットスワップソケット `CPG151101S11`（LCSC `C5184526`）。
  3. [`YS-SK6812MINI-E.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/YS-SK6812MINI-E.kicad_mod): 逆付け RGB LED。
  4. [`TS-1088R-02026.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/TS-1088R-02026.kicad_mod): SMD タクトスイッチ（BOOT / RESET）。
  5. [`USB_C_Receptacle_TYPE-C-31-M-13C.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/USB_C_Receptacle_TYPE-C-31-M-13C.kicad_mod): ミッドマウント USB-C 16ピン。
  6. [`Jack_PJ-398A-5A_PJ-399B-6A.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/Jack_PJ-398A-5A_PJ-399B-6A.kicad_mod): ミッドマウント 3.5 mm ジャック（`PJ-399B-6A` / `C128994`）。
  7. [`PMW3360DM-T2QU_16Pin.kicad_mod`](../pcbs/common/kbd/kicad-footprints/kbd.pretty/PMW3360DM-T2QU_16Pin.kicad_mod): 光学センサー 16ピン DIP（角穴 `16.90 × 8.70 mm`・非対称ガイドポスト穴付き）。

---

## 2. 基板物理仕様・デザインルール・3-in-1 パネル設計

### 2.1 外形・層構成・固定穴ルール

| 項目 | 左手 (`curcur40-left`) | 右手 (`curcur40-right`) | TBセンサー (`curcur40-pmw3360`) | 3-in-1 パネル (`curcur40-panel-3in1`) |
| :--- | :---: | :---: | :---: | :---: |
| **層数・板厚・銅箔** | 2層 / `1.60 mm` / `1 oz` | 2層 / `1.60 mm` / `1 oz` | 2層 / `1.60 mm` / `1 oz` | 2層 / `1.60 mm` / `1 oz` |
| **PCBA 実装面・種別** | 裏面 (`Bottom Side`) | 裏面 (`Bottom Side`) | 裏面 (`Bottom Side`) | 裏面 (`Bottom Side`) / `Standard PCBA`※ |
| **外形サイズ** | `114.35 × 91.86 mm` | `114.35 × 91.86 mm` | `29.73 × 29.35 mm` | **`131.05 × 210.07 mm`** |
| **PCB座標範囲 (`X`)** | `-119.0625 〜 -4.7625 mm` | `+4.7625 〜 +119.0625 mm` | `+13.7875 〜 +43.3625 mm` | `0.00 〜 131.00 mm` |
| **PCB座標範囲 (`Y`)** | `-24.3125 〜 +67.5000 mm` | `-24.3125 〜 +67.5000 mm` | `+33.5375 〜 +62.7375 mm` | `0.00 〜 210.02 mm` |
| **内部切り欠き窓** | なし | トラックボール L字逃げ<br>（`x ∈ [43.70, 74.30], y ≥ 37.80`） | 光学角穴<br>（`8.70 × 16.90 mm`） | USB-C 前方ルーター逃げ溝×2 |
| **M2 ネジ固定穴** | 6箇所 (`L1`〜`L6`: `⌀2.40 mm`) | 6箇所 (`R1`〜`R6`: `⌀2.40 mm`) | 4箇所 (`TB1`〜`TB4`: `⌀2.40 mm`) | 計 16箇所（座標は [`case_spec.md`](./case_spec.md) 参照） |
| **PCBA 実装点数** | **57 点** / 19 BOM種 | **56 点** / 20 BOM種 | **9 点** / 7 BOM種 | **122 点** / 26 BOM種 |

> ※ `SK6812MINI-E`（`C5149201`, MSL ベーキング対象）および `TYPE-C-31-M-13C`（`C2848620`）が JLCPCB で `Standard Only` 指定のため、PCBA 発注時は `Standard PCBA`（`Different Design: 3` / `Edge Rails: Added by Customer`）を使用します。

### 2.2 配線・2層両面 GND・サーマルリリーフ・SI（シグナルインテグリティ）・キープアウトルール
- **2層両面 GND 構成（板厚 `1.60 mm`, FR-4 `1 oz`）**:
  - `F.Cu`: 信号線 ＋ 全面 GND / GNDR ベタ充填（`ZONE_CONNECTION_THT_THERMAL`）
  - `B.Cu`: 部品実装面 ＋ 信号・電源配線 ＋ 空き領域 GND / GNDR ベタ充填（**`ZONE_CONNECTION_THERMAL`**：手ハンダソケット 40個および `0402` リフロー部品すべてにサーマルリリーフを適用し、ハンダ付け性とマンハッタン現象防止を両立。Via-in-Pad 完全ゼロ、標準 2層 PCBA 発注可）
- **最小クリアランス / 配線幅 / ビア**:
  - 左メイン基板: クリアランス `0.16 mm`、最小配線幅 `0.16 mm`（電源幹線 `VBUS` / `+5V` / `Net-(D1-K)` は最大 `0.40 mm` へ安全拡幅）、標準ビア `0.50 / 0.30 mm`（`-mx` は `0.45 / 0.30 mm`、Via-in-Pad ゼロ、GND ステッチビア `93〜131個`）。
  - 右メイン基板: クリアランス `0.16 mm`、最小配線幅 `0.15 mm`（電源幹線 `VBUSR` / `+5VR` / `Net-(rD1-K)` は最大 `0.40 mm` へ安全拡幅）、標準ビア `0.45 / 0.30 mm`（`0.075 mm` アニュラーリング、Via-in-Pad ゼロ、GNDR ステッチビア `64〜73個`）。
  - TBセンサー基板 (`curcur40-pmw3360`): `F.Cu` / `B.Cu` 両面 `GNDR` ベタ充填 ＋ 0-VIP ステッチビア `11個` ＋ `PMW3360` Pin 8 45° 4本スポークサーマルリリーフ。
- **2層 SI 自動検証 PASS**:
  - 左右メイン基板ともに、`F.Cu` / `B.Cu` 両面 GND 充填・ステッチビア `≥ 50個`、USB 2.0 `D+/D-`（`≤ 60 mm`・スキュー `≤ 5.5 mm`・ビア `≤ 2`）、`12 MHz` 水晶（`≤ 15 mm`・ビア 0・高速線離隔 `≥ 2.0 mm`）、`QSPI`（`≤ 30 mm`・ビア `≤ 2`）、`SPI1`（`≤ 45 mm`・ビア `≤ 2`）、電源幹線最大幅 `≥ 0.35 mm`（実測 `0.40 mm`）、全 IC パスコン距離（`≤ 5.0 mm`）、および `Edge.Cuts` 切り欠き〜ビア離隔 `≥ 0.20 mm` を合格しています。
- **USB-C / TRRS 切り欠き内角逃げ**: ホスト USB-C 切り欠き内角には `R = 0.90 mm` ドッグボーン逃げを設定。
- **ネジ座面・インサート短絡防止キープアウト**: `F.Cu` / `B.Cu` 両面に対し、全固定穴周囲（`L1`〜`L6`, `R1`〜`R6`: `F.Cu r = 2.30 mm` / `B.Cu r = 2.00 mm`；`TB1`〜`TB4`: 両面 `r = 2.00 mm`）に円形 `Rule Area` 銅箔禁止領域を設定。
- **3-in-1 パネル構造**: 外周 `5.00 mm` コンベヤレール、中央 H形補強リブ、非対称フィデューシャル 3点（`FID1`〜`FID3`）、ツール穴 4点（`TH1`〜`TH4`: `⌀2.00 mm`）、マウスバイトタブ（`⌀0.55 mm` NPTH、全銅箔から `≥ 0.48 mm` 離隔）。

---

## 3. 回路ブロック別設計根拠

1. **電源・逆流防止・LED ロジック閾値マージン**:
   - PC側 `VBUS` 逆流防止ダイオード `ZD1` / `rZD1` に **`40V 1A` ショットキー `1N5819WS`（`C191023` Basic）** を採用。
   - RGB LED 電源ラインの `D1` / `rD1` に **シリコンスイッチングダイオード `1N4148WS`（`C2128` Basic、連続定格 `150 mA`）** を直列挿入し、順方向降下により `YS-SK6812MINI-E` の入力 High 閾値を確保（FW 側 `max_brightness: 50` 維持）。
   - `3.3 V` 生成には **`LDL1117S33R`（`C435835`）** を使用。`VBUS` 分圧（`5.6 kΩ` / `10 kΩ`）を `GPIO13`（`/USB_VBUS_PIN`）へ入力してマスター／スレーブを自動判定。
2. **左右間ミッドマウント TRRS (`J2` / `rJ2`: `PJ-399B-6A`) と `115.2 kbps` 半二重 PIO シリアル**:
   - 左右間コネクタを `PJ-399B-6A`（`C128994`、`(∓4.7675, +32.0000)`）へ統一し、不要な直列保護抵抗を撤廃した直結構成（`+5V`, `GND`, `/TX` on `GPIO12`）とすることで、ケーブル取り回し性と信号マージンを両立しています。
3. **水晶発振回路の負荷容量 `DNP` 仕様（`Y1` / `rY1` と `C1, C2, rC1, rC2`）**:
   - 採用水晶 `Y1` / `rY1`（`C91749`: `12 MHz`, `C_L = 18 pF`, `ESR ≤ 100 Ω`）＋ `1 kΩ` 制動抵抗（`R3 / rR3`）構成において、RP2040 `XOSC` の発振余裕を確保するため **`C1, C2, rC1, rC2` は `DNP`（未実装）** を維持します。
4. **左右自動判定ピン（`RP2040` Pin 32 `GPIO21`）と許容 ERC 警告**:
   - 左手 `U1` の `GPIO21` は `+3V3`（HIGH）、右手 `rU1` の `GPIO21` は `GNDR`（LOW）へ直結。純正 `MCU_RaspberryPi:RP2040` シンボル使用に伴う ERC `[pin_to_pin]` 警告 **1件のみ** を正常仕様とします。
5. **右手 トラックボールセンサーサブ基板インターフェース（`rJ3` ⇔ `J1`）**:
   - 右メイン `rJ3`（`(61.50, -20.00)` 南向き＝トラックボール方向へ開口）とセンサー基板 `J1`（ともに JST SH 6P `SM06B-SRSS-TB(LF)(SN)` `C160405`）を 6ピンフラットケーブルで接続します。
   - `PMW3360DM-T2QU`（`U1`）の Pin 3（`VDDPIX`）は内部レギュレータ出力のため外部 `1.8 V` と接続せず独立ネット維持。`JP1` は銅箔ブリッジ済、`R4 / C5 / J4 / rJ4` は `DNP` 維持。

---

## 4. RP2040 ピンアサイン対応表（`v3` 確定版）

| Pin番号 | RP2040 ピン名 | 左手 (`U1`) ネット | 左手 機能 | 右手 (`rU1`) ネット | 右手 機能 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **2** | `GPIO0` | `/KEY4` | キー `[0, 5]` (`SW4`) | `/KEY13` | キー `[4, 2]` (`rSW13`) |
| **3** | `GPIO1` | `/KEY6` | キー `[1, 4]` (`SW6`) | `/KEY18` | キー `[4, 1]` (`rSW18`) |
| **4** | `GPIO2` | `/KEY3` | キー `[1, 5]` (`SW3`) | `/KEY12` | キー `[4, 3]` (`rSW12`) |
| **5** | `GPIO3` | `/KEY7` | キー `[2, 4]` (`SW7`) | `/KEY17` | キー `[5, 1]` (`rSW17`) |
| **6** | `GPIO4` | `/KEYEX1` | キー `[0, 6]` (`EXSW1`) | `/KEY14` | キー `[5, 2]` (`rSW14`) |
| **7** | `GPIO5` | `/KEYEX3` | キー `[3, 6]` (`EXSW3`) | `/KEY16` | キー `[6, 1]` (`rSW16`) |
| **8** | `GPIO6` | `NC` | 予備 | **`/NCS`** | **PMW3360 SPI CS (`rJ3`)** |
| **9** | `GPIO7` | `NC` | 予備 | `/KEY15` | キー `[6, 2]` (`rSW15`) |
| **11** | `GPIO8` | `/KEYEX2` | キー `[1, 6]` (`EXSW2`) | **`/MISO`** | **PMW3360 SPI MISO (`rJ3`)** |
| **12** | `GPIO9` | `/KEY2` | キー `[2, 5]` (`SW2`) | `/KEY11` | キー `[5, 3]` (`rSW11`) |
| **13** | `GPIO10` | **`/LED`** | **左手 RGB LED `DIN` (21灯)** | **`/SCLK`** | **PMW3360 SPI SCLK (`rJ3`)** |
| **14** | `GPIO11` | `/KEY1` | キー `[3, 5]` (`SW1`) | **`/MOSI`** | **PMW3360 SPI MOSI (`rJ3`)** |
| **15** | `GPIO12` | `/TX` | 左右間シリアル (`J2` TRRS) | `/TX` | 左右間シリアル (`rJ2` TRRS) |
| **16** | `GPIO13` | `/USB_VBUS_PIN` | VBUS 検出 | `/USB_VBUS_PIN` | VBUS 検出 |
| **17** | `GPIO14` | `/KEY9` | キー `[3, 3]` (`SW9`) | **`/LED`** | **右手 RGB LED `DIN` (19灯)** |
| **18** | `GPIO15` | `/KEY8` | キー `[3, 4]` (`SW8`) | `/KEY10` | キー `[6, 3]` (`rSW10`) |
| **24 / 25** | `SWCLK / SWDIO` | `/SWCLK, /SWD` | `J4` (`DNP`) | `/SWCLK, /SWD` | `rJ4` (`DNP`) |
| **26** | `RUN` | `Net-(U1-RUN)` | リセット `SMDSW2` | `Net-(rU1-RUN)` | リセット `rSMDSW2` |
| **27** | `GPIO16` | `/KEY16` | キー `[2, 1]` (`SW16`) | `/KEY9` | キー `[7, 3]` (`rSW9`) |
| **28** | `GPIO17` | `NC` | ― | `/KEY5` | キー `[4, 4]` (`rSW5`) |
| **29** | `GPIO18` | `/KEY17` | キー `[1, 1]` (`SW17`) | `/KEY6` | キー `[5, 4]` (`rSW6`) |
| **30** | `GPIO19` | `NC` | ― | `NC` | ― |
| **31** | `GPIO20` | `/KEY18` | キー `[0, 1]` (`SW18`) | `/KEY7` | キー `[6, 4]` (`rSW7`) |
| **32** | **`GPIO21`** | **`+3V3`** | **左右判定 (HIGH)** | **`GNDR`** | **左右判定 (LOW)** |
| **34** | `GPIO22` | `NC` | ― | `/KEY8` | キー `[7, 4]` (`rSW8`) |
| **35** | `GPIO23` | `/KEY13` | キー `[0, 2]` (`SW13`) | `/KEY2` | キー `[6, 5]` (`rSW2`) |
| **36** | `GPIO24` | `/KEY14` | キー `[1, 2]` (`SW14`) | `NC` | ― |
| **37** | `GPIO25` | `/KEY15` | キー `[2, 2]` (`SW15`) | `NC` | ― |
| **38** | `GPIO26` | `/KEY12` | キー `[0, 3]` (`SW12`) | `/KEY3` | キー `[5, 5]` (`rSW3`) |
| **39** | `GPIO27` | `/KEY11` | キー `[1, 3]` (`SW11`) | `/KEYEX2` | キー `[5, 6]` (`rEXSW2`) |
| **40** | `GPIO28` | `/KEY10` | キー `[2, 3]` (`SW10`) | `/KEY4` | キー `[4, 5]` (`rSW4`) |
| **41** | `GPIO29` | `/KEY5` | キー `[0, 4]` (`SW5`) | `/KEYEX1` | キー `[4, 6]` (`rEXSW1` 40thキー) |
| **46 / 47** | `USB_DM / DP` | `Net-(U1-USB_*)` | PC側 USB (`27 Ω` 経由) | `Net-(rU1-USB_*)` | PC側 USB (`27 Ω` 経由) |
| **51〜56** | `QSPI_*` | `/QSPI_*` | Flash `U4` ＆ `SMDSW1` | `/QSPI_*` | Flash `rU4` ＆ `rSMDSW1` |

---

## 5. PCBA 実装部品・THT 部品一覧（LCSC 番号リファレンス）

3-in-1 パネル上では、左手はそのまま、右手は `r*`、TBセンサー基板は `p*` のプレフィックスが付与されます。

| カテゴリ | 左リファレンス | 右メイン / TBセンサー | 型番・値 | LCSC 番号 | パッケージ | 左数 | 右+TB数 |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| **MCU** | `U1` | `rU1` | `RP2040` | `C2040` | `QFN-56-1EP_7x7mm` | 1 | 1 |
| **QSPI Flash** | `U4` | `rU4` | `W25Q128JVSIQ` (16MB) | `C113767` (Basic互換 `C97521`) | `SOIC-8_5.3x5.3mm` | 1 | 1 |
| **3.3V LDO** | `U2` | `rU2` | `LDL1117S33R` | `C435835` | `SOT-223-3_TabPin2` | 1 | 1 |
| **ESD 保護 IC** | `U3, U5` | `rU3, rU5` | `USBLC6-2SC6` | `C7519` | `SOT-23-6` | 2 | 2 |
| **水晶振動子** | `Y1` | `rY1` | `12MHz 18pF` | `C91749` | `SMD_3225-4Pin` | 1 | 1 |
| **ショットキーD** | `ZD1` | `rZD1` | `1N5819WS` | `C191023` (Basic) | `D_SOD-323` | 1 | 1 |
| **スイッチングD** | `D1` | `rD1` | `1N4148WS` | `C2128` (Basic) | `D_SOD-323` | 1 | 1 |
| **USB-C (16P)** | `J1` | `rJ1` | `TYPE-C-31-M-13C` | `C2848620` (Standard) | `kbd:TYPE-C-31-M-13C` | 1 | 1 |
| **TRRS (3.5mm)** | `J2` | `rJ2` | `PJ-399B-6A` | `C128994` | `kbd:AudioJack4_PJ-399B-6A_MidMount` | 1 | 1 |
| **タクトSW** | `SMDSW1, 2` | `rSMDSW1, 2` | `TS-1088R-02026` | `C455280` | `kbd:TS-1088R-02026` | 2 | 2 |
| **逆付け RGB LED** | `LED1..18, EXLED1..3` | `rLED2..18, rEXLED1, 2` | `YS-SK6812MINI-E` | `C5149201` (Standard/Bake) | `kbd:YS-SK6812MINI-E` | 21 | 19 |
| **手ハンダ ソケット** | `SW1..18, EXSW1..3` | `rSW2..18, rEXSW1, 2` | Choc: `CPG135001S30` / MX: `CPG151101S11` | PCBA 除外（在庫切れ回避・手ハンダ） | `kbd:keyswitch_{choc12,cherrymx}_hotswap_1u` | 21 | 19 |
| **MLCC (0402)** | `C3`〜`C17` (`C1, C2` DNP) | `rC3`〜`rC17` (`rC1, rC2` DNP) | `100nF` / `1uF` / `10uF` | `C1525` / `C52923` / `C15525` | `0402` (Basic/Ext) | 15 | 15 |
| **抵抗 (0402)** | `R1`〜`R9` | `rR1`〜`rR9` | `27` / `1k` / `5.1k` / `5.6k` / `10k` | `C2909343` / `C11702` / `C25905` / `C25908` / `C25744` | `0402` | 9 | 9 |
| **JST SH 6P** | ― | `rJ3` / `pJ1` (`J1`) | `SM06B-SRSS-TB(LF)(SN)` | `C160405` | `JST_SH_1x06_Horiz` | 0 | 1 + 1 |
| **1.8V LDO** | ― | `pU2` (`U2`) | `TLV74318PDBVR` | `C485152` | `SOT-23-5` | 0 | 1 |
| **MLCC (0603)** | ― | `pC1`〜`pC4` (`C5` DNP) | `4.7uF` / `100nF` / `1uF`(2) | `C19666` / `C14663` / `C15849` | `0603` (Basic) | 0 | 4 |
| **抵抗 (0603)** | ― | `pR1`〜`pR3` (`R4` DNP) | `10k`(2) / `39R`(1) | `C25804` / `C23154` | `0603` | 0 | 3 |
| **手ハンダ THT** | ― | `pU1` (`U1`) | `PMW3360DM-T2QU` | PCBA 除外（手ハンダ） | 専用 THT | 0 | 1 |
| **銅箔 / DNP** | `C1, C2, J4` (DNP) | `rC1, rC2, rJ4, pR4, pC5, pJP1` | 水晶負荷容量未実装 / SWD 端子 / 予備 RC / ブリッジ済ジャンパ | PCBA 除外 | ― | 0 | 0 |
