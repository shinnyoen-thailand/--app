<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>お施餓鬼・法要管理表</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --card: #ffffff;
      --text: #222;
      --muted: #666;
      --border: #dcdfe6;
      --accent: #2f6f5e;
      --accent-soft: #e8f3ef;
      --goma: #b84a27;
      --goma-soft: #fdf0ec;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 12px;
      padding-bottom: 48px;
    }
    h1 {
      font-size: 1.25rem;
      margin: 4px 0 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .saved-badge {
      font-size: 0.72rem;
      font-weight: normal;
      color: var(--accent);
      background: var(--accent-soft);
      padding: 3px 8px;
      border-radius: 999px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
      margin-bottom: 12px;
    }
    .card h2 {
      font-size: 0.98rem;
      margin: 0 0 10px;
    }
    .row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }
    select, input[type="number"], textarea, button {
      font-size: 16px;
      border-radius: 8px;
      border: 1px solid var(--border);
    }
    select, button {
      padding: 6px 10px;
      background: #fff;
    }
    button.primary {
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
      cursor: pointer;
    }
    textarea {
      width: 100%;
      padding: 8px;
      min-height: 84px;
      margin-bottom: 8px;
    }
    .chip-group {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 5px 10px;
      border: 1px solid var(--border);
      border-radius: 999px;
      background: #fff;
      font-size: 0.88rem;
      cursor: pointer;
      user-select: none;
    }
    .chip.active {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 600;
    }
    .chip.goma.active {
      background: var(--goma-soft);
      border-color: var(--goma);
      color: var(--goma);
    }
    .table-wrap {
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      border: 1px solid var(--border);
      border-radius: 8px;
    }
    table {
      border-collapse: collapse;
      width: max-content;
      min-width: 100%;
      font-size: 0.88rem;
    }
    th, td {
      border: 1px solid var(--border);
      padding: 6px 8px;
      text-align: center;
      white-space: nowrap;
      background: #fff;
    }
    th {
      background: #f2f4f7;
      font-weight: 600;
    }
    th.sticky, td.sticky {
      position: sticky;
      left: 0;
      z-index: 2;
      background: #f8f9fb;
      text-align: left;
      font-weight: 600;
      border-right: 2px solid #cbd1da;
    }
    td input[type="number"] {
      width: 96px;
      padding: 4px 6px;
      text-align: right;
      border: 1px solid #d5dae2;
      border-radius: 6px;
    }
    .summary-num {
      font-size: 1.2rem;
      font-weight: 700;
      color: var(--accent);
    }
    .muted {
      color: var(--muted);
      font-size: 0.8rem;
    }
    details summary {
      cursor: pointer;
      font-weight: 600;
      font-size: 0.95rem;
    }
    .settings-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
      margin-top: 10px;
    }
    @media (min-width: 640px) {
      .settings-grid { grid-template-columns: 1fr 1fr; }
    }
  </style>
</head>
<body>
  <h1>
    <span>🙏 お施餓鬼・法要管理表</span>
    <span class="saved-badge" id="saveBadge">自動保存ON</span>
  </h1>

  <!-- 1. 月の選択 -->
  <div class="card">
    <h2>📅 比較する月（複数選択OK）</h2>
    <div class="chip-group" id="compareMonthChips"></div>
  </div>

  <!-- 2. 比較サマリー（歓喜・お護摩・合計） -->
  <div class="card">
    <h2>📊 選択月の確認（歓喜・お護摩・合計）</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>月</th>
            <th>歓喜</th>
            <th>お護摩（法要）</th>
            <th>合計金額</th>
          </tr>
        </thead>
        <tbody id="summaryBody"></tbody>
      </table>
    </div>
  </div>

  <!-- 3. 比較マトリクス -->
  <div class="card">
    <h2>🔍 比較表（縦：お名前 ／ 横：月 × 法要）</h2>
    <p class="muted" style="margin:0 0 8px;">左端のお名前は横スクロールしても固定されます（単位: THB）。</p>
    <div class="table-wrap">
      <table id="compareTable"></table>
    </div>
  </div>

  <!-- 4. 入力・編集エリア -->
  <div class="card">
    <div class="row" style="justify-content: space-between; margin-bottom: 10px;">
      <h2 style="margin:0;">✏️ 入力・編集する月</h2>
      <select id="targetMonthSelect"></select>
    </div>

    <div class="row" style="margin-bottom: 12px;">
      <label class="chip" id="kankiChip">
        <input type="checkbox" id="kankiCheck" style="margin:0;" />
        ✨ この月の「歓喜」完了
      </label>
    </div>

    <div style="margin-bottom: 12px;">
      <div style="font-size:0.88rem; font-weight:600; margin-bottom:6px;">🔥 お護摩を申し込んだ法要</div>
      <div class="chip-group" id="gomaGroup"></div>
    </div>

    <div class="table-wrap">
      <table id="editTable"></table>
    </div>

    <div class="row" style="justify-content: space-between; margin-top: 10px;">
      <span class="muted">入力すると即座にこのスマホへ自動保存されます</span>
      <span>合計: <span class="summary-num" id="targetTotal">0 THB</span></span>
    </div>
  </div>

  <!-- 5. 項目設定 -->
  <div class="card">
    <details>
      <summary>⚙️ 項目の設定（お名前・法要名の編集）</summary>
      <div class="settings-grid">
        <div>
          <label style="font-size:0.88rem; font-weight:600;">施餓鬼する方（1行に1名）</label>
          <textarea id="peopleInput"></textarea>
          <button class="primary" id="savePeopleBtn">名前リストを反映</button>
        </div>
        <div>
          <label style="font-size:0.88rem; font-weight:600;">法要名（1行に1つ）</label>
          <textarea id="eventsInput"></textarea>
          <button class="primary" id="saveEventsBtn">法要リストを反映</button>
        </div>
      </div>
    </details>
  </div>

  <script>
    const STORAGE_KEY = "segaki_manager_v1";

    function buildMonths() {
      const list = [];
      for (let y = 2026; y <= 2027; y++) {
        for (let m = 1; m <= 12; m++) {
          list.push(`${y}-${String(m).padStart(2, "0")}`);
        }
      }
      return list;
    }

    const ALL_MONTHS = buildMonths();

    const defaultData = {
      people: ["ご先祖様", "〇〇家"],
      events: ["月次法要", "お盆", "お彼岸"],
      compareMonths: ["2026-11", "2026-12"],
      targetMonth: "2026-12",
      records: {}
    };

    function loadData() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return structuredClone(defaultData);
        const parsed = JSON.parse(raw);
        return { ...structuredClone(defaultData), ...parsed };
      } catch {
        return structuredClone(defaultData);
      }
    }

    let state = loadData();

    function saveData() {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      const badge = document.getElementById("saveBadge");
      const now = new Date();
      badge.textContent = `保存済 ${now.getHours()}:${String(now.getMinutes()).padStart(2, "0")}`;
    }

    function ensureMonth(mKey) {
      if (!state.records[mKey]) {
        state.records[mKey] = { kanki: false, goma: {}, matrix: {} };
      }
      const rec = state.records[mKey];
      rec.goma ||= {};
      rec.matrix ||= {};
      return rec;
    }

    function getAmount(mKey, person, ev) {
      const v = ensureMonth(mKey).matrix?.[person]?.[ev];
      return Number(v) || 0;
    }

    function setAmount(mKey, person, ev, val) {
      const rec = ensureMonth(mKey);
      rec.matrix[person] ||= {};
      rec.matrix[person][ev] = Number(val) || 0;
      saveData();
    }

    function renderCompareChips() {
      const wrap = document.getElementById("compareMonthChips");
      wrap.innerHTML = "";
      ALL_MONTHS.forEach(m => {
        const active = state.compareMonths.includes(m);
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip" + (active ? " active" : "");
        btn.textContent = m;
        btn.onclick = () => {
          if (state.compareMonths.includes(m)) {
            state.compareMonths = state.compareMonths.filter(x => x !== m);
          } else {
            state.compareMonths.push(m);
            state.compareMonths.sort();
          }
          saveData();
          renderAll();
        };
        wrap.appendChild(btn);
      });
    }

    function renderSummary() {
      const tbody = document.getElementById("summaryBody");
      tbody.innerHTML = "";
      const months = state.compareMonths;
      if (!months.length) {
        tbody.innerHTML = `<tr><td colspan="4" class="muted">上のボタンから月を選んでください</td></tr>`;
        return;
      }
      months.forEach(m => {
        const rec = ensureMonth(m);
        const gomaDone = state.events.filter(ev => rec.goma[ev]);
        let total = 0;
        state.people.forEach(p => {
          state.events.forEach(ev => { total += getAmount(m, p, ev); });
        });
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${m}</td>
          <td>${rec.kanki ? "✅" : "—"}</td>
          <td>${gomaDone.length ? gomaDone.join("、") : "なし"}</td>
          <td style="text-align:right; font-weight:600;">${total.toLocaleString()} THB</td>
        `;
        tbody.appendChild(tr);
      });
    }

    function renderCompareTable() {
      const table = document.getElementById("compareTable");
      const months = state.compareMonths;
      if (!months.length) {
        table.innerHTML = `<tr><td class="muted">月を選択するとここに比較表が表示されます</td></tr>`;
        return;
      }
      let thead = `<thead><tr><th class="sticky">お名前</th>`;
      months.forEach(m => {
        state.events.forEach(ev => {
          thead += `<th>${m}<br><span style="font-weight:400;font-size:0.78rem;">${ev}</span></th>`;
        });
      });
      thead += `</tr></thead>`;

      let tbody = `<tbody>`;
      state.people.forEach(p => {
        tbody += `<tr><td class="sticky">${p}</td>`;
        months.forEach(m => {
          state.events.forEach(ev => {
            const val = getAmount(m, p, ev);
            tbody += `<td style="text-align:right; color:${val ? '#222' : '#aaa'};">${val ? val.toLocaleString() : '—'}</td>`;
          });
        });
        tbody += `</tr>`;
      });
      tbody += `</tbody>`;
      table.innerHTML = thead + tbody;
    }

    function renderTargetSelect() {
      const sel = document.getElementById("targetMonthSelect");
      sel.innerHTML = "";
      ALL_MONTHS.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = m;
        if (m === state.targetMonth) opt.selected = true;
        sel.appendChild(opt);
      });
      sel.onchange = () => {
        state.targetMonth = sel.value;
        saveData();
        renderEditor();
      };
    }

    function renderEditor() {
      const m = state.targetMonth;
      const rec = ensureMonth(m);

      const kankiCheck = document.getElementById("kankiCheck");
      const kankiChip = document.getElementById("kankiChip");
      kankiCheck.checked = !!rec.kanki;
      kankiChip.classList.toggle("active", !!rec.kanki);
      kankiCheck.onchange = () => {
        rec.kanki = kankiCheck.checked;
        kankiChip.classList.toggle("active", !!rec.kanki);
        saveData();
        renderSummary();
      };

      const gomaGroup = document.getElementById("gomaGroup");
      gomaGroup.innerHTML = "";
      state.events.forEach(ev => {
        const active = !!rec.goma[ev];
        const label = document.createElement("label");
        label.className = "chip goma" + (active ? " active" : "");
        const cb = document.createElement("input");
        cb.type = "checkbox";
        cb.checked = active;
        cb.style.margin = "0";
        cb.onchange = () => {
          rec.goma[ev] = cb.checked;
          label.classList.toggle("active", cb.checked);
          saveData();
          renderSummary();
        };
        label.appendChild(cb);
        label.appendChild(document.createTextNode(ev));
        gomaGroup.appendChild(label);
      });

      const table = document.getElementById("editTable");
      let thead = `<thead><tr><th class="sticky">お名前</th>`;
      state.events.forEach(ev => { thead += `<th>${ev}</th>`; });
      thead += `</tr></thead>`;
      table.innerHTML = thead;

      const tbody = document.createElement("tbody");
      state.people.forEach(p => {
        const tr = document.createElement("tr");
        const tdName = document.createElement("td");
        tdName.className = "sticky";
        tdName.textContent = p;
        tr.appendChild(tdName);

        state.events.forEach(ev => {
          const td = document.createElement("td");
          const input = document.createElement("input");
          input.type = "number";
          input.min = "0";
          input.step = "50";
          input.value = getAmount(m, p, ev) || "";
          input.placeholder = "0";
          input.oninput = () => {
            setAmount(m, p, ev, input.value);
            updateTotalAndComparisons();
          };
          td.appendChild(input);
          tr.appendChild(td);
        });
        tbody.appendChild(tr);
      });
      table.appendChild(tbody);

      updateTotalAndComparisons(false);
    }

    function updateTotalAndComparisons(withTables = true) {
      const m = state.targetMonth;
      let total = 0;
      state.people.forEach(p => {
        state.events.forEach(ev => { total += getAmount(m, p, ev); });
      });
      document.getElementById("targetTotal").textContent = `${total.toLocaleString()} THB`;
      if (withTables) {
        renderSummary();
        renderCompareTable();
      }
    }

    function renderSettings() {
      document.getElementById("peopleInput").value = state.people.join("\n");
      document.getElementById("eventsInput").value = state.events.join("\n");
    }

    document.getElementById("savePeopleBtn").onclick = () => {
      const list = document.getElementById("peopleInput").value
        .split(/\r?\n/).map(s => s.trim()).filter(Boolean);
      if (!list.length) return;
      state.people = list;
      saveData();
      renderAll();
    };

    document.getElementById("saveEventsBtn").onclick = () => {
      const list = document.getElementById("eventsInput").value
        .split(/\r?\n/).map(s => s.trim()).filter(Boolean);
      if (!list.length) return;
      state.events = list;
      saveData();
      renderAll();
    };

    function renderAll() {
      renderCompareChips();
      renderSummary();
      renderCompareTable();
      renderTargetSelect();
      renderEditor();
      renderSettings();
    }

    renderAll();
  </script>
</body>
</html>
