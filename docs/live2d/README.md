# Live2D・高可動2Dモデル研究

最初に動きのどの段階で違和感が出るかを決めます。初期表示からある欠損はPSDを、静止画の中間角だけで出るずれは形状と対応点を、動かして止めた直後の揺れは物理と入力履歴を調べます。

[全研究ID](experiments/README.md) ／ [キャラクター別の変遷](characters/README.md) ／ [旧判断](../../archive/README.md) ／ [未解決課題](issues/README.md)

## 2人の制作を追う

[症状別の比較と測定条件](cases/README.md)から、次のキャラクターで試す手順を選べます。

- **[メイメイ](cases/meimei.md)**　横顔の作り直し、[明るい笑顔と母音](cases/meimei.md#mei-06)、[頭頂と分け目の連動](cases/meimei.md#mei-09)、[腕のつなぎ方](cases/meimei.md#mei-11)を経て手振りと跳躍へ。
- **[アリサエマ](cases/arisaema.md)**　[髪を外した頬の検査](cases/arisaema.md#ari-03)、[耳前の毛の独立](cases/arisaema.md#ari-11)、[頭骨を固定した再測定](cases/arisaema.md#ari-14)。改善がほかの角度にも及ぶかを追います。

## 工程から探す

| 入口 | 具体例 |
|---|---|
| [手順書の版を選ぶ](manuals/README.md) | マコ・マドカ・イズミの失敗、G1〜G7、シュユへの適用 |
| [PSDと塗り足し](psd/README.md) | カガチの顎と首、マルベリのフード、カンナの欠け、装飾の残像 |
| [独自描画器の実験](engine/README.md) | E1〜E52、角度別補間、手振り、体の回転、顎下の影 |
| [品質の切り分け](evaluation/README.md) | 保持率・MAE・IoU、遮蔽解除、三角形の反転、動画・実機 |
| [症状別の実例](evaluation/CASES.md) | 基準画と同じ合成でも、パーツを動かすと破綻する事例 |
| [3D参照を導入する](../common/2d-3d-conversion/engine.md) | VRMで頬と目を計測し、頭骨と後ろ髪の比較基準を固定する |

## 後続のラボで変わったこと

**メイメイ**　[M15](experiments/L2-M15.md)でVRMを参考に頬の幅を調整。[M24](experiments/L2-M24.md)から一方向の作画を先に固め、[M41](experiments/L2-M41.md)で5原稿をまたぐ毛束の対応点を修正した。[M54](experiments/L2-M54.md)はカメラ追従、[M55](experiments/L2-M55.md)以降は全身。肘の隙間を減らせても[M67の手](experiments/L2-M67.md)は人が掌と甲を区別しにくかった。

**シラモ**　[M系列からの移植](experiments/L2-S01.md)後、[S16](experiments/L2-S16.md)で共通の拘束を試した。[S20](experiments/L2-S20.md)で輪状の毛を原稿から減らし、[S24](experiments/L2-S24.md)で頷き時の伸縮を抑えた。[S25](experiments/L2-S25.md)以降は体形変化、衣装の切替、変化後の揺れを別々に扱った。

**アリサエマ**　[A03](experiments/L2-A03.md)の三面図から九面図へ進み、[A25](experiments/L2-A25.md)で耳を分離。[A35](experiments/L2-A35.md)で頭部を描き直し、[A43](experiments/L2-A43.md)で口角の着色を調整。[A54](experiments/L2-A54.md)から左右の長い前髪を独立させた。[A66](experiments/L2-A66.md)を比較用に残し、[A67](experiments/L2-A67.md)から3D頭骨への植毛を試験。[A72](experiments/L2-A72.md)が上半身を再開するときの基準。全身と蛇身の動作は別途必要。

[旧ラボと公開版の関係](experiments/L2-PUBLISH.md)も参照。人がメイメイとシラモを「95点」とした感想は総合的な印象で、G7の配点や画像の測定値とは別に扱う。
