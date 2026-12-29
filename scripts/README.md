# `scripts/` — curcur40 公式生成・自動検証スクリプト集

本ディレクトリには、**curcur40** の 3D CAD モデル（STEP）、FR-4 トッププレート基板（`.kicad_pcb` / `.svg`）、JLCPCB 発注用製造データ（`GERBER` / `BOM` / `CPL`）、およびドキュメント用図版・プレビュー画像・3D 組み立て動画を再現可能に生成・検証する公式スクリプトを格納します。Kailh Choc V2（`choc`）と Cherry MX（`mx`）の両バリアントはスクリプトを複製せず **`--variant choc|mx|all`** で共通管理します。

---

## 1. 運用ルールと出力先ディレクトリ

1. **恒久スクリプトのみを管理**: 1回限りの調査スクリプトや一時レポート（`.rpt`, `.net`, `.bak`, `.kicad_prl`）は残さず、DRC 検証や一時プロットには `tempfile.TemporaryDirectory` を使用します。
2. **環境非依存の相対パス**: フルパスをハードコードせず、`WORKSPACE = Path(__file__).resolve().parent.parent` を起点に解決します。
3. **STEP 一本化（STL・`-desk.step` 非出力）**: 3Dプリント発注および CAD 検証はすべて高精度な `.step` に統一し、重複する `.stl` や旧 `*-desk.step` は出力しません（ケース・フルアセンブリは最初から底面 `Z = 0.0000 mm` で出力）。
4. **主な出力先**:
   - ケース・カップ単体モデル: [`cases/`](../cases/)（`left-choc.step`, `right-choc-25mm.step`, `right-choc-19mm.step`, `left-mx.step`, `right-mx-25mm.step`, `right-mx-19mm.step`, `trackball-cup-25mm.step`, `trackball-cup-19mm.step`）
   - 検証・レンダリング用アセンブリ: [`cases/assemblies/`](../cases/assemblies/)（`assembly-full-choc-25mm.step`, `assembly-full-choc-19mm.step`, `assembly-full-mx-25mm.step`, `assembly-full-mx-19mm.step`, `pmw3360-lens-pcb-assembly.step`, `trackball-cup-25mm-with-ball.step`, `trackball-cup-19mm-with-ball.step`）
   - トッププレート・SVG: [`plates/pcb/`](../plates/pcb/), [`plates/svg/`](../plates/svg/)
   - JLCPCB 発注データ: [`pcbs/panel/jlcpcb/production_files/`](../pcbs/panel/jlcpcb/production_files/)（`*-choc.*` / `*-mx.*`；単体基板用は `pcbs/{left,right,pmw3360}/jlcpcb/production_files/`、プレート用は `plates/pcb/jlcpcb/production_files/`）
   - 図版・プレビュー画像・動画: [`docs/assets/`](../docs/assets/)

---

## 2. スクリプト一覧と担当仕様書の対応

### ① 3D CAD 生成・検証スクリプト（`cadgen==0.7.26` / Python 3.13 環境）

実行コマンドプレフィックス（PowerShell）:
```powershell
& "$env:USERPROFILE\.local\bin\uvx.exe" --no-config --managed-python --python 3.13 --from "cadgen==0.7.26" python <script.py> [--variant choc|mx|all]
```

| スクリプト | 対応仕様書 | 役割・出力ファイル |
| :--- | :--- | :--- |
| **[`generate_cases.py`](./generate_cases.py)** | [`case_spec.md`](../docs/case_spec.md) | 左右の密閉ボトムケース（`left-{choc,mx}.step`, `right-{choc,mx}-{25,19}mm.step`：底面 `Z = 0.0000 mm` 水平接地）を生成し、JLC3DP 造形基準・極小隙間・薄肉チェックを実行（`--variant choc\|mx\|all --ball 25\|19\|all`）。 |
| **[`generate_trackball_cup.py`](./generate_trackball_cup.py)** | [`trackball_spec.md`](../docs/trackball_spec.md) | 25 mm 標準 / 19 mm 西寄り専用トラックボールカップ（`trackball-cup-{25,19}mm.step`）および球＋支持球 3個＋光学基準面付きアセンブリ（`trackball-cup-{25,19}mm-with-ball.step`）を生成し、干渉・薄肉チェックを実行（`--ball 25\|19\|all`）。 |
| **[`generate_sensor_assemblies.py`](./generate_sensor_assemblies.py)** | [`trackball_spec.md`](../docs/trackball_spec.md) | PMW3360 + LM19-LSI + サブ基板の光学基準アセンブリ（`pmw3360-lens-pcb-assembly.step`, `Lens_Optical_Ref_Point` 収録）を生成し、規定光学距離 `2.4000 mm` と非接触を検証します。 |
| **[`generate_full_assembly.py`](./generate_full_assembly.py)** | [`case_spec.md`](../docs/case_spec.md) | KiCad 10.0 から全3基板＋実 3D 部品モデルを直接 STEP 出力・同期し、フルアセンブリ（`assembly-full-{choc,mx}-{25,19}mm.step`：底面 `Z = 0.0000 mm`）を生成して干渉ゼロ・最小クリアランス・全体 6-DOF 拘束を一括検証（`--variant choc\|mx\|all --ball 25\|19\|all`）。 |
| **[`generate_carrying_box.py`](./generate_carrying_box.py)** | [`carrying_box_spec.md`](../docs/carrying_box_spec.md) | （レガシー v2 資産）収納ボックス・スナップフタ生成スクリプト。 |

### ② KiCad 基板・プレート・JLCPCB 出力スクリプト（KiCad 10.0 Python 環境）

実行コマンドプレフィックス（PowerShell）:
```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" <script.py> [--variant choc|mx|all]
```

| スクリプト | 対応仕様書 | 役割・出力ファイル |
| :--- | :--- | :--- |
| **[`generate_plates.py`](./generate_plates.py)** | [`case_spec.md`](../docs/case_spec.md) | 左右 FR-4 トッププレート（`plate-top-left.kicad_pcb`, `plate-top-right.kicad_pcb`：`choc` / `mx` 完全共通）およびレーザーカット用 SVG を生成し、DRC 違反 0件を検証します。 |
| **[`export_jlcpcb.py`](./export_jlcpcb.py)** | [`pcb_spec.md`](../docs/pcb_spec.md) | 3-in-1 統合パネル（`curcur40-panel-3in1-{choc,mx}`）の自動合成、全基板・パネルの Gerber ZIP / BOM CSV / CPL CSV、およびトッププレート Gerber ZIP を出力し、JLCPCB プリフライト＋SI 検証を一括実行（`--variant choc\|mx\|all`；変更時は続けて必ず `generate_full_assembly.py` も実行）。 |

### ③ 図版・プレビュー画像・動画レンダリングスクリプト

| スクリプト | 役割・出力アセット |
| :--- | :--- |
| **[`generate_spec_diagrams.py`](./generate_spec_diagrams.py)** | スタックアップ断面図、ファスナ配置図、トラックボールカップ詳細図面、工具クリアランスガイド等の解説図版 PNG を生成（`--with matplotlib --with pillow` を付与して実行）。 |
| **[`render_previews.py`](./render_previews.py)** | フルアセンブリ、全3基板、左右トッププレート、トラックボールカップの 3D プレビュー画像を `docs/assets/` へ一括レンダリング。 |
| **[`render_assembly_video.py`](./render_assembly_video.py)** | curcur40 v3 用の 1080p 60fps PBR 3D 組み立てアニメーション動画（`assembly_animation.mp4`）およびインライン用 WebP（`assembly_animation.webp`）を生成（`--variant choc\|mx --ball 25\|19` 対応、`--with pyvista --with imageio-ffmpeg --with pillow`）。 |

---

## 3. 自動検証・合格基準の定義（Validation Criteria）

### 3.1 PCB DRC / ERC ＆ JLCPCB プリフライト基準 (`export_jlcpcb.py`)
- **DRC (`kicad-cli pcb drc --schematic-parity`)**: 全3基板・3-in-1 パネル・左右トッププレートすべて **違反 0件・未配線 0件・回路図不一致 0件**。
- **ERC (`kicad-cli sch erc`)**: `curcur40-pmw3360` は **エラー 0件・警告 0件**。左右メイン基板は **エラー 0件・警告 1件**（左右判定ピン `GPIO21` と `+3V3` / `GNDR` 直結による意図的な `pin_to_pin` 警告のみ）。
- **製造制約チェック**:
  - 外形サイズ: 単体基板 `≥ 20 × 20 mm`、パネル `70 × 70 〜 250 × 250 mm` 以内（実測 `131.05 × 210.07 mm`、マウスバイト穴端から銅箔まで `≥ 0.48 mm`）。
  - 最小配線幅 `≥ 0.127 mm`（実基板 `≥ 0.150 mm`）、最小ビア `≥ 0.45 / 0.30 mm`、アニュラリング `≥ 0.075 mm`、Via-in-Pad ゼロ。
  - PTH ドリル `0.20 〜 6.30 mm`、NPTH ドリル `≥ 0.50 mm`、固定穴周囲の銅箔キープアウト確保。
  - Gerber 全 9レイヤー（2層基板: `F.Cu / B.Cu`＋マスク/シルク/ペースト/外形；4層構成時は `In1.Cu / In2.Cu` を含む全 11レイヤー）＋ドリル同梱、BOM / CPL Designator 完全一致、有効 LCSC 番号、THT / DNP 除外、および **全非 DNP 部品の有効な `.step` 3D モデル存在確認**（固定除外は銅箔ブリッジ `JP1` と光学側配置 `PMW3360 U1` の 2点のみ）。
- **配線・シグナルインテグリティ（SI）自動検証 (`verify_pcb_routing_and_si`)**:
  - **両面 GND プレーン & ステッチビア**: `F.Cu` / `B.Cu` 両面 `GND` / `GNDR` 充填（4層構成時は `In2.Cu` 無分断 `GND` プレーンかつ信号線 `0.00 mm`）、`GND` / `GNDR` ステッチビア `≥ 50個`。
  - **USB 2.0 Full-Speed (`12 Mbps`)**: ホスト USB-C 〜 MCU 間の `D+` / `D-` 総配線長 `≤ 60.0 mm`、P/N スキュー `≤ 5.5 mm`、ビア `≤ 2個/線`。
  - **水晶発振 (`12 MHz XOSC`)**: `XIN` / `XOUT` 各配線長 `≤ 15.0 mm`・ビア `0個`、高速信号線（`QSPI_*`, `D+/D-`, `SPI`）との層間交差ゼロ・XY 銅箔端離隔 `≥ 2.00 mm`、および `C91749` 水晶使用時の外付け `27 pF` 負荷容量 `DNP` 確認。
  - **QSPI Flash (`62.5 MHz`)**: `/QSPI_*` 各配線長 `≤ 30.0 mm`、ビア `≤ 2個/線`。
  - **センサー・分割通信バス**: `SPI1` (`/SCLK`, `/MOSI`, `/MISO`, `/NCS`) 各線 `≤ 45.0 mm`・ビア `≤ 2個`；左右分割 TRRS (`J2` / `rJ2`: `PJ-399B-6A`) 直結 `115.2 kbps` 半二重シリアル確認。
  - **電源幹線幅・IC パスコン直近配置**: 電源幹線（`VBUS`, `+5V`, `Net-(D1-K)`）の最大配線幅 `≥ 0.35 mm`（実基板 `0.40 mm` へ安全拡幅）、全 IC 電源ピンから同一電源ネットの実装済みパスコンパッドまで `≤ 5.0 mm`（`v3` 左右メイン基板ともに緩和 `0` 件）。

### 3.2 JLC3DP / JLCCNC 造形ガイドライン＆薄肉検証基準
- **基本造形要件**: 1ファイル 1モデル（水密多様体単一ソリッド）、造形サイズ `5 × 5 × 5 〜 350 × 276 × 360 mm` 以内、最下面 `Z = 0.0000 mm` 水平接地、全凹円筒穴径 `≥ ⌀1.50 mm` かつ穴深さ比 `h/Φ ≤ 3.0`。
- **非隣接面ペア肉厚検証と確定除外箇所**:
  - `left-{choc,mx}.step`, `right-{choc,mx}-{25,19}mm.step`: 壁厚 `1.50 mm` に対する上端外周 `R = 0.95 mm` フィレット残りの水平リム幅（`0.550 mm`）およびコーナー斜め距離のみを確定除外とし、その他 `< 0.80 mm` 違反 **0件**。
  - `trackball-cup-{25,19}mm.step`: ボール保持爪 3箇所の上端面取りエッジ（`0.700 mm`）のみを確定除外とし、その他 `< 0.80 mm` 違反 **0件**（支持球ポケットは自動求心すり鉢＋背面貫通構造により極薄リップゼロ）。

### 3.3 3D 干渉ゼロ・最小クリアランス・6-DOF 機械拘束検証 (`generate_full_assembly.py`)
- **干渉体積ゼロ**: KiCad 実 3D 部品モデル・嵌合 JST `SHR-06V-S-B` ハウジング・ネジ・インサート・40キー（Choc V2 または Cherry MX）スイッチ＆キーキャップを含む全ソリッド間で `overlap_volume == 0.00000000 mm³`。
- **最小クリアランス・光学距離**: 全 SMD 部品 vs ケース `≥ 0.30 mm`（`choc`: `0.6625 mm`, `mx`: `0.3565 mm`）、カット済 `LM19-LSI` ピン vs ケース床 `≥ 0.40 mm`（実測 `1.000 mm`）、25 mm 球 vs カップ `0.45 mm`（19 mm 球も `0.45 mm`）、ボール最下面 vs `Lens_Optical_Ref_Point` 距離 **`2.4000 mm`**。
- **6-DOF 拘束**: 基板・カップがボス＆ネジで、トッププレートが 40個のスイッチ嵌合で `±X, ±Y, ±Z` すべて機械ロックされていること。
