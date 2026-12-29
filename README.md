# curcur40

**curcur40 v3** は、[Corne Keyboard (crkbd v4)](https://github.com/foostan/crkbd) をベースに、**40キー左右分割配列（Kailh Choc V2 版 `-choc` / Cherry MX 版 `-mx` の 2バリアント展開 ＋ 40灯 RGB LED）**、右手親指の **光学式トラックボール（`25 mm` 標準 ／ `19 mm` 西寄り専用右ケース＋偏心カップオプション、2D 慣性ドラッグスクロール対応）**、**ミッドマウント TRRS 左右間接続**、**左手／右手どちらでもマスター接続可能な厳格 SI 配線基板**、および **フラット＆コンパクト密閉ケース（左右・両バリアント同一外形 `118.30 × 95.81 × 23.00 mm`）** を統合したカスタムエルゴノミクスキーボードです。

> 製作・部品調達・発注手順は **[ビルドガイド (`docs/buildguide_jp.md`)](./docs/buildguide_jp.md)**、各部の設計仕様書は **[3. ドキュメントインデックス](#3-ドキュメントインデックス-documentation-index)** を参照してください。

![Full Assembly Isometric](./docs/assets/render_full_assembly_iso.png)

---

## 1. 外部仕様 (External Specifications)

### 1.1 ギャラリー (Gallery)

#### 3D 組み立てアニメーション（v3 全体フロー）

[![curcur40 v3 3D 組み立てアニメーション](./docs/assets/assembly_animation.webp)](./docs/assets/assembly_animation.mp4)

> トラックボールユニットの準備から密閉ケース・メイン基板・トッププレート・40キー・25 mm ボール装着までの全体フロー（クリックで 1080p 60fps 動画 [`docs/assets/assembly_animation.mp4`](./docs/assets/assembly_animation.mp4) を開きます）。

#### 本体外観（Choc V2 × 19mm / Cherry MX × 25mm）

| 斜視ビュー：Choc V2 × 19mm | 斜視ビュー：Cherry MX × 25mm |
| :---: | :---: |
| ![ISO Choc 19mm](./docs/assets/render_full_assembly_choc_19mm_iso.png) | ![ISO MX 25mm](./docs/assets/render_full_assembly_mx_25mm_iso.png) |

| 上面ビュー：Choc V2 × 19mm | 上面ビュー：Cherry MX × 25mm |
| :---: | :---: |
| ![Top Choc 19mm](./docs/assets/render_full_assembly_choc_19mm_top.png) | ![Top MX 25mm](./docs/assets/render_full_assembly_mx_25mm_top.png) |

| 正面水平ビュー：Choc V2 × 19mm<br>（キー `26.6 mm` / 球 `31.8 mm`・`+5.2 mm`） | 正面水平ビュー：Cherry MX × 25mm<br>（キー `33.2 mm` / 球 `37.8 mm`・`+4.6 mm`） |
| :---: | :---: |
| ![Front Choc 19mm](./docs/assets/render_full_assembly_choc_19mm_front.png) | ![Front MX 25mm](./docs/assets/render_full_assembly_mx_25mm_front.png) |

#### トラックボールカップ（19mm / 25mm）

| カップ単体：19mm | カップ単体：25mm |
| :---: | :---: |
| ![Trackball Cup 19mm](./docs/assets/trackball_cup_19mm_render.png) | ![Trackball Cup 25mm](./docs/assets/trackball_cup_25mm_render.png) |

| ボール組込：19mm | ボール組込：25mm |
| :---: | :---: |
| ![Trackball Cup 19mm with Ball](./docs/assets/trackball_cup_19mm_with_ball_render.png) | ![Trackball Cup 25mm with Ball](./docs/assets/trackball_cup_25mm_with_ball_render.png) |

#### 底面ビュー（Choc V2 / Cherry MX・19mm / 25mm 共通 `23.0 mm` 密閉フラット底面）

![Full Assembly Bottom](./docs/assets/render_full_assembly_bottom.png)

#### 基板・トッププレート外観

| 左メイン基板 表面 (`F.Cu`) | 左メイン基板 斜視 | 左メイン基板 裏面 (`B.Cu`) |
| :---: | :---: | :---: |
| ![Left PCB Top](./docs/assets/render_left_top.png) | ![Left PCB Iso](./docs/assets/render_left_iso.png) | ![Left PCB Bottom](./docs/assets/render_left_bottom.png) |

| 右メイン基板 表面 (`F.Cu`) | 右メイン基板 斜視 | 右メイン基板 裏面 (`B.Cu`) |
| :---: | :---: | :---: |
| ![Right PCB Top](./docs/assets/render_right_top.png) | ![Right PCB Iso](./docs/assets/render_right_iso.png) | ![Right PCB Bottom](./docs/assets/render_right_bottom.png) |

| 左トッププレート | 右トッププレート | TBセンサー基板 表 (`F.Cu`) | TBセンサー基板 裏 (`B.Cu`) |
| :---: | :---: | :---: | :---: |
| ![Left Plate](./docs/assets/render_plate_left.png) | ![Right Plate](./docs/assets/render_plate_right.png) | ![PMW3360 Top](./docs/assets/render_pmw3360_top.png) | ![PMW3360 Bottom](./docs/assets/render_pmw3360_bottom.png) |

---

### 1.2 ハードウェア仕様 (Hardware Specifications)

| 項目 | 仕様 |
| :--- | :--- |
| **フォームファクタ** | 左右分割型 カラムスタッガード配列（全キー 1u・ホットスワップ対応） |
| **キー数・入力構成** | **計 40 キー（ホットスワップ）＋ トラックボール（`25 mm` 標準 / `19 mm` オプション）**<br>・**左手 (21キー)**: メイン `3 × 5` (15) ＋ 人差し指内側縦 2キー ＋ 親指 4キー<br>・**右手 (19キー + TB)**: メイン `3 × 5` (15) ＋ 人差し指内側縦 2キー（`rEXSW1`, `rEXSW2`）＋ 親指内側 2キー（左手対称）＋ **小指側光学式トラックボール** |
| **対応キースイッチ / キャップ** | ・**Choc V2 版 (`-choc`)**: Kailh Choc V2（`CPG1353`）＋ ロープロファイル 1u キーキャップ（キー上面 `26.60 mm`）<br>・**Cherry MX 版 (`-mx`)**: Cherry MX 互換スイッチ ＋ MX 1u キーキャップ（Cherry R3 上面 `33.20 mm`）<br>※ トッププレート・トラックボールカップ・センサー基板・ファームウェアは両版完全共通 |
| **本体外形寸法（片側）** | 幅 **`118.30 mm`** × 奥行 **`95.81 mm`** × ケース高 **`23.00 mm`**（左右・Choc V2 / Cherry MX・`25 mm` / `19 mm` 共通フラット底面） |
| **チルト / テンティング** | フラット密閉底面（市販の後付け折りたたみスタンド・ゴム足で自由にチルト／テンティング可能） |
| **トラックボール（右手親指）** | `PMW3360` + `LM19-LSI`（`800 CPI`、3点セラミック球支持、素手着脱可能な 3本爪スナップ保持、プレート上面ツライチ）<br>・**`25 mm` 標準 (`cases/right-{choc,mx}-25mm.step` ＋ `cases/trackball-cup-25mm.step`)**: `⌀25.0 mm` 球（`55.0°` 支持、球頂点 `37.80 mm`：Choc 比 `+11.20 mm` / MX 比 `+4.60 mm`、Choc・MX 両対応）<br>・**`19 mm` オプション (`cases/right-{choc,mx}-19mm.step` ＋ `cases/trackball-cup-19mm.step`)**: `⌀19.0 mm` 球（`62.0°` 支持、球頂点 `31.80 mm`：Choc 比 `+5.20 mm` / MX 比 `-1.40 mm`、主に Choc V2 向け）。専用右ケースでセンサーごと `-3.00 mm` 西寄り配置し 25 mm 球と同じ親指距離・正対光学距離を維持しつつ、メイン基板・トッププレート・左手ケースは 100% 共用 |
| **接続インターフェース** | ・**PC接続**: 北面 USB Type-C（`J1` / `rJ1`：**左手マスター・右手マスター両対応**、厳格 SI 配線済）<br>・**左右間接続**: 内側側面 3.5 mm TRRS（ミッドマウント `PJ-399B-6A`、`115.2 kbps` 半二重 PIO シリアル） |
| **LED ライティング** | 各キー独立 RGB バックライト（計 **40灯**：左 21灯 `GP10` / 右 19灯 `GP14`、QMK RGB Matrix 対応） |
| **締結構造** | 全 16箇所統一 `M2 × 6.0 mm` ネジ ＋ 熱圧入真鍮インサート（キー谷間 12箇所 ＋ トラックボール下段 4箇所） |

---

### 1.3 ソフトウェア仕様 (Firmware & Keymap Specifications)

- **対応ファームウェア**: QMK Firmware / VIA / **Vial（推奨・最大 6レイヤー、GUI リアルタイム編集対応）**
- **ポインティング ＆ スクロール専用カスタムキーコード**（Vial `User` タブ / VIA `Custom` タブ）:

| キーコード (Vial表示) | 機能 |
| :--- | :--- |
| **`SCRL_MO` (`USER00`)** | 押している間、トラックボールが **2D 慣性高速ドラッグスクロール** に切り替わる（離すと即座にブレーキがかかり通常カーソル移動へ復帰） |
| **`SCRL_TG` (`USER01`)** | トラックボールの **2D 慣性高速ドラッグスクロール** をトグル切り替え |
| **`SCRL_SL` (`USER02`)** | 押している間、慣性を無効化した **低速精密 2D ドラッグスクロール** に切り替わる |
| **`AML_TOG` (`USER04`)** | **オートマウスレイヤー（`Layer 1` 自動切替）** の ON / OFF を切り替え（EEPROM 保存、初期値 ON） |
| **`AML_INC` (`USER05`)** | オートマウスレイヤーの維持時間を **`+100 ms` 延長**（上限 `2500 ms`、初期値 `650 ms`、EEPROM 保存） |
| **`AML_DEC` (`USER06`)** | オートマウスレイヤーの維持時間を **`-100 ms` 短縮**（下限 `150 ms`、初期値 `650 ms`、EEPROM 保存） |
| **`LT5_SCRL_MO` (`USER07`)** | 押している間、`Layer 5` を有効化しつつトラックボールを **2D 慣性高速ドラッグスクロール** に切り替える（離すとレイヤー復帰＆即ブレーキ） |

- **ポインティング補助挙動**:
  - **オートマウスレイヤー（`Layer 1` / 初期維持時間 `650 ms`）**: トラックボール移動時に自動有効化し、通常キー押下で即時解除されます。他レイヤー（`Layer 2..5`）より下位に配置しているため、QMK 標準の多段レイヤー仕様により `LT` / `MO` でのレイヤー切り替え時は切り替え先レイヤーが自然に優先されます（慣性惰走中は誤発動しません）。
  - **Tap Dance ボール移動時の即スクロール確定**: `On Hold = SCRL_MO / SCRL_SL / LT5_SCRL_MO` を設定した `TD(n)` を押しながらボールを動かすと `0 ms` 遅延で即座にスクロール（`LT5_SCRL_MO` は同時に `Layer 5` も有効化）へ確定します。
  - **タッチ即停止 ＆ ズーム誤爆ガード**: 慣性惰走中にボールへ軽く触れる／クリックする／`Ctrl`・`Alt`・`GUI` を押すと即座に停止します。
- **ケース解体不要のブートローダ起動（DFU / `RPI-RP2` マウント）**:
  - **Bootmagic**: USB を抜いた状態で、**左手は左上端キー（`Tab` `[0, 1]`）、右手は右上端キー（`Q` `[4, 1]`）を押したまま USB を接続**。

#### デフォルトキーマップ（Vial 標準構成：全 6レイヤー・プリセット内蔵）

| 行 | 左手 1 | 左手 2 | 左手 3 | 左手 4 | 左手 5 | 左手 内側 | 右手 内側 | 右手 5 | 右手 4 | 右手 3 | 右手 2 | 右手 1 |
| :-: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **上段** | `Tab` | `W` | `E` | `R` | `F` | `-` | **`BTN3`** | `J` | `U` | `I` | `O` | `Q` |
| **中段** | `A` | `S` | `D` | `T` | `G` | `Shift+;` | **`BTN1`** | `H` | `Y` | `K` | **`TD(0)` (`L`/`SCRL_MO`)** | `P` |
| **下段** | `LShift` | `Z` | `X` | `C` | `V` | *(なし)* | *(なし)* | `B` | `N` | `M` | `,` | `.` |
| **親指** | | | `LGUI` | `Alt / 無変換` | `Ctrl / Esc` | **`LT(2, Space)`** | **`LT(3, Enter)`** | **`LT(4, 変換)`** | *(TB領域)* | *(TB領域)* | | |

---

## 2. ライセンス・謝辞 (License & Credits)

本プロジェクトは以下のオープンソースプロジェクトをベースに派生・設計されています。各オリジナル作者の皆様に深く感謝いたします。

| 対象領域 | 派生元・原著作者 | 適用ライセンス | 主な改変内容（CC BY 4.0 Sec. 3(a) / CERN-OHL-P v2 Sec. 3.3 準拠） |
| :--- | :--- | :--- | :--- |
| **基板・プレート・ケース・ドキュメント・スクリプト**<br>(`pcbs/`, `plates/`, `cases/`, `docs/`, `scripts/`) | **[foostan/crkbd](https://github.com/foostan/crkbd)**<br>(`foostan` / Kosuke Adachi) | **[MIT License](./LICENSE_MIT)** ＆<br>**[CC BY 4.0](./LICENSE_CC)** | Corne v4 をベースに 40キー Choc V2 配列・右手 25mm トラックボール分離サブ基板統合、KiCad 10.0 対応、左右対称 SI 配線・TRRS 接続・フラット密閉ケース新規設計 |
| **KiCad カスタムライブラリ**<br>(`pcbs/common/kbd/` 内 `kbd.*`) | **[foostan/kbd](https://github.com/foostan/kbd)**<br>(`foostan`) | **[MIT License](./pcbs/common/kbd/LICENSE)** | KiCad 10.0 標準シンボル整合、`YS-SK6812MINI-E` 電気属性修正、ミッドマウント TRRS / USB-C フットプリント整備、相対 3Dモデルパス化 |
| **PMW3360 シンボル・フットプリント**<br>(`pmw3360_pcb.kicad_sym`, `PMW3360DM-T2QU_16Pin.kicad_mod`) | **[siderakb/pmw3360-pcb](https://github.com/siderakb/pmw3360-pcb)**<br>(`siderakb` / `ziteh`) | **[CERN-OHL-P v2](./LICENSE_CERN_OHL_P_V2)** | `PMW3360DM-T2QU` Pin 3 (`VDDPIX`) を `power_out` へ修正、KiCad 10.0 スルーホールパッド層補完、専用サブ基板 `curcur40-pmw3360` へ統合 |
| **ファームウェア (`kbd_firmware/`)**<br>(`kbd_firmware/keyboards/curcur40/`) | **[foostan/kbd_firmware](https://github.com/foostan/kbd_firmware)**<br>**[QMK](https://github.com/qmk/qmk_firmware)** / **[Vial-QMK](https://github.com/vial-kb/vial-qmk)** | **GPL-2.0-or-later** | 40キー／40LED 左右別 `WS2812_DI_PIN` マトリクス、RP2040 半二重 PIO シリアルドライバ＆ 1:1 ロスレス分割ポインティング、`SPI1` `PMW3360` 2D慣性ドラッグスクロール＆オートマウスレイヤー実装 |

---

## 3. ドキュメントインデックス (Documentation Index)

| ドキュメント | 対象読者・内容 |
| :--- | :--- |
| **[ビルドガイド (`docs/buildguide_jp.md`)](./docs/buildguide_jp.md)** | **製作・発注する方向け**: 購入パーツ一覧（BOM・URL）、JLCPCB / JLC3DP の実発注手順とノウハウ、熱圧入・組立・FW書き込み手順 |
| **[ケース・プレート設計仕様書 (`docs/case_spec.md`)](./docs/case_spec.md)** | **内部設計**: 垂直 Z軸スタックアップ、全 16箇所インサート座標、トッププレート、フラットボトムケース・ポート開口・受け棚の設計根拠 |
| **[PCB・回路設計仕様書 (`docs/pcb_spec.md`)](./docs/pcb_spec.md)** | **内部設計**: 全3基板＋3-in-1 パネル仕様、電源/ESD/左右判定/SI配線の設計根拠、RP2040 ピンアサイン、SMD 部品（LCSC）一覧 |
| **[トラックボール設計仕様書 (`docs/trackball_spec.md`)](./docs/trackball_spec.md)** | **内部設計**: PMW3360 + LM19 光学距離（`2.40 mm`）設計、55° セラミック支持球の乗り上げ防止力学、2D慣性ドラッグスクロール FW 処理 |
| **[スクリプト・自動検証リファレンス (`scripts/README.md`)](./scripts/README.md)** | **開発・検証向け**: 3D CAD・プレート・JLCPCB データ・プレビュー生成スクリプトの実行方法と DFM / SI / 6-DOF / 干渉ゼロ検証基準 |
| **[ファームウェア README (`kbd_firmware/readme.md`)](./kbd_firmware/readme.md)** | QMK / Vial ビルドコマンドおよびカスタムキーコード概要（英語） |
