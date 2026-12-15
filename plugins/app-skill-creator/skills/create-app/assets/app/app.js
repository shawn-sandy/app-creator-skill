// @ts-check
// Generic one-page app: a searchable, filterable list built from two embedded JSON blocks.
// A skill changes app.config.json and its data, never this file.

/**
 * @typedef {Object} Item
 * @property {string} id
 * @property {string} title
 * @property {string} [summary]
 * @property {Record<string, string | number | boolean>} [fields]
 * @property {string[]} [tags]
 * @property {string} [url]
 * @property {boolean} [sample]
 */

/**
 * @typedef {Object} FieldDef
 * @property {string} key
 * @property {string} label
 */

/**
 * @typedef {Object} Guide
 * @property {string} [title]
 * @property {string[]} steps
 */

/**
 * @typedef {Object} Config
 * @property {string} appName
 * @property {string} itemNoun
 * @property {string} [itemNounPlural]
 * @property {FieldDef[]} [fields]
 * @property {string[]} [searchKeys]
 * @property {string} [filterKey]
 * @property {string} [emptyHint]
 * @property {Guide} [guide]
 * @property {string} dataSource
 * @property {string} generatedOn
 */

/**
 * @typedef {Object} Data
 * @property {Item[]} items
 */

(function () {
  /**
   * @param {string} id
   * @returns {HTMLElement}
   */
  function byId(id) {
    var node = document.getElementById(id);
    if (!node) throw new Error("missing element #" + id);
    return node;
  }

  /**
   * @param {string} tag
   * @param {string} [className]
   * @param {string} [text]
   * @returns {HTMLElement}
   */
  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  /** @type {Config} */
  var config = JSON.parse(byId("app-config").textContent || "{}");
  /** @type {Data} */
  var data = JSON.parse(byId("app-data").textContent || "{}");
  var items = Array.isArray(data.items) ? data.items : [];
  var fieldDefs = config.fields || [];
  var searchKeys = config.searchKeys || ["title", "summary", "tags"];
  var filterKey = config.filterKey || "tags";
  var noun = config.itemNoun || "item";
  var nounPlural = config.itemNounPlural || noun + "s";
  var storeKey = "app-skill:" + config.appName;

  /** @returns {{query: string, filter: string}} */
  function loadState() {
    try {
      var saved = JSON.parse(localStorage.getItem(storeKey) || "{}");
      return { query: String(saved.query || ""), filter: String(saved.filter || "") };
    } catch (err) {
      return { query: "", filter: "" };
    }
  }

  /** @param {{query: string, filter: string}} state */
  function saveState(state) {
    try {
      localStorage.setItem(storeKey, JSON.stringify(state));
    } catch (err) {
      // Storage can be blocked or full. The app works without it.
    }
  }

  /**
   * The value of one key on an item: a top-level key first, then its fields.
   * @param {Item} item
   * @param {string} key
   * @returns {string[]}
   */
  function valuesOf(item, key) {
    /** @type {unknown} */
    var value = /** @type {Record<string, unknown>} */ (/** @type {unknown} */ (item))[key];
    if (value === undefined && item.fields) value = item.fields[key];
    if (Array.isArray(value)) return value.map(String);
    if (value === undefined || value === null || value === "") return [];
    return [String(value)];
  }

  /**
   * Links come from data, so only plain web and mail links are rendered.
   * @param {string} url
   * @returns {boolean}
   */
  function safeUrl(url) {
    return /^(https?:\/\/|mailto:)/i.test(url);
  }

  /**
   * @param {Item} item
   * @returns {HTMLElement}
   */
  function card(item) {
    var node = el("article", "card");
    node.appendChild(el("h2", "", item.title));
    if (item.summary) node.appendChild(el("p", "summary", item.summary));

    var facts = el("dl", "facts");
    fieldDefs.forEach(function (def) {
      var value = valuesOf(item, def.key).join(", ");
      if (!value) return;
      facts.appendChild(el("dt", "", def.label));
      facts.appendChild(el("dd", "", value));
    });
    if (facts.childNodes.length) node.appendChild(facts);

    if (item.url && safeUrl(item.url)) {
      var link = /** @type {HTMLAnchorElement} */ (el("a", "", item.url));
      link.href = item.url;
      link.rel = "noopener noreferrer";
      link.target = "_blank";
      node.appendChild(link);
    }

    var pills = el("div", "pills");
    (item.tags || []).forEach(function (tag) {
      pills.appendChild(el("span", "pill", tag));
    });
    if (item.sample) pills.appendChild(el("span", "pill pill-sample", "Sample"));
    if (pills.childNodes.length) node.appendChild(pills);
    return node;
  }

  var state = loadState();
  var search = /** @type {HTMLInputElement} */ (byId("search"));
  var chips = byId("chips");
  var list = byId("list");
  var count = byId("count");
  var noMatch = byId("no-match");

  /** @type {string[]} */
  var filterValues = [];
  items.forEach(function (item) {
    valuesOf(item, filterKey).forEach(function (value) {
      if (filterValues.indexOf(value) === -1) filterValues.push(value);
    });
  });
  filterValues.sort();
  // With fewer than two values the chips are hidden, so a saved filter could not be cleared.
  if (filterValues.length < 2 || filterValues.indexOf(state.filter) === -1) state.filter = "";

  function render() {
    var query = state.query.trim().toLowerCase();
    var shown = items.filter(function (item) {
      if (state.filter && valuesOf(item, filterKey).indexOf(state.filter) === -1) return false;
      if (!query) return true;
      return searchKeys.some(function (key) {
        return valuesOf(item, key).join(" ").toLowerCase().indexOf(query) > -1;
      });
    });
    list.replaceChildren.apply(list, shown.map(card));
    count.textContent = shown.length + " " + (shown.length === 1 ? noun : nounPlural);
    noMatch.hidden = shown.length > 0;
    Array.prototype.forEach.call(chips.children, function (/** @type {HTMLElement} */ chip) {
      chip.setAttribute("aria-pressed", String(chip.dataset.value === state.filter));
    });
  }

  byId("sample-banner").hidden = config.dataSource !== "sample";

  // Optional how-to steps from the config. Shown whether or not there are items.
  if (config.guide && Array.isArray(config.guide.steps) && config.guide.steps.length) {
    if (config.guide.title) byId("guide-title").textContent = config.guide.title;
    var steps = byId("guide-steps");
    config.guide.steps.forEach(function (step) {
      steps.appendChild(el("li", "", String(step)));
    });
    byId("guide").hidden = false;
  }

  if (items.length === 0) {
    // No saved items: say how to add the first one. Sample items never stand in.
    byId("browse").hidden = true;
    var noItems = byId("no-items");
    noItems.textContent =
      "Nothing saved yet. " + (config.emptyHint || "Save your first " + noun + ", then run create app again.");
    noItems.hidden = false;
    return;
  }

  byId("search-label").textContent = "Search " + nounPlural;
  search.value = state.query;
  search.addEventListener("input", function () {
    state.query = search.value;
    saveState(state);
    render();
  });

  [""].concat(filterValues).forEach(function (value) {
    if (filterValues.length < 2) return;
    var chip = /** @type {HTMLButtonElement} */ (el("button", "chip", value || "All"));
    chip.type = "button";
    chip.dataset.value = value;
    chip.addEventListener("click", function () {
      state.filter = value;
      saveState(state);
      render();
    });
    chips.appendChild(chip);
  });
  chips.hidden = filterValues.length < 2;

  render();
})();
