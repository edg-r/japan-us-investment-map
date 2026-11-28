/* Interface language: one strings table (en, ja), the URL/localStorage choice,
   and locale-aware money formatting. Loaded before app.js and downloads.js. */
(function () {
  const STORE_KEY = "ji-lang";
  const LANGS = ["en", "ja"];

  const STRINGS = {
    en: {
      // Document and header
      docTitle: "Japanese investment, by state",
      metaDescription: "Documented investment commitments and transactions involving Japanese firms, by U.S. state, 2014 through 29 October 2026. Not FDI stock.",
      ogDescription: "One Toyota battery campus in North Carolina is about a third of the documented total. Explore state totals and sourced records, 2014–29 October 2026. Not FDI stock.",
      ogImageAlt: "Map of documented Japanese investment by U.S. state, with North Carolina leading the recorded totals.",
      title: "Japanese investment, by state",
      subHtml: '<span class="sub-detail">Documented commitments and transactions, </span>2014–29 Oct 2026. Not FDI stock.',
      statLabel: "documented subtotal",
      headlineBattery: "One {company} battery campus in {state} is {fraction} of the total.",
      headlineProject: "One {company} project in {state} is {fraction} of the total.",
      fractionThird: "about a third",
      fractionPercent: "about {pct}%",
      langToggle: "日本語",
      langToggleTitle: "View this page in Japanese",
      // Header controls
      statesButton: "States",
      companiesButton: "Companies",
      mapLayers: "Map layers",
      modeHeat: "Heat map",
      modeFlows: "Flows",
      modeBoth: "Both",
      themeToLight: "Switch to light theme",
      themeToDark: "Switch to dark theme",
      motionPause: "Pause motion",
      motionPlay: "Play motion",
      motionReduced: "Motion off: reduced motion preference",
      replayLabel: "Replay flow animation",
      replayTitle: "Replay flows",
      // Map
      mapHelp: "Arrow keys move between states. Enter opens the records behind the focused state. Escape clears a company selection or closes the detail.",
      clearCompany: "Clear company focus",
      showing: "Showing: {name}",
      statusCompany_one: "Showing: {name}, {total}, {n} state.",
      statusCompany_other: "Showing: {name}, {total}, {n} states.",
      statusCleared: "Company focus cleared. Showing all investments.",
      statusAll: "Showing all investments.",
      japan: "Japan",
      regionTsuruoka: "Tsuruoka",
      regionTokyo: "Tokyo area",
      regionNagoya: "Nagoya area",
      regionOsaka: "Osaka area",
      regionWestern: "Western Japan",
      shapesMismatch: "The state shapes did not match the ledger.",
      stateLabel: "{code}  {amount}",
      stateHitLabel_one: "{name}, {total}, {n} record",
      stateHitLabel_other: "{name}, {total}, {n} records",
      // Legend
      legendTitle: "Amount, log scale",
      noStateTotal: "No state total",
      widthFollows: "Width follows amount",
      noAmount: "No amount",
      motionNote: "Moving dots show direction of investment, not traced transfers.",
      // Amounts and qualifiers
      notDisclosed: "Not disclosed",
      undisclosed: "Undisclosed",
      atLeast: "At least",
      about: "About",
      atLeastAmount: "At least {amount}",
      aboutAmount: "About {amount}",
      // Tooltips
      records_one: "{n} record",
      records_other: "{n} records",
      tipStateReference: "State reference, {state}",
      tipPlace: "{place}, {state}",
      // Record chips
      basisAnnounced: "Announced commitment",
      basisCompleted: "Completed project",
      basisAcquisition: "Acquisition",
      statusAnnounced: "Announced",
      statusOperating: "Operating",
      statusCompletedState: "Completed",
      statusUnknown: "Status unresolved",
      statusUnderConstruction: "Under construction",
      statusLaterClosed: "Later closed",
      statusCanceled: "Plans later canceled",
      chipPresence: "Presence only",
      chipCooperation: "Cooperation",
      chipOwnership: "Ownership transfer",
      chipYear: "{year}",
      stageLive: "{amount} operating or completed",
      stagePending: "{amount} announced, not yet operating",
      stageOther: "{amount} status unresolved",
      // Bottom sheet
      sheetExpand: "Expand details; drag or use arrow keys to resize",
      sheetCollapse: "Collapse details; drag or use arrow keys to resize",
      // State ranking
      closeRanking: "Close ranking",
      rankingTitle: "State ranking",
      rankingHint: "Select a state to explore its records. Sort with the column buttons.",
      rankingCaption: "States ranked by documented amount. States without a total follow quantified states.",
      colState: "State",
      colAmount: "Amount",
      colRecords: "Records",
      openStateLabel: "Open {name}, {total}, {n} records",
      // Companies
      closeCompanies: "Close companies",
      companiesTitle: "Companies",
      companiesHint: "Select a company to see its U.S. investments.",
      searchLabel: "Search companies or Japanese parents",
      searchPlaceholder: "Company or parent name",
      sortCompanies: "Sort companies",
      sortTotal: "Total",
      sortName: "Name",
      sortStates: "States",
      sortBy: "Sort by {label}",
      sortByAsc: "Sort by {label}, ascending",
      sortByDesc: "Sort by {label}, descending",
      companyCount: "{shown} of {all} companies",
      companiesList: "Companies",
      noCompanies: "No matching companies. Try another name.",
      states_one: "{n} state",
      states_other: "{n} states",
      // State detail
      closeDetails: "Close details",
      mixAnnounced: "{amount} announced",
      mixCompleted: "{amount} completed",
      mixAcquisition: "{amount} acquisition",
      notInTotal: "{count} · {n} not in the total",
      showCompanyAcross: "Show {company} across the Pacific",
      // Company detail
      allCompanies: "← All companies",
      companyKicker: "Company",
      statesRecords: "{states} · {records}",
      statusLine: "Status: {status}",
      // Footer and data dialog
      downloadData: "Download data",
      aboutData: "About the data & sources",
      notesTitle: "Data & sources",
      closeNotes: "Close data and sources",
      notesSections: "Data and sources sections",
      aboutTab: "About these figures",
      downloadsTab: "Download data",
      aboutHeading: "About these figures",
      aboutP1: "State color is the documented subtotal for 2014–29 Oct 2026. Larger amounts are darker green in the light theme and brighter green in the dark theme. A hatched state has a record and no total. That blank is not zero.",
      methodsTotal: "The {amount}",
      aboutP2Html: '<span id="methods-total"></span> sums sourced, state-specific project commitments, completed project totals and acquisition prices. It is not foreign direct investment (FDI) stock, an annual investment flow, or a verified transfer from Japan. Announced scope does not establish how much was spent. Unallocated deals and presence-only records are excluded from the subtotal.',
      aboutP3: "Sources include company releases and reports, state and local government announcements, regulatory filings and public records. Each record links to its source. Full project scopes are counted once; missing state amounts remain blank. This is a documented ledger, not a complete census of Japanese investment. Click a company to see its other U.S. states.",
      aboutP4: "Flow arcs are corporate links between a Japanese parent office and a U.S. project, headquarters or state reference. Moving dots show direction of investment, not traced bank transfers.",
      creditsHtml: 'Map: U.S. Census / Natural Earth state shapes via <a href="https://github.com/topojson/us-atlas">us-atlas</a>; Natural Earth Japan outline via <a href="https://github.com/topojson/world-atlas">world-atlas</a>; drawn with <a href="https://d3js.org/">D3</a>. Fonts: <a href="https://rsms.me/inter/">Inter</a> and <a href="https://github.com/productiontype/Newsreader">Newsreader</a>, under the SIL Open Font License.',
      downloadsHeading: "Download data",
      downloadsIntro: "67 sourced records and 51 states, including DC. Research cutoff: 29 October 2026. Amounts are in U.S. dollars, millions. Blank amounts are missing, not zero.",
      dlZip: "All formats · ZIP",
      dlRecordsCsv: "CSV · Records",
      dlStatesCsv: "CSV · States",
      dlExcel: "Excel · Records, States & codebook",
      dlRecordsDta: "Stata · Records",
      dlStatesDta: "Stata · States",
      dlGpkg: "GeoPackage · States & projects for QGIS",
      dlCodebook: "Codebook · Definitions & limitations",
      dlDo: "Stata import & labeling script",
      fileBytes: "{n} bytes",
      licenseHtml: 'Data compilation: <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0 (CC BY 4.0)</a>. Source materials and company marks retain their own rights.',
      citationHeading: "Suggested citation",
      copyCitation: "Copy citation",
      citationCopied: "Citation copied.",
      citationSelected: "Citation selected. Press Ctrl+C or ⌘C to copy.",
    },
    ja: {
      docTitle: "日本企業の対米投資（州別）",
      metaDescription: "日本企業が関わる投資計画と取引のうち、出典で確認できたものを米国の州別に示します（2014年〜2026年10月29日）。直接投資（FDI）残高を示すものではありません。",
      ogDescription: "ノースカロライナ州にあるトヨタ自動車の電池製造拠点1カ所が、記録上の合計の約3分の1を占めます。州別の合計と出典付きの記録を確認できます（2014年〜2026年10月29日）。直接投資（FDI）残高を示すものではありません。",
      ogImageAlt: "日本企業の対米投資の記録を州別に示した地図。記録上の合計額はノースカロライナ州が最大。",
      title: "日本企業の対米投資（州別）",
      subHtml: '<span class="sub-detail">出典で確認できた投資計画と取引、</span>2014年〜2026年10月29日。直接投資残高ではありません。',
      statLabel: "記録上の小計",
      headlineBattery: "{state}にある{company}の電池製造拠点1カ所が、合計の{fraction}を占めます。",
      headlineProject: "{state}にある{company}のプロジェクト1件が、合計の{fraction}を占めます。",
      fractionThird: "約3分の1",
      fractionPercent: "約{pct}%",
      langToggle: "English",
      langToggleTitle: "英語で表示する",
      statesButton: "州別",
      companiesButton: "企業別",
      mapLayers: "地図の表示",
      modeHeat: "ヒートマップ",
      modeFlows: "フロー",
      modeBoth: "両方",
      themeToLight: "ライトテーマに切り替える",
      themeToDark: "ダークテーマに切り替える",
      motionPause: "動きを一時停止",
      motionPlay: "動きを再生",
      motionReduced: "動きはオフです（視差効果を減らす設定）",
      replayLabel: "フローのアニメーションを最初から再生",
      replayTitle: "フローを再生",
      mapHelp: "矢印キーで州の間を移動できます。Enterキーで選択中の州の記録を開きます。Escキーで企業の絞り込みを解除するか、詳細を閉じます。",
      clearCompany: "企業の絞り込みを解除",
      showing: "表示中：{name}",
      statusCompany_one: "表示中：{name}、{total}、{n}州。",
      statusCompany_other: "表示中：{name}、{total}、{n}州。",
      statusCleared: "企業の絞り込みを解除しました。すべての投資を表示しています。",
      statusAll: "すべての投資を表示しています。",
      japan: "日本",
      regionTsuruoka: "鶴岡",
      regionTokyo: "東京周辺",
      regionNagoya: "名古屋周辺",
      regionOsaka: "大阪周辺",
      regionWestern: "西日本",
      shapesMismatch: "州の地図データが台帳と一致しませんでした。",
      stateLabel: "{code} {amount}",
      stateHitLabel_one: "{name}、{total}、記録{n}件",
      stateHitLabel_other: "{name}、{total}、記録{n}件",
      legendTitle: "金額（対数目盛）",
      noStateTotal: "州別合計なし",
      widthFollows: "線の太さは金額に対応",
      noAmount: "金額なし",
      motionNote: "動く点は投資の方向を示すもので、実際の資金移動を追跡したものではありません。",
      notDisclosed: "非公表",
      undisclosed: "非公表",
      atLeast: "下限値",
      about: "概算",
      atLeastAmount: "{amount}以上",
      aboutAmount: "約{amount}",
      records_one: "記録{n}件",
      records_other: "記録{n}件",
      tipStateReference: "{state}（所在都市の記載なし）",
      tipPlace: "{state}　{place}",
      basisAnnounced: "発表済みの投資計画",
      basisCompleted: "完了済みプロジェクト",
      basisAcquisition: "買収",
      statusAnnounced: "発表済み",
      statusOperating: "稼働中",
      statusCompletedState: "完了",
      statusUnknown: "状況未確認",
      statusUnderConstruction: "建設中",
      statusLaterClosed: "その後閉鎖",
      statusCanceled: "その後計画中止",
      chipPresence: "拠点の存在のみ",
      chipCooperation: "協力協定",
      chipOwnership: "所有権の移転",
      chipYear: "{year}年",
      stageLive: "稼働中・完了 {amount}",
      stagePending: "発表済み・未稼働 {amount}",
      stageOther: "状況未確認 {amount}",
      sheetExpand: "詳細を広げる。ドラッグまたは矢印キーで大きさを変えられます",
      sheetCollapse: "詳細を縮める。ドラッグまたは矢印キーで大きさを変えられます",
      closeRanking: "ランキングを閉じる",
      rankingTitle: "州別ランキング",
      rankingHint: "州を選ぶと、その州の記録を表示します。列見出しのボタンで並べ替えられます。",
      rankingCaption: "記録上の金額による州の順位。合計額のない州は、金額のある州の後に並びます。",
      colState: "州",
      colAmount: "金額",
      colRecords: "記録数",
      openStateLabel: "{name}を開く。{total}、記録{n}件",
      closeCompanies: "企業一覧を閉じる",
      companiesTitle: "企業一覧",
      companiesHint: "企業を選ぶと、その企業の米国での投資を表示します。",
      searchLabel: "企業名または日本の親会社名で検索",
      searchPlaceholder: "企業名・親会社名",
      sortCompanies: "企業の並べ替え",
      sortTotal: "金額",
      sortName: "企業名",
      sortStates: "州の数",
      sortBy: "{label}で並べ替え",
      sortByAsc: "{label}で並べ替え（昇順）",
      sortByDesc: "{label}で並べ替え（降順）",
      companyCount: "全{all}社中{shown}社",
      companiesList: "企業一覧",
      noCompanies: "該当する企業はありません。別の名前で検索してください。",
      states_one: "{n}州",
      states_other: "{n}州",
      closeDetails: "詳細を閉じる",
      mixAnnounced: "発表済み {amount}",
      mixCompleted: "完了 {amount}",
      mixAcquisition: "買収 {amount}",
      notInTotal: "{count} · うち{n}件は合計に含まれません",
      showCompanyAcross: "{company}の太平洋をまたぐ投資を表示",
      allCompanies: "← 企業一覧に戻る",
      companyKicker: "企業",
      statesRecords: "{states} · {records}",
      statusLine: "状況：{status}",
      downloadData: "データをダウンロード",
      aboutData: "データと出典について",
      notesTitle: "データと出典",
      closeNotes: "データと出典を閉じる",
      notesSections: "データと出典の項目",
      aboutTab: "数値について",
      downloadsTab: "データのダウンロード",
      aboutHeading: "数値について",
      aboutP1: "州の色は、2014年から2026年10月29日までの記録上の小計を表します。金額が大きいほど、ライトテーマでは濃い緑、ダークテーマでは明るい緑で示します。斜線の州は、記録はあるものの合計額が空欄の州です。この空欄はゼロを意味しません。",
      methodsTotal: "小計{amount}",
      aboutP2Html: '<span id="methods-total"></span>は、出典のある州別のプロジェクト投資計画額、完了済みプロジェクトの総額、および買収価格を合計したものです。直接投資（FDI）残高でも、年間の投資フローでも、日本からの資金移転を確認したものでもありません。発表された事業規模は、実際の支出額を裏付けるものではありません。州に配分されていない案件と、拠点の存在のみを示す記録は小計から除いています。',
      aboutP3: "出典には、企業のプレスリリースや報告書、州・地方政府の発表、規制当局への提出書類、公的記録が含まれます。各記録には出典へのリンクを付けています。プロジェクト全体の規模は一度だけ計上し、州別の金額が不明なものは空欄のままとしています。これは出典で確認できた記録の台帳であり、日本からの対米投資を網羅した全数調査ではありません。企業をクリックすると、その企業が投資している米国の他の州を表示します。",
      aboutP4: "フローの弧線は、日本の親会社の拠点と、米国のプロジェクト、本社、または州（所在都市が不明な場合）との企業上のつながりを示します。動く点は投資の方向を示すもので、実際の銀行送金を追跡したものではありません。",
      creditsHtml: '地図：米国国勢調査局／Natural Earthの州境界データ（<a href="https://github.com/topojson/us-atlas">us-atlas</a>経由）、Natural Earthの日本の輪郭データ（<a href="https://github.com/topojson/world-atlas">world-atlas</a>経由）。描画には<a href="https://d3js.org/">D3</a>を使用。フォント：<a href="https://rsms.me/inter/">Inter</a>および<a href="https://github.com/productiontype/Newsreader">Newsreader</a>（SIL Open Font License）。',
      downloadsHeading: "データのダウンロード",
      downloadsIntro: "出典付きの記録67件と、ワシントンD.C.を含む51州・地域のデータです。調査の基準日は2026年10月29日です。金額の単位は百万米ドルです。金額の空欄は欠測を意味し、ゼロではありません。ダウンロード用のファイルとコードブックは英語のみです。",
      dlZip: "全形式 · ZIP",
      dlRecordsCsv: "CSV · 記録",
      dlStatesCsv: "CSV · 州",
      dlExcel: "Excel · 記録、州、コードブック",
      dlRecordsDta: "Stata · 記録",
      dlStatesDta: "Stata · 州",
      dlGpkg: "GeoPackage · QGIS用の州とプロジェクト",
      dlCodebook: "コードブック · 定義と限界",
      dlDo: "Stata用の読み込み・ラベル付けスクリプト",
      fileBytes: "{n}バイト",
      licenseHtml: 'データの編集物：<a href="https://creativecommons.org/licenses/by/4.0/deed.ja">クリエイティブ・コモンズ 表示 4.0 国際（CC BY 4.0）</a>。出典資料と企業ロゴの権利は、それぞれの権利者に帰属します。',
      citationHeading: "推奨する引用表記",
      copyCitation: "引用をコピー",
      citationCopied: "引用をコピーしました。",
      citationSelected: "引用を選択しました。Ctrl+C または ⌘C でコピーしてください。",
    },
  };

  // U.S. states and DC, by postal code.
  const STATES_JA = {
    AL: "アラバマ州", AK: "アラスカ州", AZ: "アリゾナ州", AR: "アーカンソー州", CA: "カリフォルニア州",
    CO: "コロラド州", CT: "コネチカット州", DE: "デラウェア州", DC: "ワシントンD.C.", FL: "フロリダ州",
    GA: "ジョージア州", HI: "ハワイ州", ID: "アイダホ州", IL: "イリノイ州", IN: "インディアナ州",
    IA: "アイオワ州", KS: "カンザス州", KY: "ケンタッキー州", LA: "ルイジアナ州", ME: "メイン州",
    MD: "メリーランド州", MA: "マサチューセッツ州", MI: "ミシガン州", MN: "ミネソタ州", MS: "ミシシッピ州",
    MO: "ミズーリ州", MT: "モンタナ州", NE: "ネブラスカ州", NV: "ネバダ州", NH: "ニューハンプシャー州",
    NJ: "ニュージャージー州", NM: "ニューメキシコ州", NY: "ニューヨーク州", NC: "ノースカロライナ州",
    ND: "ノースダコタ州", OH: "オハイオ州", OK: "オクラホマ州", OR: "オレゴン州", PA: "ペンシルベニア州",
    RI: "ロードアイランド州", SC: "サウスカロライナ州", SD: "サウスダコタ州", TN: "テネシー州", TX: "テキサス州",
    UT: "ユタ州", VT: "バーモント州", VA: "バージニア州", WA: "ワシントン州", WV: "ウェストバージニア州",
    WI: "ウィスコンシン州", WY: "ワイオミング州",
  };

  // Company groups as shown on the map, keyed by the English group name in the
  // ledger. Values: [official Japanese short name, hiragana reading for sorting].
  const COMPANIES_JA = {
    "Ajinomoto": ["味の素", "あじのもと"],
    "Astellas": ["アステラス製薬", "あすてらすせいやく"],
    "Astemo": ["Astemo", "あすても"],
    "Daikin": ["ダイキン工業", "だいきんこうぎょう"],
    "Denso": ["デンソー", "でんそー"],
    "Etria": ["ETRIA", "えとりあ"],
    "Fujifilm": ["富士フイルム", "ふじふいるむ"],
    "Fujitsu": ["富士通", "ふじつう"],
    "Hisamitsu": ["久光製薬", "ひさみつせいやく"],
    "Hitachi": ["日立製作所", "ひたちせいさくしょ"],
    "Honda": ["本田技研工業", "ほんだぎけんこうぎょう"],
    "Kawasaki": ["川崎重工業", "かわさきじゅうこうぎょう"],
    "Kikkoman": ["キッコーマン", "きっこーまん"],
    "Kubota": ["クボタ", "くぼた"],
    "Mazda & Toyota": ["マツダ／トヨタ自動車", "まつだ とよたじどうしゃ"],
    "Mitsubishi Corporation": ["三菱商事", "みつびししょうじ"],
    "Mitsubishi Electric": ["三菱電機", "みつびしでんき"],
    "Mitsubishi Heavy Industries": ["三菱重工業", "みつびしじゅうこうぎょう"],
    "Mitsui / JERA": ["三井物産／JERA", "みついぶっさん じぇら"],
    "Mitsui Fudosan": ["三井不動産", "みついふどうさん"],
    "Mori Trust": ["森トラスト", "もりとらすと"],
    "NIPPN": ["ニップン", "にっぷん"],
    "NTT": ["NTT", "えぬてぃーてぃー"],
    "Nippon Steel": ["日本製鉄", "にっぽんせいてつ"],
    "Nissui Corporation": ["ニッスイ", "にっすい"],
    "Olympus": ["オリンパス", "おりんぱす"],
    "Omron": ["オムロン", "おむろん"],
    "Otsuka": ["大塚製薬", "おおつかせいやく"],
    "Panasonic": ["パナソニック", "ぱなそにっく"],
    "Recruit": ["リクルート", "りくるーと"],
    "Resorttrust": ["リゾートトラスト", "りぞーととらすと"],
    "Sakae Casting": ["栄鋳造所", "さかえちゅうぞうしょ"],
    "Sekisui Chemical": ["積水化学工業", "せきすいかがくこうぎょう"],
    "Sekisui House REIT": ["積水ハウス・リート投資法人", "せきすいはうすりーととうしほうじん"],
    "Shimadzu": ["島津製作所", "しまづせいさくしょ"],
    "SoftBank": ["ソフトバンクグループ", "そふとばんくぐるーぷ"],
    "Spiber": ["Spiber", "すぱいばー"],
    "Sumitomo Rubber": ["住友ゴム工業", "すみともごむこうぎょう"],
    "Terumo": ["テルモ", "てるも"],
    "Tokyo Century": ["東京センチュリー", "とうきょうせんちゅりー"],
    "Tokyo Ohka / Hamamatsu": ["東京応化工業／浜松ホトニクス", "とうきょうおうかこうぎょう はままつほとにくす"],
    "Toray": ["東レ", "とうれ"],
    "Toyota": ["トヨタ自動車", "とよたじどうしゃ"],
    "Yamabiko Corporation": ["やまびこ", "やまびこ"],
    "Yamato Kogyo": ["大和工業", "やまとこうぎょう"],
    "Yokohama Rubber": ["横浜ゴム", "よこはまごむ"],
  };

  // Project descriptions, keyed by record id.
  const PROJECTS_JA = {
    "al-mazda-toyota-huntsville-2311": "ハンツビルの自動車組立合弁工場",
    "ak-unisea-dock-2015": "G1ドックの再建",
    "AZ-fujifilm-mesa-2022": "メサの半導体材料の製造・研究拠点の拡張",
    "AZ-panasonic-blueyonder-2021-unallocated": "Blue Yonderの買収（アリゾナ州は本社所在地のみ）",
    "ar-nucoryamato-sheetpiling": "2014年に完了した熱間圧延鋼矢板の生産拡張",
    "CA-hitachi-globallogic-2021-unallocated": "GlobalLogicの買収（カリフォルニア州は本社所在地のみ）",
    "CA-honda-firstelement-2014": "カリフォルニア州の水素ステーション整備に向けたFirstElement Fuelへの資金支援",
    "CO-terumo-douglas-2022": "ダグラス郡の医療機器製造工場",
    "ct-indeed-stamford-2017": "Indeedのスタンフォード・オフィスの拡張",
    "de-fujifilm-inkjet-2022": "水性インクジェット用顔料分散体の製造設備の増設",
    "dc-mori-601mass-2022": "601 Massachusetts Avenueのオフィスビルの取得",
    "fl-noven-miami-2024": "サウス・マイアミデイドの製造拠点と本社の拡張",
    "fl-softbank-lumu-2021": "サイバーセキュリティ企業LumuのシリーズA資金調達への参加",
    "ga-kubota-gainesville-2022": "ゲインズビルのローダー製造拠点の拡張",
    "ga-mhi-pooler-2026": "サバンナ機械工場（Savannah Machinery Works）の拡張",
    "hi-mitsui-halepuna-2019": "ホテル「ハレプナ ワイキキ」の改装と開業",
    "hi-resorttrust-kahala-2014": "ザ・カハラ・ホテル＆リゾートの買収",
    "ID-sakae-office-2017": "米国初の研究開発・販売拠点",
    "IL-ntt-itasca-2020": "イリノイ州の支援制度に基づくアイタスカのデータセンター投資計画",
    "IL-tokyo-century-ntt-equity-2024": "NTTのシカゴ・データセンター・キャンパスへの出資",
    "IN-toyota-princeton-bev-2024": "プリンストンでのSUV型電気自動車（EV）とバッテリーパックの組立に向けた投資",
    "IA-spiber-clinton-2020": "ADMクリントン・バイオリファイナリーでのBrewed Proteinポリマーの生産",
    "ks-panasonic-desoto": "デソトの電気自動車（EV）用電池工場",
    "ky-astemo-berea-2023": "ベレアの生産拡張",
    "ky-toyota-paint-2024": "ジョージタウンの先進塗装工場",
    "la-bluepoint-ammonia": "Blue Point低炭素アンモニア製造プロジェクト",
    "me-aqua-ventus-2020": "Diamond Offshore WindとRWE Renewables、メイン大学と共同でメイン州の浮体式洋上風力実証プロジェクトの開発を主導",
    "md-shimadzu-innovation-2015": "コロンビアの米国本社の拡張とイノベーションセンター",
    "ma-olympus-westborough-2021": "ウェストボローの医療機器研究開発拠点",
    "ma-otsuka-jnana-2024": "Jnana Therapeuticsの買収完了",
    "MI-ntt-secure24-acquisition-2018": "Secure-24の全株式の取得",
    "MI-toyota-battery-lab-2023": "ミシガン州の研究開発拠点内のToyota Battery Center of North America",
    "MN-daikin-plymouth-rd-2025": "プリマスの先端研究開発試験所",
    "MN-daikin-technical-institute-2026": "プリマスのSolutions & Technical Institute（技術研修施設）",
    "ms-yokohama-west-point-2015": "ウェストポイントの商用トラック用タイヤ工場",
    "MO-ajinomoto-joplin-2017": "ジョプリンの冷凍前菜（アペタイザー）工場",
    "MT-pastamontana-line-2017": "グレートフォールズでのパスタ製造ラインの増設",
    "ne-kawasaki-lincoln": "リンカーン工場の拡張と自動化",
    "NV-panasonic-reno-2021": "リノの事業部本部、技術研究所、研修キャンパス",
    "nh-fujifilm-dimatix-presence": "FUJIFILM Dimatixの会社概要",
    "nj-astellas-iveric-2023": "アステラス製薬、Iveric Bioの買収で最終契約を締結",
    "nm-fujitsu-nmsu-testbed": "富士通とニューメキシコ州立大学による国家規模のコンピューティング・テストベッド",
    "nm-fujitsu-quantum": "ニューメキシコ州で提案された量子コンピューティング研究センター",
    "ny-sumitomo-tonawanda-2016": "住友ゴム工業、米国のタイヤ工場の生産能力を増強",
    "nc-fujifilm-holly-springs-3200": "ホリースプリングスのバイオ医薬品製造拠点（両フェーズの合計）",
    "nc-toyota-liberty-13900": "リバティの電池製造拠点（発表された事業規模の全体）",
    "nd-yamabiko-crary-westfargo": "ウェストファーゴの農業機械製造（2020年時点で操業を確認）",
    "OH-honda-ev-hub-retooling-2025": "オハイオEVハブ構想に基づくメアリーズビル、イーストリバティ、アンナ各工場の設備更新",
    "ok-mitsubishi-pci": "PCI Energy Solutionsの買収合意",
    "or-ntt-sunpower-2019": "ヒルズボロにあるSunPowerの建物と土地の取得",
    "pa-nippon-mon-valley-2025": "USスチール、雇用、地域への投資、地域社会への貢献でペンシルベニア州経済を支える",
    "ri-toray-cogeneration-2014": "Toray Plastics (America)、2基目のコージェネレーション発電設備を稼働",
    "sc-toray-moore-2014": "ムーアの先端材料・炭素繊維の製造拠点",
    "sd-etria-mitchell": "ETRIAに統合されたミッチェルのトナー製造事業",
    "tn-denso-maryville-2017": "メアリービルの電動化・安全システム関連の拡張",
    "tn-nttdata-nashville-2021": "ナッシュビルのデジタル・イノベーション＆デリバリーセンター",
    "tx-daikin-waller": "ダイキン・テキサス・テクノロジーパーク",
    "tx-toyota-sanantonio-drivetrain": "サンアントニオの駆動系部品の生産拡張",
    "UT-nippn-utahflour-2023": "Utah Flour Millingへの25%出資",
    "vt-omron-onlogic-2026": "OnLogicとその親会社Interlogicの買収合意に関するお知らせ",
    "va-ntt-va3-2016": "アッシュバーンのVA3データセンター",
    "wa-sekisui-aim-2019": "AIM Aerospaceグループの買収（ワシントン州の事業）",
    "wa-shreit-ivey-2024": "賃貸住宅「The Ivey on Boren」の持分取得",
    "wa-nlm-2023": "NLM Photonicsの戦略的ベンチャー資金調達ラウンド",
    "wv-toyota-hybrid-2025": "次世代ハイブリッド用トランスアクスルの組立ライン",
    "WI-kikkoman-jefferson-2024": "ジェファーソンのしょうゆ工場と10年間の投資計画",
    "WY-kawasaki-jcoal-demo-2023": "Dry Fork発電所／Integrated Test Centerでの固体吸収材によるCO2回収の実証",
  };

  // Entity names shown under a record. U.S. subsidiaries keep their legal
  // names; Japanese entities and explanatory words are given in Japanese.
  const FIRMS_JA = {
    "Hitachi Astemo Americas (now Astemo Americas)": "Hitachi Astemo Americas（現Astemo Americas）",
    "Kawasaki Heavy Industries / Japan Carbon Frontier Organization": "川崎重工業／カーボンフロンティア機構",
    "Tokyo Ohka Kogyo / Hamamatsu Photonics": "東京応化工業／浜松ホトニクス",
    "Toray Carbon Fibers America / Toray Industries": "Toray Carbon Fibers America／東レ",
    "TC Global Investments Americas LLC / Tokyo Century": "TC Global Investments Americas LLC／東京センチュリー",
    "NIPPN Corporation": "ニップン",
    "SEKISUI CHEMICAL": "積水化学工業",
    "Panasonic Corporation": "パナソニック株式会社",
    "Panasonic Energy": "パナソニック エナジー",
    "Blue Point (Mitsui, JERA, CF Industries)": "Blue Point（三井物産、JERA、CF Industries）",
    "NTT Communications": "NTTコミュニケーションズ",
    "NTT Communications / RagingWire": "NTTコミュニケーションズ／RagingWire",
    "NTT / RagingWire Data Centers": "NTT／RagingWire Data Centers",
    "Daikin / Goodman": "ダイキン工業／Goodman",
  };

  // City names as they appear in the ledger.
  const CITIES_JA = {
    "Huntsville": "ハンツビル",
    "Dutch Harbor / Unalaska": "ダッチハーバー／ウナラスカ",
    "Mesa": "メサ",
    "Scottsdale": "スコッツデール",
    "Blytheville": "ブライスビル",
    "San Jose": "サンノゼ",
    "Littleton": "リトルトン",
    "Stamford": "スタンフォード",
    "New Castle": "ニューキャッスル",
    "Washington": "ワシントン",
    "Miami (South Miami-Dade County)": "マイアミ（サウス・マイアミデイド郡）",
    "Miami": "マイアミ",
    "Gainesville": "ゲインズビル",
    "Pooler": "プーラー",
    "Honolulu": "ホノルル",
    "Idaho Falls": "アイダホフォールズ",
    "Itasca": "アイタスカ",
    "Princeton": "プリンストン",
    "Clinton": "クリントン",
    "De Soto": "デソト",
    "Berea": "ベレア",
    "Georgetown": "ジョージタウン",
    "Monhegan (offshore demonstration site)": "モンヒーガン（洋上実証サイト）",
    "Columbia": "コロンビア",
    "Westborough": "ウェストボロー",
    "Boston": "ボストン",
    "Southfield": "サウスフィールド",
    "York Township": "ヨーク・タウンシップ",
    "Plymouth": "プリマス",
    "West Point": "ウェストポイント",
    "Joplin": "ジョプリン",
    "Great Falls": "グレートフォールズ",
    "Lincoln": "リンカーン",
    "Reno": "リノ",
    "Lebanon / West Lebanon": "レバノン／ウェストレバノン",
    "Parsippany": "パーシッパニー",
    "Las Cruces": "ラスクルーセス",
    "Tonawanda": "トナワンダ",
    "Holly Springs": "ホリースプリングス",
    "Liberty": "リバティ",
    "West Fargo": "ウェストファーゴ",
    "Marysville (representative point; also East Liberty and Anna)": "メアリーズビル（代表地点。イーストリバティとアンナも含む）",
    "Norman": "ノーマン",
    "Hillsboro": "ヒルズボロ",
    "Mon Valley (Braddock / West Mifflin / Clairton)": "モンバレー（ブラドック／ウェストミフリン／クレアトン）",
    "North Kingstown": "ノースキングスタウン",
    "Moore": "ムーア",
    "Mitchell": "ミッチェル",
    "Maryville": "メアリービル",
    "Nashville": "ナッシュビル",
    "Waller": "ウォーラー",
    "San Antonio": "サンアントニオ",
    "South Burlington": "サウスバーリントン",
    "Ashburn": "アッシュバーン",
    "Seattle": "シアトル",
    "Buffalo": "バッファロー",
    "Jefferson": "ジェファーソン",
    "Gillette": "ジレット",
  };

  function valid(value) {
    return LANGS.includes(value) ? value : null;
  }
  function hashLang() {
    const match = location.hash.slice(1).split("&").map((part) => /^lang=(en|ja)$/i.exec(part)).find(Boolean);
    return match ? match[1].toLowerCase() : null;
  }
  function queryLang() {
    return valid(String(new URLSearchParams(location.search).get("lang") || "").toLowerCase());
  }
  function storedLang() {
    try { return valid(localStorage.getItem(STORE_KEY)); } catch (e) { return null; }
  }

  let lang = queryLang() || hashLang() || storedLang() || "en";
  // A language named in the hash stays in the hash while the app rewrites it.
  let langInHash = !queryLang() && !!hashLang();
  const listeners = [];

  function t(key, vars) {
    const table = STRINGS[lang];
    let text = table[key] ?? STRINGS.en[key] ?? key;
    if (vars) text = text.replace(/\{(\w+)\}/g, (m, name) => (vars[name] ?? m));
    return text;
  }
  // Plural forms: key_one / key_other.
  function tn(key, n, vars) {
    return t(key + (n === 1 ? "_one" : "_other"), Object.assign({ n }, vars));
  }

  /* Money arrives in U.S. dollar millions. English rounds billions to two
     decimals and millions to one; Japanese keeps the same precision in 億/万.
     style: "long" (sentences, totals), "short" (labels, ranking), "tick". */
  function money(m, style) {
    style = style || "long";
    const long = style === "long";
    if (m == null) return t(long ? "noStateTotal" : "notDisclosed");
    if (style === "tick" && m >= 100) m = Math.round(m);
    if (lang === "ja") return moneyJa(m, long);
    const billions = Math.abs(m) >= 1000;
    const text = billions ? (Math.round(m / 10) / 100).toFixed(2) : (Math.round(m * 10) / 10).toFixed(1).replace(/\.0$/, "");
    return "$" + text + (long ? (billions ? " billion" : " million") : (billions ? "B" : "M"));
  }
  function moneyJa(m, long) {
    const group = (n) => n.toLocaleString("ja-JP");
    if (Math.abs(m) >= 1000) {
      // $41.04 billion = 410.4億ドル: ten-million precision in both languages.
      const oku = Math.round(m / 10) / 10;
      return group(oku).replace(/\.0$/, "") + "億ドル";
    }
    const man = Math.round(m * 10) * 10; // 0.1 million = 10万
    if (man < 10000) return group(man) + "万ドル";
    if (!long) return String(Math.round(man) / 10000).replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "") + "億ドル";
    const oku = Math.floor(man / 10000);
    const rest = man % 10000;
    return oku + "億" + (rest ? group(rest) + "万" : "") + "ドル";
  }
  function qualified(q, amountText) {
    if (q === "at least") return t("atLeastAmount", { amount: amountText });
    if (q === "about") return t("aboutAmount", { amount: amountText });
    return amountText;
  }

  function stateName(code, english) {
    return lang === "ja" && STATES_JA[code] ? STATES_JA[code] : english;
  }
  function companyName(name) {
    return lang === "ja" && COMPANIES_JA[name] ? COMPANIES_JA[name][0] : name;
  }
  function companySortKey(name) {
    return lang === "ja" && COMPANIES_JA[name] ? COMPANIES_JA[name][1] : name;
  }
  // Search matches English and Japanese names, and readings typed in katakana.
  function companySearchText(name) {
    const ja = COMPANIES_JA[name];
    return ja ? ja[0] + " " + ja[1] : "";
  }
  function foldKana(text) {
    return String(text).toLocaleLowerCase().replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60));
  }
  function project(p) {
    return lang === "ja" && PROJECTS_JA[p.id] ? PROJECTS_JA[p.id] : p.project;
  }
  function firm(name) {
    return lang === "ja" && FIRMS_JA[name] ? FIRMS_JA[name] : name;
  }
  function city(name) {
    if (!name) return name;
    return lang === "ja" && CITIES_JA[name] ? CITIES_JA[name] : name;
  }
  function compare(a, b) {
    return a.localeCompare(b, lang === "ja" ? "ja" : "en");
  }

  // Hash helpers keep "#company=toyota&lang=ja" style links intact.
  function hashBase() {
    return location.hash.slice(1).split("&").filter((part) => !/^lang=(en|ja)$/i.test(part)).join("&");
  }
  function url(base) {
    const parts = [];
    if (base) parts.push(base);
    if (langInHash) parts.push("lang=" + lang);
    return location.pathname + location.search + (parts.length ? "#" + parts.join("&") : "");
  }

  function setMeta(selector, value) {
    const node = document.querySelector(selector);
    if (node) node.setAttribute("content", value);
  }
  function applyStatic(root) {
    root = root || document;
    document.documentElement.lang = lang;
    document.title = t("docTitle");
    setMeta('meta[name="description"]', t("metaDescription"));
    setMeta('meta[property="og:title"]', t("docTitle"));
    setMeta('meta[name="twitter:title"]', t("docTitle"));
    setMeta('meta[property="og:description"]', t("ogDescription"));
    setMeta('meta[name="twitter:description"]', t("ogDescription"));
    setMeta('meta[property="og:image:alt"]', t("ogImageAlt"));
    setMeta('meta[name="twitter:image:alt"]', t("ogImageAlt"));
    setMeta('meta[property="og:locale"]', lang === "ja" ? "ja_JP" : "en_US");
    root.querySelectorAll("[data-i18n]").forEach((node) => { node.textContent = t(node.dataset.i18n); });
    root.querySelectorAll("[data-i18n-html]").forEach((node) => { node.innerHTML = t(node.dataset.i18nHtml); });
    root.querySelectorAll("[data-i18n-attr]").forEach((node) => {
      for (const pair of node.dataset.i18nAttr.split(";")) {
        const [attr, key] = pair.split(":");
        if (attr && key) node.setAttribute(attr.trim(), t(key.trim()));
      }
    });
    const toggle = document.getElementById("lang-toggle");
    if (toggle) {
      const other = lang === "ja" ? "en" : "ja";
      toggle.textContent = t("langToggle");
      toggle.setAttribute("lang", other);
      toggle.title = t("langToggleTitle");
    }
  }

  function setLang(next, options) {
    next = valid(next);
    if (!next) return;
    options = options || {};
    if (options.persist) {
      try { localStorage.setItem(STORE_KEY, next); } catch (e) {}
    }
    if (options.fromToggle) {
      // Make the address shareable: ?lang=ja for Japanese, no parameter for English.
      const params = new URLSearchParams(location.search);
      if (next === "ja") params.set("lang", "ja"); else params.delete("lang");
      langInHash = false;
      const search = params.toString();
      const base = hashBase();
      history.replaceState(null, "", location.pathname + (search ? "?" + search : "") + (base ? "#" + base : ""));
    } else if (options.fromHash) {
      langInHash = true;
    }
    if (next === lang) return;
    lang = next;
    applyStatic();
    for (const fn of listeners) fn(lang);
  }

  window.I18N = {
    get lang() { return lang; },
    t, tn, money, qualified, stateName, companyName, companySortKey, companySearchText, foldKana,
    project, firm, city, compare, hashBase, hashLang, queryLang, url, applyStatic, setLang,
    onChange(fn) { listeners.push(fn); },
    // Exposed for the strings dump; not used by the page.
    tables: { STRINGS, STATES_JA, COMPANIES_JA, PROJECTS_JA, FIRMS_JA, CITIES_JA },
  };

  applyStatic();
  const toggle = document.getElementById("lang-toggle");
  if (toggle) {
    toggle.addEventListener("click", () => setLang(lang === "ja" ? "en" : "ja", { persist: true, fromToggle: true }));
  }
})();
