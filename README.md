# Shomei 仕様

Shomei は、Lean 4 の厳密なサブセットを高速に検査するツールチェーンである（A faster, subset of Lean 4 toolchain）。
Lean 4 のソースを受け取り、宣言をエラボレートし、同梱した kernel（AITP）で検査する。
対応していない機能に当たった宣言は、Lean 4 互換の完全な処理系（Leap）に任せ、その結果も AITP で検査してから取り込む。

この文書群は、2026-12-20 と 12-21 の対話で決めた内容と、そこから導いた設計案をまとめたものである。
実装はまだ無い。

## 全体の流れ

```text
依存ライブラリ（Lean を正とする）            プロジェクトのソース
        │ ホスト（Leap）がビルドして書き出す          │
        ▼                                            ▼
   環境パック ───────────────▶ Shomei：パース → 脱糖 → エラボレート
  （宣言と補助情報）                                  │          │ 未対応、失敗
                                                     ▼          ▼
                                            AITP（同梱 kernel）◀─ ホストへフォールバック
                                                     │
                                                     ▼
                                  検査済みの環境、NDJSON と susz の書き出し
```

## 文書の構成

| ディレクトリ | 内容 |
|---|---|
| [overview/](overview/) | 目的、範囲、決定の記録、未決事項、用語 |
| [language/](language/) | 受理する言語の範囲。サブセットの保証、構文拡張、宣言、エラボレーション、タクティク、カタログ |
| [architecture/](architecture/) | 処理の流れ、信頼境界と kernel、環境の取り込み、フォールバック、ライブラリへのパッチ、内部表現 |
| [toolchain/](toolchain/) | 検査 CLI、ビルドとキャッシュ、サーバ API、LSP、診断 |
| [quality/](quality/) | 適合性の測り方、対象コーパス、性能目標 |
| [roadmap/](roadmap/) | マイルストーン |
| [research/](research/) | 仕様の根拠にした調査（スクリプトと結果） |

初めて読むときは、次の順に読むと依存する概念が先に出てくる。

1. [overview/vision.md](overview/vision.md)
2. [overview/decisions.md](overview/decisions.md)
3. [language/subset-guarantee.md](language/subset-guarantee.md)
4. [architecture/fallback.md](architecture/fallback.md)
5. 残りは関心のある分野から

## 記述の状態

各文書の冒頭に、その文書の記述がどの状態にあるかを書く。

- **決定**：対話で利用者が決めた事項。[overview/decisions.md](overview/decisions.md) の番号（D1 など）で参照する。
- **提案**：決定から導いた設計案。利用者の確認をまだ受けていない。
- **未決**：[overview/open-questions.md](overview/open-questions.md) に積んである事項。

提案を決定に上げるとき、あるいは決定を変えるときは、先に決定の記録を更新する。

## 参考資料

- 以前の MoonBit 実装と調査は `~/wgkz/archive-Shomei/` にある。この仕様はそれを引き継がず、参考資料として扱う（D1）。
- Leap の実測と Lean 実装群の性能調査は `~/wgkz/archive-Shomei/docs/research/lean-perf/` にある。
- Leap の Rust 実装（`~/wgkz/leap/`、Apache-2.0）は、Shomei の器を一から書く一方で、単一化や型クラス解決などの互換規則の参照実装（ライセンスに従った部分的な移植を含む）として使う（D28）。
- この仕様のために行った字句調査は [research/corpus-survey/](research/corpus-survey/) にある。
