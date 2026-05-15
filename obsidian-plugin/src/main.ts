import { App, Plugin, PluginSettingTab, Setting, ItemView, WorkspaceLeaf } from 'obsidian';
import { JournalInsightsView, JOURNAL_INSIGHTS_VIEW_TYPE } from './views/JournalInsightsView';

interface PersonalJournalingSettings {
	pythonBackendUrl: string;
	enableAIInsights: boolean;
	autoRefreshInterval: number;
}

const DEFAULT_SETTINGS: PersonalJournalingSettings = {
	pythonBackendUrl: 'http://localhost:3000',
	enableAIInsights: true,
	autoRefreshInterval: 3600000,
}

export default class PersonalJournalingPlugin extends Plugin {
	settings: PersonalJournalingSettings;

	async onload() {
		await this.loadSettings();

		// Register views
		this.registerView(
			JOURNAL_INSIGHTS_VIEW_TYPE,
			(leaf) => new JournalInsightsView(leaf, this.settings)
		);

		// Add ribbon icon to open sidebar
		this.addRibbonIcon('book-open', 'Open Journal Insights', () => {
			this.activateView();
		});

		// Add commands
		this.addCommand({
			id: 'open-journal-insights',
			name: 'Open Journal Insights Sidebar',
			callback: () => this.activateView(),
		});

		this.addCommand({
			id: 'refresh-journal-insights',
			name: 'Refresh Journal Insights',
			callback: async () => {
				const view = this.app.workspace.getLeavesOfType(JOURNAL_INSIGHTS_VIEW_TYPE)[0]?.view as JournalInsightsView;
				if (view) {
					await view.refresh();
				}
			},
		});

		// Add settings tab
		this.addSettingTab(new PersonalJournalingSettingTab(this.app, this));

		// Activate view on startup
		this.app.workspace.onLayoutReady(() => {
			this.activateView();
		});
	}

	onunload() {
	}

	async loadSettings() {
		this.settings = Object.assign({}, DEFAULT_SETTINGS, await this.loadData());
	}

	async saveSettings() {
		await this.saveData(this.settings);
	}

	async activateView() {
		const { workspace } = this.app;

		let leaf: WorkspaceLeaf | null = null;
		const leaves = workspace.getLeavesOfType(JOURNAL_INSIGHTS_VIEW_TYPE);

		if (leaves.length > 0) {
			leaf = leaves[0];
		} else {
			leaf = workspace.getRightLeaf(false);
			await leaf?.setViewState({ type: JOURNAL_INSIGHTS_VIEW_TYPE, active: true });
		}

		workspace.revealLeaf(leaf!);
	}
}

class PersonalJournalingSettingTab extends PluginSettingTab {
	plugin: PersonalJournalingPlugin;

	constructor(app: App, plugin: PersonalJournalingPlugin) {
		super(app, plugin);
		this.plugin = plugin;
	}

	display(): void {
		const { containerEl } = this;

		containerEl.empty();

		new Setting(containerEl)
			.setName('Python Backend URL')
			.setDesc('URL to the Python journaling backend for AI insights')
			.addText(text => text
				.setPlaceholder('http://localhost:3000')
				.setValue(this.plugin.settings.pythonBackendUrl)
				.onChange(async (value) => {
					this.plugin.settings.pythonBackendUrl = value;
					await this.plugin.saveSettings();
				}));

		new Setting(containerEl)
			.setName('Enable AI Insights')
			.setDesc('Show AI-generated insights in the sidebar')
			.addToggle(toggle => toggle
				.setValue(this.plugin.settings.enableAIInsights)
				.onChange(async (value) => {
					this.plugin.settings.enableAIInsights = value;
					await this.plugin.saveSettings();
				}));

		new Setting(containerEl)
			.setName('Auto-Refresh Interval')
			.setDesc('Refresh insights automatically (in seconds, 0 to disable)')
			.addText(text => text
				.setPlaceholder('3600')
				.setValue((this.plugin.settings.autoRefreshInterval / 1000).toString())
				.onChange(async (value) => {
					const seconds = parseInt(value) || 0;
					this.plugin.settings.autoRefreshInterval = seconds * 1000;
					await this.plugin.saveSettings();
				}));
	}
}
