# InarinLab

一枚絵から動くキャラクターを作る過程で、何を試し、何が崩れ、どの条件で改善したかを記録しています。2Dモデルと3Dモデルを別々に追い、投影、遮蔽、形状の計測で両方の結果を照合します。

**[公開サイト](https://inarin-lab.ripplinglake32.chatgpt.site)**　[AI向けの読み方](llms.txt)　[公開版の分割索引](https://inarin-lab.ripplinglake32.chatgpt.site/ai.html)　[利用条件](RIGHTS.md)

研究成果・独自の制作手順・測定データは [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.ja) で利用できます。キャラクターの創作的な表現、画像・映像・モデル等の素材、ソースコード、第三者の資料は対象外です。[適用範囲と権利表記](RIGHTS.md)をご覧ください。

**[まず見る　4部門の成果](docs/results/README.md)**　[ツツジ（3D・VRM）](docs/results/tsutsuji/README.md)　[メイメイ（全身の高可動2D）](docs/results/meimei/README.md)　[アリサエマ（上半身の高可動2D）](docs/results/arisaema/README.md)　[Live2D風エンジン](docs/results/engine/README.md)

**[研究索引](INDEX.md)**　[未解決課題](docs/ISSUES.md)　[次の実験](docs/ROADMAP.md)　[資料の範囲と欠落](docs/INVENTORY.md)

**[メイメイとアリサエマの制作記録](docs/live2d/cases/README.md)**　横顔を描き直した[メイメイ](docs/live2d/cases/meimei.md#mei-04)と、頭骨から髪を組み直した[アリサエマ](docs/live2d/cases/arisaema.md#ari-13)。同じ症状で何を試し、どこまで改善できたかを、版ごとの測定値と人の所見で比較できます。

| 作業 | 最初に読む資料 | 試験から得た判断 |
|---|---|---|
| 分割PSDを作る | [素材の作り方](docs/live2d/psd/README.md)・[実例](docs/live2d/evaluation/CASES.md) | マルベリのH3では、見えている部分を保てても、髪を外すと下地に欠損があった。 |
| 顔を回す | [描画器の変遷](docs/live2d/engine/README.md)・[E10の条件別結果](docs/common/experiments/X-E10-DEPTH.md) | カンナの9方向キーは、既知点と伏せた点で結果が変わる。斜めの資料を全て外すときには固有奥行きが逆効果になった。 |
| 髪の動きを直す | [アリサエマA72](docs/live2d/experiments/L2-A72.md)・[シラモS24](docs/live2d/experiments/L2-S24.md) | 頭骨の比較基準を固定し、毛束の実長と投影後の長さを別々に追う。 |
| VRMの顔と衣装を直す | [3D・VRM](docs/3d/README.md)・[ツツジ96](docs/3d/experiments/TSU-96.md) | 通常のVRMで持ち出せる補正と、描画側で視点が必要な試作を区別する。 |
| 3Dを2Dへ使う | [共通技術](docs/common/README.md)・[投影と画像の比較](docs/common/2d-3d-conversion/engine.md) | 奥の目の投影幅が縮む量と、鼻やまぶたで隠れる量を分けて測る。 |

## 研究を引き継ぐ

1. [運用ルール](AGENTS.md)と[総合索引](INDEX.md)から対象の版を開き、関連研究と[以前の不採用理由](archive/README.md)を読む。
2. [制作手引き](docs/MANUALS.md)で対象の規格を決める。[定期技術調査](docs/research/INDEX.md)は外部情報を探す入口。
3. 試験条件と対象版を固定し、よくなった点と悪化した点を同時に記録する。[台帳の編集・検査](data/README.md)を使ってJSONとMarkdownを更新する。

実装の参照先は [udonarium_lily の固定版](https://github.com/inarin14311431/udonarium_lily/tree/e3762f43dfb95cbdaf829377ad7fcc96a375334d) です。[公開2Dラボ](https://udonarium-lily-gl5.pages.dev/lab/)とローカル研究版には収録範囲の違いがあります。独自の .p2d 形式やブラウザでの動作から、Cubismでの互換性は判定できません。

既存資料も元の場所で読めます。[ツツジ制作手順と完成動画](VRM_TSUTSUJI_AI_MANUAL.md) ／ [アクト紹介の演出JSON](ACT_SHOWCASE_AI_MANUAL.md) ／ [変更履歴](CHANGELOG.md)

研究目的で原本名を記録しています。原画、PSD、モデルや動画の利用条件は資料ごとに確認してください。
