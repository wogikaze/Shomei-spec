# 用語

この仕様で定めた用語を、五十音順に並べる。
定義の本文は、括弧内の文書にある。

- **インターフェース**：モジュールの成果物のうち、下流のエラボレーションの結果を左右しうる部分。定理の証明項は含まない。再実行の判定に使う。（[toolchain/build-and-cache.md](../toolchain/build-and-cache.md)）
- **エクスポータ**：ホストの上で実行する、Lean で書いた小さなプログラム。環境の補助情報を、Shomei が定める形式で書き出す。（[architecture/environment-import.md](../architecture/environment-import.md)）
- **過剰受理**：Shomei が自力で受理した宣言を、Lean が拒否すること。サブセットの保証の違反であり、リリースを止める不具合として扱う。（[language/subset-guarantee.md](../language/subset-guarantee.md)）
- **カタログ**：上流のライブラリが手続き的に定義している拡張と、それに対応する Shomei のネイティブ実装との対応表。載っている実装を builtin とも呼ぶ。（[language/catalog.md](../language/catalog.md)）
- **環境の不一致**：Shomei と Lean の両方が受理した宣言について、名前、型、値のどれかが違うこと。（[language/subset-guarantee.md](../language/subset-guarantee.md)）
- **環境パック**：依存ライブラリの宣言、補助情報、構文表をまとめ、読み込み処理なしで開けるようにしたファイル。（[architecture/environment-import.md](../architecture/environment-import.md)）
- **偽陰性**：Shomei がエラーとして失敗した宣言を、Lean が受理すること。保証の違反ではなく、指標として追う。（[language/subset-guarantee.md](../language/subset-guarantee.md)）
- **言明**：定理の型。証明の本体と区別して扱う。
- **再パース可能な表示**：項を、そのままソースとして投げ返せるように書いた文字列。Shomei が自分でパースし直して、元と同じ項に戻ることを確かめたものに印を付ける。（[toolchain/server-api.md](../toolchain/server-api.md)）
- **採用**：ホストが作った宣言を、AITP の検査を通したうえで、Shomei の環境に加えること。（[architecture/fallback.md](../architecture/fallback.md)）
- **指紋**：上流の定義の文面から計算したハッシュ。カタログの項目が、利用中のライブラリの定義に対応しているかを確かめるために使う。（[language/catalog.md](../language/catalog.md)）
- **証明状態**：証明の途中の状態。未解決のゴールの列と、そこまでの割り当てからなる。サーバでは変更不能な値として識別子で指す。（[toolchain/server-api.md](../toolchain/server-api.md)）
- **証明のスタブ化**：ホストに渡すソースの写しの中で、自力で通した定理の本体を、穴を表す項に置き換えること。（[architecture/fallback.md](../architecture/fallback.md)）
- **自力**：Shomei が、ホストの助けなしに、パースからエラボレーションまでを終えること。AITP の受理まで済んだ宣言を「自力で受理した」と言う。（[language/subset-guarantee.md](../language/subset-guarantee.md)）
- **自力率**：対象のうち、自力で受理した宣言の割合。宣言の数で数えるものと、ホストでの所要時間で重みを付けるものがある。（[quality/conformance.md](../quality/conformance.md)）
- **スナップショット**：ある時点の環境とスコープの状態。変更不能であり、識別子で指す。（[architecture/core-representation.md](../architecture/core-representation.md)）
- **走査**：ファイルから、import と構文を変えるコマンドだけを取り出す処理。（[architecture/pipeline.md](../architecture/pipeline.md)）
- **段**：フォールバックの単位。部分証明の段、証明本体の段、宣言の段、モジュールの段の 4 つがある。（[architecture/fallback.md](../architecture/fallback.md)）
- **パッチ**：ライブラリのソースのうち、Shomei の範囲に収まらない箇所を、環境を変えずに、範囲に収まる形に書き換えるもの。（[architecture/library-patches.md](../architecture/library-patches.md)）
- **フォールバック**：Shomei が処理できなかった宣言やモジュールをホストに任せ、結果を採用すること。（[architecture/fallback.md](../architecture/fallback.md)）
- **不透明な構文**：利用者が手続き的に定義した拡張のうち、カタログに無いもの。パースはできるが、意味を与えられない。使った宣言はフォールバックに回る。（[language/syntax-extension.md](../language/syntax-extension.md)）
- **部分証明**：証明の中に現れる証明の義務のうち、命題と局所文脈が確定していて、残りの証明から独立に処理できるもの。並列実行、再利用、フォールバックの単位にする。（[architecture/pipeline.md](../architecture/pipeline.md)）
- **補助情報**：エラボレータだけが使う、宣言以外の環境の情報。instance、`simp` 集合、簡約可能性などを指す。（[architecture/environment-import.md](../architecture/environment-import.md)）
- **ホスト**：Shomei の外側に置く、Lean 4 互換の完全な処理系。第一候補は Leap である。（[architecture/environment-import.md](../architecture/environment-import.md)）
- **ホストアダプタ**：ホストのコマンドを呼び出し、結果を共通の形式に直す薄い層。（[architecture/environment-import.md](../architecture/environment-import.md)）
- **未対応**：Shomei が、対応していない機能に当たったと判断して、宣言の処理を中断すること。エラーによる失敗と区別する。（[toolchain/diagnostics.md](../toolchain/diagnostics.md)）
- **モジュールの成果物**：1 つのモジュールを処理した結果を保存したもの。宣言、補助情報、構文表の差分、宣言ごとの記録を含む。（[toolchain/build-and-cache.md](../toolchain/build-and-cache.md)）
- **読み取り集合**：1 つの宣言のエラボレーションが、環境の何を読んだかの記録。フォールバック後の再検証と、編集後の再利用の判定に使う。（[architecture/pipeline.md](../architecture/pipeline.md)）
- **利用側のプロジェクト**：依存ライブラリを使って証明を書いているプロジェクト。タクティクなどを定義するライブラリと区別する。（[quality/corpora.md](../quality/corpora.md)）
