# タクティク

> 状態：範囲を Mathlib の主要なタクティクまでとすることは決定（D7）。利用者定義のタクティクを実行しないことは決定（D6）。段階の分け方と互換性の要件は提案。

## タクティクの供給方法

Lean のタクティクの多くは、Lean 自身で書かれたメタプログラムである。
Shomei は利用者のコードを実行しないので、タクティクはすべて Shomei のネイティブ実装で供給する。
実装が無いタクティクに出会った証明は、未対応としてフォールバックに回す。

Lean core が定義するタクティクも、Mathlib などのライブラリが定義するタクティクも、同じ扱いである。
ライブラリ由来のものは、上流の定義との対応を [catalog.md](catalog.md) で管理する。

## 互換性の要件

タクティクには、サブセットの保証（[subset-guarantee.md](subset-guarantee.md)）から、次の要件がかかる。

### 途中で使うタクティク

ゴールを変形して後続のタクティクに渡すタクティクは、Lean と同じゴールの列を返す。
ゴールの順序、各ゴールの型、仮定の名前と順序が一致の対象である。
ここが違うと、後続のタクティクが Lean とは違うゴールに作用し、Lean で失敗する証明が Shomei で通る可能性がある。

`simp` は、この要件が最も重い。
同じ `simp` 集合のもとで、Lean と同じ正規形に到達しなければならない。
補題の優先順位、書き換えの順序、合同性の扱い、simproc の適用を Lean に合わせる。

### ゴールを閉じるタクティク

ゴールを閉じて終わるタクティクは、成否だけが問われる。
作る証明項は Lean と違ってよい（証明項は S2 の対象外）。

ただし、Lean が閉じられないゴールを Shomei が閉じると、S1 を破る。
完全な判定手続き（線形整数算術の `omega`、可換環の等式の `ring` など）は、対象とする断片の切り出し方を Lean に合わせれば、成否が一致する。
発見的な探索をするタクティク（`linarith`、`nlinarith`、`aesop`、`grind` など）は、前処理と探索の打ち切り方によって成否が変わる。
これらは、上流の探索手順をなぞるか、上流より弱い手順にとどめる。

### 資源の上限

Lean のタクティクが資源の上限で失敗する場合の一致は求めない。
Shomei のタクティクは、Shomei 自身の予算で打ち切る（[elaboration.md](elaboration.md)）。

## 段階の根拠にした実測

Mathlib 本体と利用側 12 プロジェクトで、タクティクの出現を数えた。
数えたのは、手で選んだ 184 種のタクティク名が、タクティクの位置（行頭、`by` の直後、`<;>` の直後など）に現れた回数である。
`have` や `let` のように項としても書ける語は、多めに数えている。
方法と制約は [research/corpus-survey/](../research/corpus-survey/) にある。

| 範囲 | Mathlib 本体（554,530 箇所） | 利用側 12 プロジェクト（658,679 箇所） |
|---|---:|---:|
| 上位 5 種 | 51.6% | 54.0% |
| 上位 10 種 | 68.4% | 69.2% |
| 上位 20 種 | 83.1% | 84.4% |
| 上位 50 種 | 95.0% | 96.8% |
| 上位 100 種 | 99.2% | 99.7% |

種類別の比率は、2 つの集団で違う。

| 種類 | Mathlib 本体 | 利用側 12 プロジェクト |
|---|---:|---:|
| 証明の構造を作るもの（`exact`、`have`、`intro`、`cases` など） | 56.0% | 59.9% |
| 書き換えと簡約（`rw`、`simp` など） | 39.0% | 27.0% |
| 判定手続きと自動化（`omega`、`linarith`、`grind` など） | 5.0% | 13.1% |

利用側のプロジェクトは、Mathlib 本体に比べて判定手続きに頼る割合が高い。
上位 20 種の顔ぶれも違い、利用側には `norm_num`、`omega`、`linarith`、`ring`、`positivity` が入る。
Shomei が最初に対象にするのは利用側のプロジェクトなので（D4）、判定手続きの主力は早い段階で要る。

## 実装の段階

使用頻度に従って、タクティクを 5 つの段階に分ける。
右の 2 列は、その段階までを実装したときの、使用箇所に対する累積の割合である。

| 段階 | 内容 | 種類数 | Mathlib 本体 | 利用側 |
|---|---|---:|---:|---:|
| 第 1 段 | 証明の骨格と、書き換えの中核 | 26 | 84.9% | 78.9% |
| 第 2 段 | 判定手続きの主力 | 9 | 87.6% | 91.1% |
| 第 3 段 | 残りの構造系と書き換え系 | 58 | 96.1% | 98.2% |
| 第 4 段 | Mathlib の自動化と専用タクティク | 27 | 99.3% | 99.8% |
| 第 5 段 | 長い裾 | 残り | 100% | 100% |

種類数は、各段に挙げたタクティクの数である。
上流の定義を全数集めた調査（[../architecture/library-patches.md](../architecture/library-patches.md)）では、Mathlib 本体で実際に使われているのは、第 3 段が 57 種、第 4 段が 28 種だった。
第 4 段の一覧に無い 3 種（`push_neg`、`noncomm_ring`、`bv_decide`）も、その調査では第 4 段に数えている。

### 第 1 段：証明の骨格と書き換えの中核

`exact`、`refine`、`apply`、`intro`、`intros`、`rintro`、`have`、`obtain`、`rcases`、`let`、`show`、`change`、`rfl`、`ext`、`cases`、`induction`、`by_cases`、`constructor`、`unfold`、`calc`、`rw`、`rwa`、`simp`、`simpa`、`dsimp`、`simp_rw`

`simp` は、`simp only`、補題の追加と削除、`at` による対象の指定、設定の引数を含む。
パターンによる分解（`rcases`、`obtain`、`rintro` のパターン）もこの段階に含める。

### 第 2 段：判定手続きの主力

`norm_num`、`omega`、`linarith`、`ring`、`positivity`、`nlinarith`、`decide`、`grind`、`lia`

利用側での使用箇所は、`norm_num` が 27,026、`omega` が 15,640、`linarith` が 12,115、`ring` が 8,125、`positivity` が 6,541、`nlinarith` が 5,386 である。
Mathlib 本体では `grind` が 5,815、`lia` が 3,164 で、この 2 つが判定手続きの上位を占める。

### 第 3 段：残りの構造系と書き換え系

`subst`、`split`、`congr`、`funext`、`convert`、`replace`、`rename_i`、`set`、`suffices`、`use`、`exists`、`by_contra`、`classical`、`infer_instance`、`all_goals`、`try`、`simp_all`、`field_simp`、`ring_nf`、`push_cast`、`norm_cast`、`exact_mod_cast`、`generalize`、`specialize`、`split_ifs`、`contradiction`、`assumption`、`exacts`、`swap`、`symm`、`trans`、`left`、`right`、`exfalso`、`first`、`repeat`、`any_goals`、`case`、`next`、`conv` とその派生、`nth_rw`、`contrapose`、`ext1`、`injection`、`erw`、`clear`、`revert`、`trivial`、`haveI`、`letI`、`choose`、`lift`、`wlog` など

### 第 4 段：Mathlib の自動化と専用タクティク

`gcongr`、`fun_prop`、`aesop`、`cat_disch`、`abel`、`tauto`、`linear_combination`、`finiteness`、`bound`、`continuity`、`measurability`、`filter_upwards`、`fin_cases`、`interval_cases`、`grw`、`congrm`、`congr!`、`apply_fun`、`tfae_have`、`tfae_finish`、`nontriviality`、`push`、`module`、`group`、`ring1`、`norm_num1`、`field`

属性で登録した補題の集合を読むタクティク（`gcongr`、`fun_prop`、`aesop`、`positivity`、`continuity` など）は、その属性の処理と合わせて実装する。
`positivity` や `norm_num` には、ライブラリ側のファイルで定義される拡張（特定の関数に対する判定の追加）がある。
この拡張はメタコードなので、Shomei 側に対応する実装が無い関数については、判定が失敗してフォールバックに回る。

### 第 5 段：長い裾

第 4 段までに入らないタクティクは、使用箇所の約 1% である。
上流が定義するタクティクの名前を全数集めて数えると、Mathlib 本体では 177 種、約 6,300 箇所になる。
`by_cases!` や `nth_rewrite` のような既存のタクティクの変種と、`slice_lhs`、`bicategory` のような分野に固有の自動化が並ぶ。
`cfc_tac` のように、名前は専用のタクティクに見えても、定義がテンプレートだけのマクロであるものも含まれる。
内訳は [../architecture/library-patches.md](../architecture/library-patches.md) にある。
これらは、使用頻度が上がるか、特定のコーパスの障害になったときに個別に入れる。
それまではフォールバックに任せる。

Mathlib をソースから処理する段階では、フォールバックを 0 にする（D18）。
その時点では、この段のタクティクも覆う必要がある。
1 種あたりの使用が 10 箇所に満たないものは、使っている証明をパッチで書き換えてよく、それ以外は builtin にする（D20、[../architecture/library-patches.md](../architecture/library-patches.md)）。

## 使用箇所の割合と証明の通過率の違い

上の割合は、タクティクの使用箇所に対するものである。
証明が自力で通る割合は、これより低くなる。
1 つの証明は、その中のタクティクがすべて対応済みで、かつすべて Lean と同じ結果を返したときにだけ、自力で通るからである。

たとえば、使用箇所の 96% を覆う実装でも、5 手の証明がすべて覆われる確率は、手が独立だと仮定すれば約 82% にとどまる。
段階の達成度は、使用箇所の割合ではなく、証明単位の自力率（[quality/conformance.md](../quality/conformance.md)）で測る。

この落ち込みは、証明が長いほど大きい。
利用側のプロジェクトには、100 行を超える定理が 457 個ある。
長い証明は、内側の独立な部分（部分証明）に分けて処理し、通らなかった部分だけをフォールバックに回す（[../architecture/pipeline.md](../architecture/pipeline.md)）。

## 証明の構文

タクティクのブロックに現れる構文として、次を対象とする。

- 逐次実行、`<;>` による全ゴールへの適用、`·` によるゴールの絞り込み
- `case`、`next` によるゴールの選択と、仮定への名前付け
- `first | ... | ...`、`try`、`repeat`、`all_goals`、`any_goals`
- タクティクの中の `match`、`fun`、`show ... from`、`by` の入れ子
- 項の中の `by`（項とタクティクの行き来）
- 利用者が宣言的な `macro` で定義したタクティク（[syntax-extension.md](syntax-extension.md)）

Cedar のように、証明の定型を `macro` で束ねているプロジェクトでは、最後の項目が自力率に直結する。
