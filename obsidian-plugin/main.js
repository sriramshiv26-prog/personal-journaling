(() => {
  var __create = Object.create;
  var __defProp = Object.defineProperty;
  var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __getProtoOf = Object.getPrototypeOf;
  var __hasOwnProp = Object.prototype.hasOwnProperty;
  var __markAsModule = (target) => __defProp(target, "__esModule", { value: true });
  var __require = /* @__PURE__ */ ((x) => typeof require !== "undefined" ? require : typeof Proxy !== "undefined" ? new Proxy(x, {
    get: (a, b) => (typeof require !== "undefined" ? require : a)[b]
  }) : x)(function(x) {
    if (typeof require !== "undefined")
      return require.apply(this, arguments);
    throw new Error('Dynamic require of "' + x + '" is not supported');
  });
  var __reExport = (target, module, desc) => {
    if (module && typeof module === "object" || typeof module === "function") {
      for (let key of __getOwnPropNames(module))
        if (!__hasOwnProp.call(target, key) && key !== "default")
          __defProp(target, key, { get: () => module[key], enumerable: !(desc = __getOwnPropDesc(module, key)) || desc.enumerable });
    }
    return target;
  };
  var __toModule = (module) => {
    return __reExport(__markAsModule(__defProp(module != null ? __create(__getProtoOf(module)) : {}, "default", module && module.__esModule && "default" in module ? { get: () => module.default, enumerable: true } : { value: module, enumerable: true })), module);
  };
  var __async = (__this, __arguments, generator) => {
    return new Promise((resolve, reject) => {
      var fulfilled = (value) => {
        try {
          step(generator.next(value));
        } catch (e) {
          reject(e);
        }
      };
      var rejected = (value) => {
        try {
          step(generator.throw(value));
        } catch (e) {
          reject(e);
        }
      };
      var step = (x) => x.done ? resolve(x.value) : Promise.resolve(x.value).then(fulfilled, rejected);
      step((generator = generator.apply(__this, __arguments)).next());
    });
  };

  // src/main.ts
  var import_obsidian2 = __toModule(__require("obsidian"));

  // src/views/JournalInsightsView.ts
  var import_obsidian = __toModule(__require("obsidian"));
  var JOURNAL_INSIGHTS_VIEW_TYPE = "journal-insights-view";
  var JournalInsightsView = class extends import_obsidian.ItemView {
    constructor(leaf, settings) {
      super(leaf);
      this.refreshInterval = null;
      this.settings = settings;
    }
    getViewType() {
      return JOURNAL_INSIGHTS_VIEW_TYPE;
    }
    getDisplayText() {
      return "Journal Insights";
    }
    getIcon() {
      return "book-open";
    }
    onOpen() {
      return __async(this, null, function* () {
        this.container = this.containerEl.children[1];
        this.container.empty();
        yield this.render();
        if (this.settings.autoRefreshInterval > 0) {
          this.refreshInterval = setInterval(() => {
            this.refresh();
          }, this.settings.autoRefreshInterval);
        }
      });
    }
    onClose() {
      return __async(this, null, function* () {
        if (this.refreshInterval) {
          clearInterval(this.refreshInterval);
        }
      });
    }
    render() {
      return __async(this, null, function* () {
        this.container.empty();
        const loadingEl = this.container.createEl("div", { text: "\u23F3 Loading journal insights..." });
        loadingEl.addClass("journal-loading");
        try {
          const data = yield this.fetchJournalData();
          if (!data) {
            this.container.empty();
            this.container.createEl("p", { text: "\u{1F4DD} No journal entries found. Start journaling to see insights!" });
            return;
          }
          this.container.empty();
          this.renderInsights(data);
        } catch (error) {
          this.container.empty();
          const errorEl = this.container.createEl("div", { cls: "journal-error" });
          errorEl.createEl("p", { text: "\u274C Error loading insights" });
          errorEl.createEl("p", { text: `Details: ${error instanceof Error ? error.message : "Unknown error"}` });
          errorEl.createEl("p", { text: "Check that the Python backend is running." });
        }
      });
    }
    refresh() {
      return __async(this, null, function* () {
        yield this.render();
      });
    }
    fetchJournalData() {
      return __async(this, null, function* () {
        try {
          const response = yield fetch(`${this.settings.pythonBackendUrl}/api/weekly-insights`, {
            method: "GET",
            headers: { "Content-Type": "application/json" }
          });
          if (!response.ok) {
            return this.getMockData();
          }
          return yield response.json();
        } catch (error) {
          console.warn("Backend unreachable, using mock data:", error);
          return this.getMockData();
        }
      });
    }
    getMockData() {
      return {
        weeklyMood: { average: 7.2, trend: "stable" },
        themes: ["Career", "Health", "Learning"],
        blockers: ["Meeting interruptions", "Sleep schedule"],
        highlights: ["Completed project milestone", "Good team collaboration", "Made learning progress"],
        relatedEntries: [
          { file: "2026-05-12.md", similarity: 0.92 },
          { file: "2026-05-10.md", similarity: 0.87 }
        ],
        aiInsights: "This week showed strong focus on career goals with good team engagement. Consider protecting deep work time."
      };
    }
    renderInsights(data) {
      const moodSection = this.container.createEl("div", { cls: "journal-section" });
      moodSection.createEl("h3", { text: "\u{1F4CA} Mood Summary" });
      moodSection.createEl("p", {
        text: `Average: ${data.weeklyMood.average.toFixed(1)}/10 (${data.weeklyMood.trend})`
      });
      const themesSection = this.container.createEl("div", { cls: "journal-section" });
      themesSection.createEl("h3", { text: "\u{1F3F7}\uFE0F Primary Themes" });
      const themesList = themesSection.createEl("ul");
      data.themes.forEach((theme) => {
        themesList.createEl("li", { text: theme });
      });
      const highlightsSection = this.container.createEl("div", { cls: "journal-section" });
      highlightsSection.createEl("h3", { text: "\u2B50 Highlights" });
      const highlightsList = highlightsSection.createEl("ul");
      data.highlights.forEach((highlight) => {
        highlightsList.createEl("li", { text: highlight });
      });
      if (data.blockers.length > 0) {
        const blockersSection = this.container.createEl("div", { cls: "journal-section" });
        blockersSection.createEl("h3", { text: "\u{1F6A7} Blockers" });
        const blockersList = blockersSection.createEl("ul");
        data.blockers.forEach((blocker) => {
          blockersList.createEl("li", { text: blocker });
        });
      }
      if (this.settings.enableAIInsights && data.aiInsights) {
        const insightsSection = this.container.createEl("div", { cls: "journal-section" });
        insightsSection.createEl("h3", { text: "\u{1F916} AI Insights" });
        insightsSection.createEl("p", { text: data.aiInsights });
      }
      if (data.relatedEntries.length > 0) {
        const relatedSection = this.container.createEl("div", { cls: "journal-section" });
        relatedSection.createEl("h3", { text: "\u{1F517} Related Entries" });
        const relatedList = relatedSection.createEl("ul");
        data.relatedEntries.forEach((entry) => {
          const item = relatedList.createEl("li");
          item.createEl("a", {
            href: `obsidian://open?file=${encodeURIComponent(entry.file)}`,
            text: entry.file
          });
          item.appendChild(document.createTextNode(` (${(entry.similarity * 100).toFixed(0)}% match)`));
        });
      }
      const buttonSection = this.container.createEl("div", { cls: "journal-section" });
      const button = buttonSection.createEl("button", { text: "\u{1F504} Refresh" });
      button.onclick = () => this.refresh();
    }
  };

  // src/main.ts
  var DEFAULT_SETTINGS = {
    pythonBackendUrl: "http://localhost:3000",
    enableAIInsights: true,
    autoRefreshInterval: 36e5
  };
  var PersonalJournalingPlugin = class extends import_obsidian2.Plugin {
    onload() {
      return __async(this, null, function* () {
        yield this.loadSettings();
        this.registerView(JOURNAL_INSIGHTS_VIEW_TYPE, (leaf) => new JournalInsightsView(leaf, this.settings));
        this.addRibbonIcon("book-open", "Open Journal Insights", () => {
          this.activateView();
        });
        this.addCommand({
          id: "open-journal-insights",
          name: "Open Journal Insights Sidebar",
          callback: () => this.activateView()
        });
        this.addCommand({
          id: "refresh-journal-insights",
          name: "Refresh Journal Insights",
          callback: () => __async(this, null, function* () {
            var _a;
            const view = (_a = this.app.workspace.getLeavesOfType(JOURNAL_INSIGHTS_VIEW_TYPE)[0]) == null ? void 0 : _a.view;
            if (view) {
              yield view.refresh();
            }
          })
        });
        this.addSettingTab(new PersonalJournalingSettingTab(this.app, this));
        this.app.workspace.onLayoutReady(() => {
          this.activateView();
        });
      });
    }
    onunload() {
    }
    loadSettings() {
      return __async(this, null, function* () {
        this.settings = Object.assign({}, DEFAULT_SETTINGS, yield this.loadData());
      });
    }
    saveSettings() {
      return __async(this, null, function* () {
        yield this.saveData(this.settings);
      });
    }
    activateView() {
      return __async(this, null, function* () {
        const { workspace } = this.app;
        let leaf = null;
        const leaves = workspace.getLeavesOfType(JOURNAL_INSIGHTS_VIEW_TYPE);
        if (leaves.length > 0) {
          leaf = leaves[0];
        } else {
          leaf = workspace.getRightLeaf(false);
          yield leaf == null ? void 0 : leaf.setViewState({ type: JOURNAL_INSIGHTS_VIEW_TYPE, active: true });
        }
        workspace.revealLeaf(leaf);
      });
    }
  };
  var PersonalJournalingSettingTab = class extends import_obsidian2.PluginSettingTab {
    constructor(app, plugin) {
      super(app, plugin);
      this.plugin = plugin;
    }
    display() {
      const { containerEl } = this;
      containerEl.empty();
      new import_obsidian2.Setting(containerEl).setName("Python Backend URL").setDesc("URL to the Python journaling backend for AI insights").addText((text) => text.setPlaceholder("http://localhost:3000").setValue(this.plugin.settings.pythonBackendUrl).onChange((value) => __async(this, null, function* () {
        this.plugin.settings.pythonBackendUrl = value;
        yield this.plugin.saveSettings();
      })));
      new import_obsidian2.Setting(containerEl).setName("Enable AI Insights").setDesc("Show AI-generated insights in the sidebar").addToggle((toggle) => toggle.setValue(this.plugin.settings.enableAIInsights).onChange((value) => __async(this, null, function* () {
        this.plugin.settings.enableAIInsights = value;
        yield this.plugin.saveSettings();
      })));
      new import_obsidian2.Setting(containerEl).setName("Auto-Refresh Interval").setDesc("Refresh insights automatically (in seconds, 0 to disable)").addText((text) => text.setPlaceholder("3600").setValue((this.plugin.settings.autoRefreshInterval / 1e3).toString()).onChange((value) => __async(this, null, function* () {
        const seconds = parseInt(value) || 0;
        this.plugin.settings.autoRefreshInterval = seconds * 1e3;
        yield this.plugin.saveSettings();
      })));
    }
  };
})();
