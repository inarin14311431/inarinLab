# 分割制作の手順書を選ぶ

[登録手引きと原資料](../../MANUALS.md) ／ [実例](../evaluation/CASES.md)

| 版 | 取り入れた知見 | 限界・続き |
|---|---|---|
| 初期・作画指示キット | キー色、部位別クロップ、原画と位置・色を照合して合成 | カガチの顎のように原画の肌色が一致しても所有する層を誤る |
| v0.2〜0.6 | v0.7の改訂履歴にイズミ、マルベリ、マドカの事例 | 当時の各版の原本は未収集 |
| v0.7 | マコの独立試験報告を反映。人の確認と自己監査を分ける | 作業指示の固定版。修正後の再採点は未確認 |
| [v0.9](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/PSD_MANUAL.md) | v0.8由来の3種マスク、原画保持、G工程、毛束・開眼時の白線・9方向 | v0.8単体は未収集。実機合格と解釈しない |
| [v2](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/PSD_MANUAL_v2.md) | 回転用PSDの寸法計測と差分の管理 | ライラで段階間の色・形・速度が合わなかった |
| [v3](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/PSD_MANUAL_v3.md) | 体は正面1枚を先に試し、足りない部位だけ足す | 15°はこの試験の目安 |
| [v4](https://github.com/inarin14311431/udonarium_lily/blob/e3762f43dfb95cbdaf829377ad7fcc96a375334d/tools/puppet-lab/PSD_MANUAL_v4.md) | シュユの髪の裾と首元、E50〜52を補足 | 体の修正依頼は1回で通ったが、髪と首では往復が必要だった |

## 制作レビューの順序

1. [G1](../experiments/L2-G01.md)で基準の一枚を承認。髪色、瞳の差、装飾、体型、余白を記録。
2. [G2](../experiments/L2-G02.md)で座標、パーツID、遮蔽順、想定する最大変位を決める。
3. [G3](../experiments/L2-G03.md)で対象だけを描き、顔の裏、耳の裏、衣装の内側を単独で確認。
4. [G4](../experiments/L2-G04.md)で位置、向き、色、透過、描画順を基準画と比較。
5. [G5](../experiments/L2-G05.md)で非表示、強制変位、開閉や表情を自己監査。未検査は通過に含めない。
6. [G6](../experiments/L2-G06.md)で実際に出力したPSDを独立に再読込し、manifestとのずれを探す。
7. [G7](../experiments/L2-G07.md)で人が原画との比較と動きを見て判断。目標点、AI採点、人の所見は別欄に残す。

Gは工程、Hは素材試験、Eはエンジン試験。ライラのR、シュユのS、シラモのSも別系列なので、引用時は研究IDを使用する。
