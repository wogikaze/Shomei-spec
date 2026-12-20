# 宣言とコマンド

> 状態：実行系を持たないこと（D8）、メタコードを実行しないこと（D6）、コンパイラを信頼する公理に依存する証明の扱い（D21）、カタログに無い属性の扱い（D23）、メタ用の宣言を環境に含めないこと（D25）は決定。そのほかの個々のコマンドの扱いは提案。

## 対応の優先順位を決めた実測

コマンドの語彙は、行頭に現れるコマンド名を数えて調べた。
Mathlib 本体と利用側 12 プロジェクトの上位は次のとおりである（箇所数）。

| 順位 | Mathlib 本体 | 利用側 12 プロジェクト |
|---:|---|---|
| 1 | `theorem` 129,569 | `theorem` 68,458 |
| 2 | `lemma` 61,815 | `def` 23,429 |
| 3 | `variable` 44,983 | `import` 19,575 |
| 4 | `end` 31,597 | `open` 11,532 |
| 5 | `def` 31,268 | `lemma` 11,104 |
| 6 | `import` 31,144 | `end` 10,389 |
| 7 | `instance` 27,758 | `variable` 9,143 |
| 8 | `section` 26,252 | `section` 8,294 |
| 9 | `open` 15,123 | `namespace` 7,199 |
| 10 | `namespace` 14,247 | `instance` 3,811 |

全体の一覧は [research/corpus-survey/](../research/corpus-survey/) の `rank_commands.csv` にある。

## 宣言

次の宣言を自力で処理する対象とする。

| 宣言 | 補足 |
|---|---|
| `theorem`、`lemma`、`example` | `lemma` は上流のライブラリが定義するコマンドであり、カタログで供給する |
| `def`、`abbrev`、`instance` | 匿名の `instance` には、Lean と同じ規則で名前を付ける |
| `axiom`、`opaque` | |
| `inductive` | 添字つきの族、相互帰納、入れ子の帰納を含む |
| `structure`、`class` | 継承、既定値、`extends` による親の射影を含む |
| `mutual` ブロック | |
| `alias`、`export` | |
| `deriving` | ハンドラごとに対応する。未対応のハンドラは宣言単位でフォールバックする |

### 再帰

再帰的な定義は、Lean と同じ方式で kernel の項に落とす。
構造的再帰か、整礎再帰かの選び方も Lean に合わせる。
選び方が違うと、定義の値が変わり、S2 を満たせない。

- 構造的再帰。指定が無ければ、Lean は先にこれを試し、できなければ整礎再帰に回る
- `termination_by` と `decreasing_by` による整礎再帰。`decreasing_by` があるか、`termination_by` に構造的でない指定があれば、構造的再帰は試さない
- `termination_by structural` による、構造的再帰の指定
- 相互再帰と入れ子の再帰
- 整礎再帰で定義された関数は、指定が無ければ、展開されない定義として登録される。簡約可能性の属性を Lean に合わせないと、`rfl` や `decide` の成否が変わる
- `partial` と `unsafe` の定義は、証明に関わらないので後回しにし、当面はフォールバックに回す

### 自動で生成される宣言

宣言に伴って Lean が生成する補助宣言のうち、利用者が名前で参照できるものは、Shomei も同じ名前と型で生成する。

- 帰納型：再帰子、`casesOn`、`recOn`、`noConfusion`、`below`、`brecOn`、`sizeOf` とその補題、コンストラクタの単射性の定理
- 構造体：射影、親への射影
- 定義：等式補題、展開用の補題、関数ごとの帰納法の原理

Lean が参照されたときに初めて生成するものは、Shomei も同じタイミングで生成する。
先回りして生成すると、宣言の集合が Lean と食い違う。

Lean 4.36.0 では、等式補題（`f.eq_1` など）、展開用の補題、関数ごとの帰納法の原理は、参照されたときに生成される。
再帰子、`casesOn`、`noConfusion`、コンストラクタの単射性の定理、パターンマッチの補助定義は、宣言と同時に生成される。
整礎再帰で定義された関数の `f.eq_def` は例外で、定義と同時に生成される。
`example` や `#check` の中での参照で生成されたものは、環境に残らない。

## スコープを操作するコマンド

`namespace`、`section`、`end`、`open`、`open ... in`、`variable`、`universe`、`include`、`omit`、`attribute`、`set_option`、`local` と `scoped` の修飾を対象とする。

`variable` で宣言した変数のうち、どれを宣言の引数に含めるかの規則は Lean に合わせる。
この規則は定理の型を変えるので、S2 に直結する。

## オプション

`set_option` には、エラボレーションの結果を変えるものと、変えないものがある。
結果を変えるオプションを無視すると、Lean とは違う規則でエラボレートすることになり、S1 と S2 を保てない。

Mathlib 本体には `set_option` が 11,534 箇所あり、名前は 51 種類である。
利用側 12 プロジェクトでは 1,676 箇所、56 種類である（[research/corpus-survey/](../research/corpus-survey/) の `options.csv`）。

| 種類 | 例 | Mathlib 本体 | 利用側 | 扱い |
|---|---|---:|---:|---|
| エラボレーションの規則を、以前の版の挙動に戻すもの | `backward.isDefEq.respectTransparency`、`backward.defeqAttrib.useBackward` | 8,589 | 540 | 両方の挙動を実装する |
| 資源の上限 | `maxRecDepth`、`maxHeartbeats` | 1 | 713 | 受理する。Shomei の予算への反映は [elaboration.md](elaboration.md) |
| lint、文書、表示、警告 | `linter.*`、`doc.*`、`pp.*` | 2,860 | 340 | 受理して無視する |
| そのほか | `hygiene`、`quotPrecheck`、`autoImplicit`、`genSizeOfSpec`、`genInjectivity` | 84 | 83 | 結果を変えるものは、個別に実装する |

最も多いのは、1 つ目の種類である。
`backward.isDefEq.respectTransparency` だけで、Mathlib 本体の 1,380 ファイル（17%）に現れる。
このオプションは、暗黙の引数どうしの定義的等価性を調べるときに、定義を展開する範囲を広げるかどうかを切り替える。
`backward.defeqAttrib.useBackward` は、`dsimp` が使う補題の範囲を切り替える。
Shomei のエラボレータは、切り替えの両側を、Lean と同じ結果になるように実装する必要がある。

Shomei は、結果を変えるオプションのうち実装済みのものと、無視してよいオプションの一覧を持つ。
一覧に無いオプションが指定されたら、そのオプションが効いている範囲の宣言を、未対応として扱う。
効いている範囲の宣言だけがフォールバックに回り、環境への効果は変わらないので、モジュールの段に上げる必要はない。

## モジュールシステム

v4.36.0 の Mathlib は、全ファイルが `module` で始まる（8,221 ファイル中 8,221）。
利用側のプロジェクトでも 5,397 ファイル中 2,620 ファイルが使っている。
したがって、モジュールシステムへの対応は最初から必要である。

- `module`、`public import`、`import all`、`meta import`
- `public section`、`private`、`@[expose]`、`@[no_expose]`
- `meta` の付いた宣言

公開される部分と非公開の部分の区別は、下流が何を観測できるかを決める。
ビルドの再実行の判定もこの区別を使う（[toolchain/build-and-cache.md](../toolchain/build-and-cache.md)）。

この区別は、同じファイルの中の受理にも効く。
Lean 4.36.0 は、公開される定理の証明が、本体を公開していない定義の展開に頼っていると、その証明を拒否する。
公開していない定義 `helper` について、`helper n = n + 1` を `rfl` で示す公開の定理が、この理由で拒否されることを確かめた。
Shomei は、定義の本体が見えるかどうかを、Lean と同じ規則で判定する必要がある。
判定を誤ると、Lean が拒否する証明を受理する。

`meta` の付いた宣言は、メタプログラムとして使うためのコードである。
証明の検査には関わらないので読み飛ばし、Shomei の環境にも書き出しにも含めない（D25）。

`meta section` の中では、定義、構造体、帰納型、`instance` が `meta` の付いた宣言になる。
定理と `example` はならない。
`meta section` の中の定理は、通常の定理である。

D25 には、そのままでは成り立たない場合がある。
通常の定理の言明が、`meta` の付いた宣言に触れていることがある。
Mathlib の `NumberTheory/LucasLehmer.lean` では、`meta def sModNatTR` が、通常の定理 `sModNatTR_eq_sModNat` の言明に現れる。
`meta section` の中で宣言されたクラスや `abbrev` を、同じ節の中の定理が使っている例もある。
字句で数えると、Mathlib 全体で、該当する定理の言明は 85 ある。
これらの宣言を環境から外すと、定理を述べることができない。
扱いは未決事項に挙げた（[overview/open-questions.md](../overview/open-questions.md) の Q10）。

## 属性

属性は、環境に与える効果によって扱いが分かれる。

| 種類 | 例 | 扱い |
|---|---|---|
| エラボレーションに効く組み込みの属性 | `simp`、`instance`、`reducible`、`irreducible`、`ext`、`norm_cast`、`elab_as_elim`、`induction_eliminator`、`match_pattern` | 自力で処理する |
| 宣言を生成する、上流のライブラリの属性 | `to_additive`、`simps`、`reassoc`、`mk_iff`、`elementwise` | カタログで供給する |
| タクティクが読む集合に登録する属性 | `gcongr`、`fun_prop`、`aesop`、`positivity`、`grind`、`mono`、`continuity` | 対応するタクティクと合わせてカタログで供給する |
| コンパイルにだけ効く属性 | `inline`、`specialize`、`implemented_by`、`extern`、`csimp` | 受理して無視する。`csimp` が付いた定理そのものは通常どおり検査する |
| 表示と文書にだけ効く属性 | `inherit_doc`、`deprecated`、`stacks`、`pp_nodot`、`nolint` | 受理して無視する |
| カタログに無い属性 | 利用者が登録した属性 | そのモジュールをフォールバックに回す（D23、[syntax-extension.md](syntax-extension.md)） |

Mathlib 本体での使用箇所は、`simp` が 43,753、`to_additive` が 14,767、`simps` が 7,881、`to_dual` が 5,390、`reassoc` が 3,720 である。
利用側 12 プロジェクトでは `simp` が 4,526 で、`to_additive` は 145、`simps` は 104 にとどまる。
宣言を生成する属性は、Mathlib 自身をソースから処理する段階（[roadmap/milestones.md](../roadmap/milestones.md)）までは優先度が低い。

## 宣言を作らないコマンド

| コマンド | 扱い |
|---|---|
| `#eval` | 実行しない。情報の診断を出して読み飛ばす（D8） |
| `#check`、`#print`、`#reduce`、`#synth` | サーバと LSP では結果を返す。一括検査では読み飛ばしてよい |
| `#guard_msgs` | 診断の文面に依存するので対応しない。読み飛ばして、その旨を診断に出す |
| `assert_not_exists`、`assert_not_imported` | 名前と import の有無を調べるだけなので、自力で検査する |
| `suppress_compilation`、`compile_inductive` | コード生成を持たないので、受理して何もしない |
| 文書用のコマンド（`add_decl_doc`、`library_note` など） | 読み飛ばす |

これらの成否は、サブセットの保証の対象に含めない（[subset-guarantee.md](subset-guarantee.md)）。
`#eval` が Lean で例外を投げるファイルを、Shomei が問題なしと報告することはありうる。

## `native_decide`

`native_decide` は、コンパイルしたコードの実行結果を公理として信頼する。
Shomei は実行系を持たないので、同じことはできない（D8）。

Shomei は、`native_decide` を kernel の簡約による `decide` として試す。
通れば、公理に依存しない証明として受理する。
通らなければ、その宣言を未対応としてフォールバックに回す。

フォールバックでホストが作る証明は、コンパイラを信頼する公理に依存する。
Lean 4.36.0 では、決まった名前の公理があるのではなく、`native_decide` を使うたびに、その場で新しい公理が 1 つ追加される。
公理の名前は、宣言の名前に `._native.native_decide.ax_` と番号を付けた形で、内容は「この判定の結果は真である」という命題である。
`bv_decide` も同じ仕組みを使う。
AITP は、この公理の裏づけ（コンパイルしたコードの実行）を検査できない。

この種類の公理に依存する宣言は、既定では失敗にする（D21）。
見分けるには、公理の名前の形を見るか、標準の 3 つ以外の公理をすべて対象にする。
利用者が明示的に許可したときだけ受け入れ、その宣言と、それに依存する宣言を、報告に「コンパイラを信頼する公理に依存」と記録する。

利用側 12 プロジェクトでは 40 ファイル、93 箇所で使われており、そのうち 38 ファイルが PNT にある。
