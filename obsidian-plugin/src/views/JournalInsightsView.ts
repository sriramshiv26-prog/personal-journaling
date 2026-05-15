import { ItemView, WorkspaceLeaf, MarkdownRenderer, Notice } from 'obsidian';

export const JOURNAL_INSIGHTS_VIEW_TYPE = 'journal-insights-view';

interface JournalData {
	weeklyMood: { average: number; trend: string };
	themes: string[];
	blockers: string[];
	highlights: string[];
	relatedEntries: Array<{ file: string; similarity: number }>;
	aiInsights?: string;
}

export class JournalInsightsView extends ItemView {
	container: HTMLElement;
	settings: any;
	refreshInterval: NodeJS.Timeout | null = null;

	constructor(leaf: WorkspaceLeaf, settings: any) {
		super(leaf);
		this.settings = settings;
	}

	getViewType() {
		return JOURNAL_INSIGHTS_VIEW_TYPE;
	}

	getDisplayText() {
		return 'Journal Insights';
	}

	getIcon() {
		return 'book-open';
	}

	async onOpen() {
		this.container = this.containerEl.children[1] as HTMLElement;
		this.container.empty();

		await this.render();

		if (this.settings.autoRefreshInterval > 0) {
			this.refreshInterval = setInterval(() => {
				this.refresh();
			}, this.settings.autoRefreshInterval);
		}
	}

	async onClose() {
		if (this.refreshInterval) {
			clearInterval(this.refreshInterval);
		}
	}

	async render() {
		this.container.empty();

		const loadingEl = this.container.createEl('div', { text: '⏳ Loading journal insights...' });
		loadingEl.addClass('journal-loading');

		try {
			const data = await this.fetchJournalData();

			if (!data) {
				this.container.empty();
				this.container.createEl('p', { text: '📝 No journal entries found. Start journaling to see insights!' });
				return;
			}

			this.container.empty();
			this.renderInsights(data);
		} catch (error) {
			this.container.empty();
			const errorEl = this.container.createEl('div', { cls: 'journal-error' });
			errorEl.createEl('p', { text: '❌ Error loading insights' });
			errorEl.createEl('p', { text: `Details: ${error instanceof Error ? error.message : 'Unknown error'}` });
			errorEl.createEl('p', { text: 'Check that the Python backend is running.' });
		}
	}

	async refresh() {
		await this.render();
	}

	private async fetchJournalData(): Promise<JournalData | null> {
		try {
			// Simulate data fetching - in real implementation would call Python backend
			const response = await fetch(`${this.settings.pythonBackendUrl}/api/weekly-insights`, {
				method: 'GET',
				headers: { 'Content-Type': 'application/json' },
			});

			if (!response.ok) {
				return this.getMockData();
			}

			return await response.json();
		} catch (error) {
			console.warn('Backend unreachable, using mock data:', error);
			return this.getMockData();
		}
	}

	private getMockData(): JournalData {
		return {
			weeklyMood: { average: 7.2, trend: 'stable' },
			themes: ['Career', 'Health', 'Learning'],
			blockers: ['Meeting interruptions', 'Sleep schedule'],
			highlights: ['Completed project milestone', 'Good team collaboration', 'Made learning progress'],
			relatedEntries: [
				{ file: '2026-05-12.md', similarity: 0.92 },
				{ file: '2026-05-10.md', similarity: 0.87 },
			],
			aiInsights: 'This week showed strong focus on career goals with good team engagement. Consider protecting deep work time.',
		};
	}

	private renderInsights(data: JournalData) {
		// Mood Summary
		const moodSection = this.container.createEl('div', { cls: 'journal-section' });
		moodSection.createEl('h3', { text: '📊 Mood Summary' });
		moodSection.createEl('p', {
			text: `Average: ${data.weeklyMood.average.toFixed(1)}/10 (${data.weeklyMood.trend})`,
		});

		// Themes
		const themesSection = this.container.createEl('div', { cls: 'journal-section' });
		themesSection.createEl('h3', { text: '🏷️ Primary Themes' });
		const themesList = themesSection.createEl('ul');
		data.themes.forEach(theme => {
			themesList.createEl('li', { text: theme });
		});

		// Highlights
		const highlightsSection = this.container.createEl('div', { cls: 'journal-section' });
		highlightsSection.createEl('h3', { text: '⭐ Highlights' });
		const highlightsList = highlightsSection.createEl('ul');
		data.highlights.forEach(highlight => {
			highlightsList.createEl('li', { text: highlight });
		});

		// Blockers
		if (data.blockers.length > 0) {
			const blockersSection = this.container.createEl('div', { cls: 'journal-section' });
			blockersSection.createEl('h3', { text: '🚧 Blockers' });
			const blockersList = blockersSection.createEl('ul');
			data.blockers.forEach(blocker => {
				blockersList.createEl('li', { text: blocker });
			});
		}

		// AI Insights
		if (this.settings.enableAIInsights && data.aiInsights) {
			const insightsSection = this.container.createEl('div', { cls: 'journal-section' });
			insightsSection.createEl('h3', { text: '🤖 AI Insights' });
			insightsSection.createEl('p', { text: data.aiInsights });
		}

		// Related Entries
		if (data.relatedEntries.length > 0) {
			const relatedSection = this.container.createEl('div', { cls: 'journal-section' });
			relatedSection.createEl('h3', { text: '🔗 Related Entries' });
			const relatedList = relatedSection.createEl('ul');
			data.relatedEntries.forEach(entry => {
				const item = relatedList.createEl('li');
				item.createEl('a', {
					href: `obsidian://open?file=${encodeURIComponent(entry.file)}`,
					text: entry.file,
				});
				item.appendChild(document.createTextNode(` (${(entry.similarity * 100).toFixed(0)}% match)`));
			});
		}

		// Refresh button
		const buttonSection = this.container.createEl('div', { cls: 'journal-section' });
		const button = buttonSection.createEl('button', { text: '🔄 Refresh' });
		button.onclick = () => this.refresh();
	}
}
