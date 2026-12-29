# curcur40 ビルドガイド・部品調達・発注ガイド (`buildguide_jp.md`)

本書は **curcur40 v3** を 1台製作するための **購入部材リスト（BOM・購入先 URL）**、**JLCPCB / JLC3DP への発注手順と実戦ノウハウ**、および **組み立て・ファームウェア書き込み手順** をまとめた総合ガイドです。

![curcur40 全体プレビュー（斜視）](./assets/render_full_assembly_iso.png)

### 3D 組み立てアニメーション（全体フロー）

[![curcur40 v3 3D 組み立てアニメーション](./assets/assembly_animation.webp)](./assets/assembly_animation.mp4)

> トラックボールユニットの準備から密閉フラットケース・真鍮インサート 16箇所・左右メイン基板・トッププレート・40キー・25 mm ボールの組み上げまでを通しで確認できます（クリックで 1080p 60fps 動画 [`docs/assets/assembly_animation.mp4`](./assets/assembly_animation.mp4) を開きます）。

| 上面ビュー（40キー・右手内側2キー＋小指側25mmトラボ） | 底面ビュー（左右同一 `23.0 mm` 密閉フラット底面） |
| :---: | :---: |
| ![curcur40 上面プレビュー](./assets/render_full_assembly_top.png) | ![curcur40 底面プレビュー](./assets/render_full_assembly_bottom.png) |

---

# Step 1: 資材一覧・発注手順・実発注ノウハウ

## 1-1. 調達の全体像（3ルート）

1. **JLCPCB（基板製造 ＋ PCBA 実装）**:
   - 左メイン基板・右メイン基板・TBセンサーサブ基板の 3枚を 1枠にまとめた **3-in-1 統合 PCBA パネル（Choc V2 版 `-choc` または Cherry MX 版 `-mx` のいずれか 1種）** と **FR-4 トッププレート（左右 2種・両版共通）** の計 3アイテムを発注します（すべて標準板厚 `1.6 mm`）。
   - RP2040、Flash、0402/0603 微細受動部品、逆付け RGB LED（全 40個）、USB-C、TRRS、JST SH コネクタまで裏面（`Bottom Side`）に一括自動実装されて届きます（品切れしやすいホットスワップソケット 40個は PCBA データから除外しており、通販調達＋手ハンダします）。
2. **JLC3DP（3Dプリント造形：3種）**:
   - 左右ボトムケース（Choc V2 版は `left-choc.step` / `right-choc-{25,19}mm.step`、Cherry MX 版は `left-mx.step` / `right-mx-{25,19}mm.step`）およびトラックボールカップ（`trackball-cup-{25,19}mm.step`・両版共通）の 3点を造形します。
3. **市販購入パーツ（通販）**:
   - ホットスワップソケット 40個・キースイッチ 40個・1u キーキャップ 40個、トラックボール球（25 mm 標準、または 19 mm 専用オプション時は 19 mm）、セラミック支持球 3個、`PMW3360`＋`LM19-LSI` レンズ、JST SH 6P ケーブル 1本、真鍮インサート 16個、統一 `M2 × 6.0 mm` ネジ 16本、TRRS ケーブル 1本、USB-C ケーブル 1本、お好みのゴム足／後付けスタンドを揃えます。手ハンダ作業は **ホットスワップソケット（2パッド SMD × 40個）と `PMW3360`（16ピン × 1個）のみ** です。

---

## 1-2. JLCPCB 発注ガイド（基板・PCBA・トッププレート）

JLCPCB（[https://jlcpcb.com/](https://jlcpcb.com/)）にて、以下の **★①〜③ の計 3アイテム** を発注します。

| 対象 | 発注種別 | 最小発注数 | ガーバー (ZIP) | BOM (部品表 CSV) | CPL (座標 CSV) |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **★① 3-in-1 統合パネル（Choc V2 版）**<br>(`curcur40-panel-3in1-choc`) | **2層 PCB + PCBA**<br>(`Bottom Side` / `1.6 mm`) | 5枚<br>(PCBAは2枚〜) | [GERBER-curcur40-panel-3in1-choc.zip](../pcbs/panel/jlcpcb/production_files/GERBER-curcur40-panel-3in1-choc.zip) | [BOM-curcur40-panel-3in1-choc.csv](../pcbs/panel/jlcpcb/production_files/BOM-curcur40-panel-3in1-choc.csv) | [CPL-curcur40-panel-3in1-choc.csv](../pcbs/panel/jlcpcb/production_files/CPL-curcur40-panel-3in1-choc.csv) |
| **（または Cherry MX 版パネル）**<br>(`curcur40-panel-3in1-mx`) | **2層 PCB + PCBA**<br>(`Bottom Side` / `1.6 mm`) | 5枚<br>(PCBAは2枚〜) | [GERBER-curcur40-panel-3in1-mx.zip](../pcbs/panel/jlcpcb/production_files/GERBER-curcur40-panel-3in1-mx.zip) | [BOM-curcur40-panel-3in1-mx.csv](../pcbs/panel/jlcpcb/production_files/BOM-curcur40-panel-3in1-mx.csv) | [CPL-curcur40-panel-3in1-mx.csv](../pcbs/panel/jlcpcb/production_files/CPL-curcur40-panel-3in1-mx.csv) |
| **★② 左トッププレート**<br>(`plate-top-left`) | **PCB のみ**<br>(`1.6 mm`) | 5枚 | [GERBER-plate-top-left.zip](../plates/pcb/jlcpcb/production_files/GERBER-plate-top-left.zip) | 不要 | 不要 |
| **★③ 右トッププレート**<br>(`plate-top-right`) | **PCB のみ**<br>(`1.6 mm`) | 5枚 | [GERBER-plate-top-right.zip](../plates/pcb/jlcpcb/production_files/GERBER-plate-top-right.zip) | 不要 | 不要 |

### 実発注画面でのオプション指定と注意点
1. **★① 3-in-1 統合パネル (`GERBER-curcur40-panel-3in1-{choc,mx}.zip`)**:
   - **Base Material / Layers / PCB Thickness**: `FR-4` / **`2`** / **`1.6mm`**（Via-in-Pad ゼロのため **Via Covering は標準 `Tented` のままで追加費用不要**）
   - **Different Design / Delivery Format**: **`Different Design: 3`** / **`Single PCB`**
   - **Surface Finish**: 手ハンダ箇所にはんだが乗りやすい **`LeadFree HASL`** または **`HASL(with lead)`** 推奨
   - **PCBA Type / Assembly Side**: **`Standard`** / **`Bottom Side`**（`SK6812MINI-E` と `TYPE-C-31-M-13C` が `Standard Only` 指定のため）
   - **Edge Rails/Fiducials**: **`Added by Customer`**（パネル内に 5.00 mm 外周レール・フィデューシャル・ツール穴組込済）
   - **意図的に未実装（空パッド）で正常な箇所**: 手ハンダ対象の **ホットスワップソケット 40箇所（`SW1..18, EXSW1..3, rSW2..18, rEXSW1..2`）** および `pU1`（`PMW3360` 16ピン）、銅箔直結済みの `pJP1`、水晶負荷容量 **`C1 / C2 / rC1 / rC2`**（RP2040 発振余裕確保のため DNP）、ならびに `J4 / rJ4 / pR4 / pC5` は空のままで正常です。
   - **`Baking Required`（`SK6812MINI-E` 乾燥工程）**: カート追加時の確認ダイアログで **`Confirm`** を押し、審査後に届く追加決済（約 `7.94 USD`）を `Order History` から完了してください。
2. **★②・③ 左右トッププレート (`GERBER-plate-top-left.zip` / `right.zip`)**:
   - **Layers / Thickness**: `2` / **`1.6mm`**、`PCB Assembly` は **OFF**、`Mark on PCB` は **`Remove Mark`** 推奨。

---

## 1-3. JLC3DP 発注ガイド（3Dプリント造形：3種）

JLC3DP（[https://jlc3dp.com/](https://jlc3dp.com/)）にて、以下の STEP ファイルをアップロードして発注します。

| 区分 | 対象パーツ | 数量 | アップロードファイル | 推奨 3D Technology / Material / 設定 |
| :---: | :--- | :---: | :--- | :--- |
| 必須① | **左手ボトムケース** | **1個** | Choc版: [left-choc.step](../cases/left-choc.step)<br>MX版: [left-mx.step](../cases/left-mx.step) | **白無塗装**: `SLS(Nylon)` → **`3301PA Nylon`** (`White` / `Thread: No`)<br>**黒・グレー系**: `MJF(Nylon)` → **`PA12-HP Nylon`** (`Black` or `Natural Gray`) |
| 必須② | **右手ボトムケース** | **1個** | 25mm標準: [right-choc-25mm.step](../cases/right-choc-25mm.step) / [right-mx-25mm.step](../cases/right-mx-25mm.step)<br>19mm西寄り専用: [right-choc-19mm.step](../cases/right-choc-19mm.step) / [right-mx-19mm.step](../cases/right-mx-19mm.step) | 同上（インサート熱圧入のため熱可塑性ナイロン必須・**SLAレジン不可**） |
| 必須③ | **トラックボールカップ** | **1個** | 25mm標準: [trackball-cup-25mm.step](../cases/trackball-cup-25mm.step)<br>19mm西寄り専用: [trackball-cup-19mm.step](../cases/trackball-cup-19mm.step) | **靭性重視**: `MJF(Nylon)` (`PA12-HP`) または `SLS(Nylon)` (`3301PA`)<br>**滑らかさ・低価格**: `SLA(Resin)` → `Imagine Black` (**`Surface Finish: No`** 必須) |

> 19 mm 球を使う場合は、メイン基板・トッププレート・左手ケースは 25 mm 版と完全共用のまま、右手ケースとカップのみ `*-19mm.step` を造形してください（センサーごと西へ `3.0 mm` 寄り、25 mm 球と同じ親指距離・正対光学距離 `2.40 mm` を維持します）。`trackball-cup*.step` の爪先端面取りで自動チェッカーの `< 0.8mm` 警告が出る場合がありますが、構造壁厚はすべて基準以上確保されているためリスク承諾（`Accept` / `Proceed`）で進めて問題ありません。

---

## 1-4. 市販購入パーツ一覧（BOM・型番・購入先リンク）

| 品名・推奨規格 | 必要数 | 仕様・選定の注意点 | 主な購入先リンク |
| :--- | :---: | :--- | :--- |
| **真鍮ヒートセットインサート**<br>(`M2 × L3.0 × OD3.0mm` 推奨 / `OD3.2mm` 可) | **16個** | 左ケース 6 ＋ 右ケース 10（`R1..R6` 6 ＋ `TB1..TB4` 4）。下穴 `⌀2.85 mm` 適合（⚠️ `OD 3.5 mm` はボス割れの原因となるため不可）。 | Amazon / AliExpress / モノタロウ |
| **統一 `M2 × 6.0 mm` 精密なべ小ねじ**<br>（頭径 `⌀3.5 mm` 推奨） | **16本** | 全 16箇所すべて同一サイズ。JIS M2 なべ小ねじ（頭径 `⌀3.5 mm`、最大 `≤ ⌀3.8 mm`）。 | モノタロウ / Amazon / 秋月電子 / 遊舎工房 |
| **Kailh ホットスワップソケット** | **40個** | **Choc V2 版**: Kailh Choc V1/V2 用 **`CPG135001S30`**<br>**Cherry MX 版**: Kailh MX 用 **`CPG151101S11`**<br>（左 21個 ＋ 右 19個、基板裏面へ手ハンダ） | 遊舎工房 / Talp Keyboard / AliExpress |
| **キースイッチ** | **40個** | **Choc V2 版**: Kailh Choc V2（`CPG1353`）<br>**Cherry MX 版**: Cherry MX 互換スイッチ（3ピン / 5ピン両対応） | 遊舎工房 / Talp Keyboard / AliExpress |
| **1u キーキャップ** | **40個** | MX 十字ステム対応の 1u キャップ（Choc V2 版はロープロファイル 1u、外寸 `18.5 × 18.5 mm` 以下）。 | 遊舎工房 / Booth / AliExpress |
| **トラックボール球**<br>（25 mm 標準 / 19 mm 専用） | **1個** | **25 mm 標準**: エレコム **`M-B25SV`**（シルバー艶あり、実機検証済）または Perixx **`PERIPRO-303`**（25 mm 各色）。<br>**19 mm 西寄り専用**: 市販 `⌀19 mm` トラックボール球（`right-*-19mm.step` ＋ `trackball-cup-19mm.step` 使用時）。 | [エレコム公式 `M-B25SV`](https://www.elecom.co.jp/products/M-B25SV.html) / Amazon |
| **`⌀2.0 mm` セラミック支持球** | **3個** | `ZrO2` または `Si3N4` G5 等級 `⌀2.00 mm` 精密球。カップ内壁 3箇所へ落とし込み＋背面広口穴から極少量固定。 | Amazon / モノタロウ / AliExpress |
| **光学センサー ＋ 純正レンズセット** | **1組** | PixArt **`PMW3360DM-T2QU`** ＋ **`LM19-LSI`** レンズ（[PixArt 製品ページ](https://www.pixart.com/products-detail/10/PMW3360DM-T2QU)）。 | AliExpress / 遊舎工房 / Booth |
| **JST SH 1.0mm 6ピン両端ハーネス** | **1本** | 長さ **`100 mm`（最小）または `120 〜 150 mm`（組立余裕あり・推奨）**、`SHR-06V-S-B` ハウジング・**両端同方向フラット結線（`1-6` 結線）**（⚠️ `1-1` リバース品不可）。 | [スイッチサイエンス `#9142`](https://www.switch-science.com/products/9142?variant=42749692149958) |
| **左右間 3.5 mm TRRS ケーブル** | **1本** | 3.5 mm 4極 TRRS オーディオケーブル（15〜30 cm 程度、L字／ストレート好みで選択可。ジャック仕様上 3極 TRS ケーブルもそのまま使用可能）。 | Amazon / 遊舎工房 |
| **PC接続用 USB Type-C ケーブル** | **1本** | データ通信対応ケーブル（左右どちらの北面ポートへも接続可）。 | Amazon / 家電量販店 |
| **貼り付け式ゴム足 / （任意）後付けチルトスタンド** | **適宜** | フラット密閉底面のため、お好みのゴム足や市販の折りたたみミニスタンドを自由に貼り付けて調整できます。 | Amazon / ホームセンター |

---

# Step 2: 組み立て・はんだ付け・ファームウェア書き込み手順

## 2-1. 必要な工具
- **温度調節付きはんだごて（細軸推奨）**: 真鍮インサート熱圧入（`220 〜 250 °C`）および `PMW3360` 16ピン手ハンダ（`320 〜 350 °C`）。右ケース下段 `TB1`〜`TB4` ボスは深さ `17.6 mm` のため、先端から `18 mm` まで `⌀6.0 mm` 以下の細軸こて先推奨。
- **単体の精密プラスドライバー (`#0` / `#00`)**: 全 16箇所の `M2 × 6.0 mm` ネジ用（先端から `20 mm` まで軸径 Choc V2 版 `⌀4.5 mm` 以下、Cherry MX 版は隣接スイッチフランジとの干渉回避のため `⌀4.0 mm` 以下推奨）。
- **はんだ・フラッシュニッパー・ピンセット・カプトンテープ**

## 2-2. Phase 1: ファームウェアのビルドと書き込み

[`kbd_firmware/`](../kbd_firmware/) にてビルドします：
```sh
cd kbd_firmware
make git-submodule

# Vial 対応ファームウェア（推奨）
kb=curcur40 make vial-qmk-init
kb=curcur40 kr=rev1 km=vial make vial-qmk-compile
# -> keyboards/curcur40/vial-kb/vial-qmk/.build/curcur40_rev1_vial.uf2
```

1. **初回書き込み（基板単体時）**: 基板裏面（`B.Cu`）の **`BOOT` ボタン（`SMDSW1` / `rSMDSW1`）を押したまま** USB-C（`J1` / `rJ1`）を PC へ接続し、マウントされた **`RPI-RP2`** ドライブへ同じ `.uf2` を左右両方へコピーします。
2. **組み立て後の更新（解体不要）**: USB を抜いた状態で、**左手は左上端キー `SW18`（`[0, 1]`）、右手は右上端キー `rSW18`（`[4, 1]`）を押したまま USB 接続**（Bootmagic）、またはキーマップ上の `QK_BOOT` でいつでも `RPI-RP2` に入れます。

## 2-3. Phase 2: 真鍮ヒートセットインサートの熱圧入（計 16箇所）

はんだごてを **`220 〜 250 °C`** に設定し、`⌀2.85 mm` 下穴（左ケース `L1`〜`L6` 6箇所、右ケース `R1`〜`R6` 6箇所 ＋ `TB1`〜`TB4` 4箇所＝計 16箇所）へ真鍮インサートをボス天面とツライチに熱圧入します。

## 2-4. Phase 3: 手ハンダ（ホットスワップソケット 40個 ＆ `PMW3360` 1個）＋ カップ準備

![センサーサブ基板のPMW3360実装手順](./assets/pmw3360_board_assembly.svg)

1. 左右メイン基板の**裏面（`B.Cu`）**のシルク枠に合わせ、ホットスワップソケット計 40個（左 21個・右 19個）の樹脂ボスを穴へ嵌めて両端パッドをはんだ付けします（中央のスイッチステム穴を塞がない向きを確認）。
2. センサーサブ基板の**裏面（`B.Cu`）**から `PMW3360DM-T2QU`（`U1`）を差し込み（1番ピン＝四角ランド）、**表面（`F.Cu`）**で 16ピンをはんだ付けした後、レンズと干渉しないようピン先端を短く切り揃えます。
3. センサー窓の保護テープを剥がし、**表面（`F.Cu`）**から `LM19-LSI` レンズの 4本の脚を角穴へ通して奥まで差し込みます。**裏面の `PMW3360` 下面から長く突き出る 2本の丸位置決めピン先端は、フラッシュニッパーで約 `2.0 mm`（`PMW3360` 底面付近まで）カット**します（ケース高 `23.0 mm` 化のため）。
4. **カップ単体の状態で**、`trackball-cup` 内壁 3箇所のすり鉢ポケットへ `⌀2.0 mm` セラミック球を 1個ずつ落とし込みます（圧入不要）。ボール（25 mm または 19 mm）を上から載せて 3点を均等に押し付けた状態で、カップ外側の背面穴（25 mm 版は `⌀3.24 mm` 広口ザグリ、19 mm 版は超浅 `⌀1.60 mm` 直貫通ポート・支持球背面まで `0.96 mm`）から 3点すべての底付きを目視確認し、爪楊枝の先で高粘度の**弾性接着剤（セメダイン スーパーX 等）**または **UV レジン**を支持球背面へ極少量点付けして固定します（液状瞬間接着剤は表側回り込みや白化によるレンズ曇りの原因となるため非推奨；完全乾燥させてからセンサー基板へ組み付けます）。

## 2-5. Phase 4: ケースへの統合締結（`M2 × 6.0 mm` ネジ統一）

1. **トッププレートとキースイッチの装着**: 左右トッププレートとメイン基板を合わせ、40個のキースイッチ（Choc V2 または Cherry MX：左21・右19）を差し込みます。
2. **右手トラックボール部の固定（`TB1`〜`TB4`）**: 先に TBセンサー基板の `J1` へ `120 〜 150 mm` JST SH 6P 同方向ケーブルの片端を挿してから、センサー基板と `trackball-cup` を右ケース下段ボス（`Z = -17.60 mm`）に載せ、上から **`M2 × 6.0 mm` ネジ 4本** で共締めします（19 mm 西寄り専用カップでは、東側 2箇所 `TB2` / `TB4` の上部に偏心トップベゼルが掛かるため、細軸 `#0` ドライバーを約 `5°` 傾けて締結します）。
3. **メイン基板＋プレートの着地とキー谷間 12箇所の固定（`L1`〜`L6`, `R1`〜`R6`）**:
   - 右手では JST SH ケーブルの反対端を右メイン基板裏面の `rJ3`（南向き開口）へ挿します。
   - 北側 USB-C と内側 TRRS の位置を合わせて水平にケースへ降ろし、プレートの `⌀4.40 mm` 逃げ穴から **`M2 × 6.0 mm` ネジ 12本**（左右各 6本）で締結します。
4. **仕上げ**: 40個の 1u キーキャップ（Choc V2 用ロープロファイルまたは Cherry MX 用）・トラックボール球（25 mm または 19 mm）・底面ゴム足（お好みで後付けスタンド）を装着して完成です。

## 2-6. Phase 5: 動作確認・キーマップ設定（Vial / VIA）

1. **接続**: 先に内側の左右間 TRRS ポート（`J2` ⇔ `rJ2`）を 4極 TRRS ケーブルで繋いでから、左手または右手の北側 USB-C ポート（`J1` / `rJ1`、**左右どちらでもマスター動作可**）を PC へ接続します（⚠️ 通電中に TRRS ケーブルを抜き差ししないでください）。
2. **確認**: [Vial Web (https://vial.rocks/)](https://vial.rocks/) 等で全 40キー、全 40灯 RGB LED、およびトラックボールのカーソル移動／オートマウスレイヤー（`Layer 1`）／2D 慣性スクロール（`SCRL_MO` / `SCRL_TG` / `SCRL_SL` / `TD(0)`）を確認します。
