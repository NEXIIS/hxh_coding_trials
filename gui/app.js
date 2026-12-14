let currentLang = 'python';
let currentTrial = null;
let trials = [];
let levels = [];
let latestProgress = null;
let latestOverview = null;

function el(id) {
  return document.getElementById(id);
}

function waitForApi() {
  return new Promise((resolve) => {
    if (window.pywebview && window.pywebview.api) {
      resolve();
    } else {
      window.addEventListener('pywebviewready', resolve, { once: true });
    }
  });
}

async function init() {
  await waitForApi();
  trials = await window.pywebview.api.list_trials();
  levels = await window.pywebview.api.get_levels();
  latestProgress = await window.pywebview.api.get_progress();
  latestOverview = await window.pywebview.api.get_overview();

  renderProgressBars();
  renderTrialList();
  setupLangButtons();
  setupLessonToggle();
  setupTabs();
  setupNotes();
  setupLevelUpModal();
  el('run-btn').addEventListener('click', runCurrentTrial);

  if (trials.length > 0) {
    await selectTrial(trials[0].trial_num);
  }
}

/* ---------------- tabs ---------------- */

function setupTabs() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      el('tab-' + btn.dataset.tab).classList.add('active');
      if (btn.dataset.tab === 'about') {
        await renderAbout();
      }
    });
  });
}

/* ---------------- language selector ---------------- */

function setupLangButtons() {
  document.querySelectorAll('.lang-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      document.querySelectorAll('.lang-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      currentLang = btn.dataset.lang;
      renderTrialList();
      renderProgressBars();
      if (currentTrial !== null) {
        await loadSolutionIntoEditor(currentTrial);
      }
    });
  });
}

/* ---------------- progress bars ---------------- */

function renderProgressBars() {
  const container = el('progress-bars');
  container.innerHTML = '';
  ['python', 'c', 'java'].forEach((lang) => {
    const p = latestProgress[lang];
    const pct = p.total ? Math.round((p.passed_count / p.total) * 100) : 0;
    const row = document.createElement('div');
    row.className = 'progress-row';
    row.innerHTML =
      '<div class="progress-label"><span>' + lang + '</span><span>' +
      p.passed_count + '/' + p.total + '</span></div>' +
      '<div class="progress-track"><div class="progress-fill" style="width:' +
      pct + '%"></div></div>';
    container.appendChild(row);
  });
}

/* ---------------- trial list, grouped by level ---------------- */

function orderedTrialSequence() {
  // Mirrors checker.py's ordered_trial_sequence(): play order comes from
  // LEVELS' order, never from trial numbers themselves -- trial numbers
  // aren't always inserted in play order (Trials 20-22 sit in Level 5,
  // numbered higher than Trials 7-19 which play right after them).
  const seq = [];
  levels.forEach((level) => {
    level.trials.forEach((t) => seq.push(t));
  });
  return seq;
}

function isTrialLocked(trialNum) {
  const seq = orderedTrialSequence();
  const idx = seq.indexOf(trialNum);
  if (idx <= 0) return false;
  const prevTrial = seq[idx - 1];
  const passedSet = new Set(
    latestProgress ? latestProgress[currentLang].passed_trials : []
  );
  return !passedSet.has(prevTrial);
}

function renderTrialList() {
  const container = el('trial-list');
  container.innerHTML = '';
  const passedSet = new Set(
    latestProgress ? latestProgress[currentLang].passed_trials : []
  );
  const currentLevelNum = latestOverview
    ? latestOverview.per_language[currentLang].current_level
    : null;

  levels.forEach((level) => {
    const group = document.createElement('div');
    group.className = 'level-group';

    const levelTrials = trials.filter((t) => t.level === level.level);
    const allLocked = levelTrials.length > 0 && levelTrials.every((t) => isTrialLocked(t.trial_num));
    if (allLocked) group.classList.add('locked-group');
    if (level.level === currentLevelNum) group.classList.add('current-level');

    const header = document.createElement('div');
    header.className = 'level-group-header';
    header.innerHTML = '<span>Level ' + level.level + ': ' + level.name + '</span>' +
      (level.level === currentLevelNum ? '<span class="current-level-tag">current</span>' : '');
    group.appendChild(header);

    if (levelTrials.length === 0) {
      const note = document.createElement('div');
      note.className = 'level-empty-note';
      note.textContent = 'Coming soon';
      group.appendChild(note);
    } else {
      levelTrials.forEach((t) => {
        const locked = isTrialLocked(t.trial_num);
        const li = document.createElement('div');
        li.className = 'trial-item' + (t.trial_num === currentTrial ? ' selected' : '') +
          (locked ? ' locked' : '');

        const label = document.createElement('span');
        label.textContent = t.title;
        li.appendChild(label);

        if (passedSet.has(t.trial_num)) {
          const check = document.createElement('span');
          check.className = 'trial-check';
          check.textContent = '\u2713';
          li.appendChild(check);
        } else if (locked) {
          const lock = document.createElement('span');
          lock.className = 'trial-lock-icon';
          lock.textContent = '\u{1F512}';
          li.appendChild(lock);
        }

        li.addEventListener('click', () => selectTrial(t.trial_num));
        group.appendChild(li);
      });
    }

    container.appendChild(group);
  });
}

/* ---------------- selecting a trial / loading its content ---------------- */

async function selectTrial(trialNum) {
  currentTrial = trialNum;
  const trial = trials.find((t) => t.trial_num === trialNum);
  el('trial-title').textContent = trial.title;
  el('trial-narrative').textContent = trial.narrative;
  el('results').innerHTML = '';
  el('status').textContent = '';
  renderTrialList();
  await loadSolutionIntoEditor(trialNum);
}

async function loadSolutionIntoEditor(trialNum) {
  const res = await window.pywebview.api.get_solution(currentLang, trialNum);
  el('code-editor').value = res.ok ? res.code : ('# ' + res.error);
  renderLesson(res.lesson);
  applyLockedState(res.locked);
}

function applyLockedState(locked) {
  el('code-editor').disabled = !!locked;
  el('run-btn').disabled = !!locked;
  el('locked-banner').classList.toggle('hidden', !locked);
}

function renderLesson(text) {
  const box = el('lesson-box');
  box.classList.remove('collapsed');
  el('lesson-toggle').textContent = 'Hide';
  el('lesson-text').textContent = text || 'No lesson written for this one yet.';
}

function setupLessonToggle() {
  el('lesson-toggle').addEventListener('click', () => {
    const box = el('lesson-box');
    const collapsed = box.classList.toggle('collapsed');
    el('lesson-toggle').textContent = collapsed ? 'Show' : 'Hide';
  });
}

/* ---------------- running a trial ---------------- */

async function runCurrentTrial() {
  if (currentTrial === null) return;
  const btn = el('run-btn');
  btn.disabled = true;
  el('status').textContent = 'Running...';
  el('results').innerHTML = '';

  const code = el('code-editor').value;
  const result = await window.pywebview.api.save_and_run(currentLang, currentTrial, code);

  el('status').textContent = '';
  renderResult(result);

  latestProgress = await window.pywebview.api.get_progress();
  latestOverview = await window.pywebview.api.get_overview();
  renderProgressBars();
  renderTrialList();
  applyLockedState(result.locked && !result.ok);
  btn.disabled = !!(result.locked && !result.ok);

  if (result.ok && result.leveled_up) {
    showLevelUp(result.new_level, result.level_name);
  }
}

function renderResult(result) {
  const container = el('results');
  container.innerHTML = '';

  if (!result.ok) {
    const div = document.createElement('div');
    div.className = 'result-error';
    div.textContent = result.error;
    container.appendChild(div);
    return;
  }

  if (result.passed) {
    const div = document.createElement('div');
    div.className = 'result-pass';
    div.textContent = 'All ' + result.total +
      " check(s) passed. The examiner nods -- you're through to the next phase.";
    container.appendChild(div);
    return;
  }

  if (result.structural_note) {
    const note = document.createElement('div');
    note.className = 'result-fail';
    note.textContent = result.structural_note;
    container.appendChild(note);
  }

  result.cases.forEach((c) => {
    if (c.passed) return;
    const div = document.createElement('div');
    div.className = 'result-fail';
    let text = 'Case ' + c.index + ' failed\n';
    if (c.stdin) text += 'Input given: ' + JSON.stringify(c.stdin) + '\n';
    text += 'Expected: ' + JSON.stringify(c.expected) + '\n';
    text += 'Got:      ' + JSON.stringify(c.actual) + '\n';
    if (c.hint) text += 'Hint: ' + c.hint + '\n';
    if (c.stderr) text += 'Errors: ' + c.stderr + '\n';
    div.textContent = text;
    container.appendChild(div);
  });

  const summary = document.createElement('div');
  summary.style.color = '#8b93a7';
  summary.style.marginTop = '8px';
  summary.textContent = result.passed_count + '/' + result.total +
    ' checks passed -- try again.';
  container.appendChild(summary);
}

/* ---------------- level-up modal ---------------- */

function setupLevelUpModal() {
  el('level-up-close').addEventListener('click', hideLevelUp);
}

function showLevelUp(levelNum, levelName) {
  el('level-up-title').textContent = 'Level ' + levelNum + ': ' + levelName + ' complete';
  el('level-up-modal').classList.remove('hidden');
}

function hideLevelUp() {
  el('level-up-modal').classList.add('hidden');
}

/* ---------------- notes ---------------- */

function setupNotes() {
  renderNotes();
  el('note-add-btn').addEventListener('click', addNoteFromInput);
  el('note-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') addNoteFromInput();
  });
}

async function addNoteFromInput() {
  const input = el('note-input');
  const text = input.value.trim();
  if (!text) return;
  const res = await window.pywebview.api.add_note(text);
  if (res.ok) {
    input.value = '';
    await renderNotes();
  }
}

async function renderNotes() {
  const notes = await window.pywebview.api.list_notes();
  const list = el('notes-list');
  list.innerHTML = '';

  if (notes.length === 0) {
    const empty = document.createElement('li');
    empty.className = 'notes-empty';
    empty.textContent = 'No notes yet.';
    list.appendChild(empty);
    return;
  }

  notes.forEach((n) => {
    const li = document.createElement('li');
    li.className = 'note-item';

    const text = document.createElement('span');
    text.className = 'note-text';
    text.textContent = n.text;
    li.appendChild(text);

    const del = document.createElement('button');
    del.className = 'note-delete';
    del.textContent = '\u2715';
    del.addEventListener('click', async () => {
      await window.pywebview.api.delete_note(n.id);
      await renderNotes();
    });
    li.appendChild(del);

    list.appendChild(li);
  });
}

/* ---------------- about ---------------- */

async function renderAbout() {
  const overview = await window.pywebview.api.get_overview();
  const container = el('about-content');
  container.innerHTML = '';

  ['python', 'c', 'java'].forEach((lang) => {
    const info = overview.per_language[lang];
    const block = document.createElement('div');
    block.className = 'about-lang-block';
    block.innerHTML =
      '<div class="about-lang-name">' + lang + '</div>' +
      '<div class="about-lang-stat">Level ' + info.current_level + ' / ' + info.max_level + '</div>' +
      '<div class="about-lang-stat">' + info.passed_count + '/' + info.total_trials + ' trials passed</div>';
    container.appendChild(block);
  });

  const roadmapTitle = document.createElement('div');
  roadmapTitle.className = 'about-lang-name';
  roadmapTitle.style.marginTop = '10px';
  roadmapTitle.textContent = 'Roadmap (' + currentLang + ')';
  container.appendChild(roadmapTitle);

  const currentLvl = overview.per_language[currentLang].current_level;
  overview.levels.forEach((lvl) => {
    const row = document.createElement('div');
    let state = 'future';
    if (lvl.level < currentLvl) state = 'done';
    else if (lvl.level === currentLvl) state = 'current';
    row.className = 'about-roadmap-item ' + state;
    const status = lvl.trial_count > 0 ? lvl.trial_count + ' trial(s)' : 'coming soon';
    row.innerHTML = '<span>' + lvl.level + '. ' + lvl.name + '</span><span>' + status + '</span>';
    container.appendChild(row);
  });
}

init();
