# 独自描画器と試験系列

[公開版の開発記録](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/docs/2D_FACE_STATUS_2026-12-24.md) ／ [旧ラボの設定](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/README.md) ／ [G・H・Eの系列順](SERIES.md) ／ [研究ID別](../experiments/README.md)

| 段階 | 何を変えたか | 次に見る箇所 |
|---|---|---|
| [E1](../experiments/L2-E01.md)〜[E7](../experiments/L2-E07.md) | 口・目差分、頭と首、メッシュ、角度別補正、視点別の鼻、瞳と前髪、連続口形 | 目鼻だけが横に滑るか、輪郭が滑るか。E2・E5は機能と履歴順による番号候補 |
| [E8](../experiments/L2-E08.md)〜[E10](../experiments/L2-E10.md) | KF1、耳の根元、境目、呼吸、頭部の奥行き、髪の節数 | 既知キーと中間角を分けて比較 |
| [E11](../experiments/L2-E11.md)〜[E17](../experiments/L2-E17.md) | 全身の遅れ、漫符、しぐさ、会話中の視線・表情保持、手振りと分割 | 手の構え、上げ始め、切替、収束を分けて撮影 |
| [E18](../experiments/L2-E18.md)〜[E25](../experiments/L2-E25.md) | 上腕の差分、肘の連続曲げ、前腕の短縮、袖の慣性、肩の揺れを減らす | 前腕は回転を優先。袖の遅れと肩のぐらつきを混同しない |
| [E26](../experiments/L2-E26.md)〜[E36](../experiments/L2-E36.md) | 背骨、円柱写像、視点別差分、複数角度、視線と呼吸、寸法と1°走査 | 基準点の誤差だけでなく襟・裾の速度と色の変化を追う |
| [E37](../experiments/L2-E37.md)〜[E46](../experiments/L2-E46.md) | 隣の形への変形量、毛先の追跡、粗い体メッシュ、混合幅と色、首と体の回り込み | E41・E45・E46を見送った理由を[旧判断](../../../archive/README.md)で確認 |
| [E47](../experiments/L2-E47.md)〜[E52](../experiments/L2-E52.md) | 髪の慣性、耳の上下、鼻・口の倍率、顎線と落ち影 | ラボの標準と組み込みの既定を分け、影が首の外に出ないかを見る |

## 頭部を回す

正面の共通三角分割に対し、両目・目尻・鼻・口角・顎先・耳の付け根・首の基点を同じIDで対応させる。正面、上下、左右、斜め4方向を囲むキーの間で補間する。動きの入力と画面座標を記録し、切り替わる角度の手前と先も確認する。

- Aは標準の頭部形状による奥行き。Bはキャラクターの9方向の形状キー。Cは固有奥行きから投影した位置に、投影と作画との差を角度別に補間して加える。[方式と代替動作の仕様](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/DEPTH.md)に従い、実際に使った方式を残す。Cに同じ補正を重ねない。
- 斜めを全て伏せたカンナではBよりCの誤差が大きかった。[誤差の内訳](../../common/experiments/X-E10-DEPTH.md)と[時間分布](../../common/experiments/X-E10-SCAN.md)をセットで読む。
- まつ毛、虹彩、瞳孔と反射は遠側の眼窩を共通に使う。口は開度と笑顔を同時に振り、上唇・歯・舌と口角の色まで確認。顎下は線の不透明度と首に投影する影を別設定で調整する。

## 長い毛束と関節

頭への追従量を根元で固定し、長さ方向を複数の節でつなぐ。[ライラ4節・7節](../experiments/L2-LYR-E10.md)では巻き髪の形の維持も見る。[公開実装](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/meimei-lab/source/shared/strand-dynamics.js)の数値試験は毛先の応答を測る。前髪と耳の境界が見た目にも自然かは別の試験になる。

[M56の肘](../experiments/L2-M56AB.md)は隣接部品の塗り重ね不足を連続メッシュで緩和。全身では肩、上腕、肘、手首を親子で動かし、拍ごとに肩が引かれないようにする。[M62](../experiments/L2-M62.md)で袖口、[M64](../experiments/L2-M64.md)から跳躍を扱う。
