# Security Intelligence Portal v1.0.3

公開サイト: https://peridotan.github.io/security-intelligence-portal/

ライセンス: MIT License (Copyright (c) 2026 peridotan)。上流データ・商標には各提供元の条件が適用されます。

既存3サイトの公開情報をまとめる入口。Suite Integration Contract v1.0を利用し、既存ツールの機能・データ・承認フローを変更しません。

## データ更新
毎日11:00 JST（予定）にGitHub Actionsで公開Pagesのみを取得し、軽量なsnapshot JSONとHTMLを生成して公開する構成。APIキー不要。SILの公開概要JSON v1.0の重要テーマ6件、最新月次/四半期、公開Context Index v1.1、VIDのKEV/非KEV候補別件数、TIDのATT&CK収録数・生成日時を取得します。件数は母集団を合算せず、脅威やリスクの順位とは扱いません。

- 公開済みポータルのsnapshotを先に取得し検証。HTTP 404のみ初回と扱う。その他の取得/検証エラーでは公開中止。
- 上流の取得/解析に失敗した場合、前回検証済みデータとその取得日時を保持し、失敗を表示。初回で保持データがない場合は公開しない。
- `attempted_at` はポータル更新試行時刻、`checked_at` は上流取得成功時刻、`generated_at` は上流生成時刻。成功を鮮度や健全性の保証とはみなさない。
- 関連CVE/ATT&CKは明示された公開Context Indexのみ使用。複数Techniqueから勝手に調査対象を選択しない。ナビゲーション情報は攻撃根拠ではない。
- 内部資産、Watchlist、未承認候補、Draft、内部レビューや個別利用者の情報は取得しない。

## ローカル検証
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py'
python scripts/build.py --output site
python -m http.server 8000 --directory site
```
`template.html` は初期画面確認用（SILは2026-11-30リポジトリ抜粋、VID/TIDは未取得）。本番データを取得できない環境ではこのファイルを開く。`--fixture` はテスト専用で、本番CIでは使用しない。

## リリース検証
- v1.0.0-rc1の最終CI (Run 46352291677) は単体テスト9/9、4ソース取得、5ビューポート検査、実際の兄弟サイト連携・SILリンク10件、Pagesデプロイに成功。
- 2026-11-30、所有者がMITライセンスでのv1.0.0正式公開を明示承認。
- v1.0.0のバージョン更新後も全CIを実施し、成功したコミットを対象にGitHub Releaseを作成する。結果はActionsとReleaseの記録を参照。

## 出典
- https://peridotan.github.io/security-intelligence-library/
- https://peridotan.github.io/vulnerability-intelligence-dashboard/
- https://peridotan.github.io/threat-investigation-dashboard/
- https://github.com/peridotan/security-intelligence-library/blob/main/SUITE_INTEGRATION_CONTRACT.md
- MITRE ATT&CK®: https://attack.mitre.org/ ; https://attack.mitre.org/resources/terms-of-use/

MITRE ATT&CK is a registered trademark of The MITRE Corporation. This portal is not endorsed by MITRE. 上流データには各提供元の条件が適用されます。

## 初回セットアップ（再構築時）
GitHubで空のPublicリポジトリを作成し、Settings > Pages > SourceをGitHub Actionsに設定する。ZIPの内容を展開し、隠しディレクトリ `.github` を含む全ファイルを1コミットでpushする。mainへのpushによるworkflowを確認し、必要な場合だけ手動実行する。初回取得エラーの場合は公開を保留し、Actionsログを調べる。

## v0.2.1
- 標準文字サイズのデスクトップ表示では、主要パネル全体を1280×720 / 1366×768のビューポート内に収めることを目標とする。ブラウザーのツールバー、OS拡大率、拡大文字、モバイル表示などによって縦スクロールを許容する。
- 重要テーマ6件、月次・四半期、VID/TID件数と入力欄、生成/取得日時を維持。記事概要は標準デスクトップで省略表示（全文は原記事またはマウスオーバー）。文字拡大時は記事見出し・概要の省略を解除する。
- KEVとEmergingの取得・生成時刻と取得状態が一致する場合だけ統合表示する。
- push / 手動実行では、生成済み本番snapshotでChromiumのレイアウト・操作テストも実施し、合格時のみPagesへデプロイする。定期実行は従来の単体テストとデータ検証を維持する。

## v1.0.0
- v0.2.1の画面構成を維持し、正式版の表示に統一。
- GitHub公式ActionsをNode.js 24対応の公開済みバージョンに更新。
- push / 手動実行のCIで、生成HTMLから公開済みSIL・VID・TIDへのリンク、CVE絞り込み、ATT&CK調査対象選択・調査開始、複数Techniqueの引き渡しを実ブラウザーで確認する。外部サービス障害も失敗として扱い、デプロイを停止する。
- 連携先の実装や既存3リポジトリは変更しない。定期実行は従来の単体テストとデータ検証を維持する。
- 正式リリース専用のCIジョブは承認済みのv1.0.0更新コミットに限り、検証・デプロイ成功後に作成する。定期更新時は起動しない。

## 運用
- 更新処理は毎日11:00 JSTに起動予定。GitHubのscheduleは遅延することがある。公開ページの「スナップショット再読込」は既に公開済みのJSONの取得であり、Actionsの起動や上流の即時再収集ではない。
- 更新失敗時はActionsのログとポータルの更新試行/取得/生成日時を確認。上流の取得失敗時は検証済みの前回値を保持し、初回または前回値の検証不能時は公開を停止する。
- 復旧後はActionsから手動実行。公開済みの上流データを変更しない。
- Publicリポジトリの非活動による定期実行停止に注意する。公式資料: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows

## v1.0.1 — SIL公開概要JSONへの移行
- 取得元: https://peridotan.github.io/security-intelligence-library/assets/portal-summary.json
- HTML解析は本番更新処理から外し、移行時比較テスト専用に残す。通常更新は公開概要JSONとContext Indexを使用する。
- 旧snapshotのSIL source URLも読み取り互換性を維持。取得失敗時は実際の取得元と取得日時を保持する。旧HTMLに再取得するフォールバックは行わない。
- SILの公開検証 Run 46376876848 は成功。移行コミットのCIでは8件の内容とContext IDを旧HTMLと比較し、新JSON取得成功を確認してからデプロイする。
- v1.0.0の正式タグ・Releaseは変更しない。v1.0.1の変更版はCI検証後に公開するが、別のRelease登録はこの作業の対象外。

## v1.0.2
- Four-site global navigation replaces the former large route cards; no change to data collection or handoff semantics.

## v1.0.3 — Suite UI design v1.0
- 共通UIデザインに準拠するコンパクトなヘッダー、GitHub導線、3段階文字サイズ、ライト/ダーク設定を導入。単体HTMLとして閲覧できるよう、SILの正規CSSをテンプレートに同梱する。
- 文字サイズは既存のSuite共通保存キーを使用。テーマは新しい共通キーを使用するが、未移行サイトへの反映は後続工程。保存するのは表示設定のみ。
- スナップショット、情報鮮度、障害時保持、調査リンク、データ取得・評価は変更しない。正式Releaseタグは変更しない。

### Environment Profile
The portal links directly to the TID environment editor (`#my-environment`). SIP does not read, store or transmit environment values. Migration availability is controlled by TID; the link does not activate migration.
