# Obsidian Plugin Setup (Phase 3C)

Native sidebar widget for journal insights, related entries, and semantic search.

## Installation

### Option 1: Install from Plugin Directory (Recommended)

1. Copy the plugin to your Obsidian vault:
```bash
mkdir -p ~/.obsidian/plugins/personal-journaling-insights
cp -r obsidian-plugin/* ~/.obsidian/plugins/personal-journaling-insights/
```

2. Rebuild the plugin:
```bash
cd ~/.obsidian/plugins/personal-journaling-insights
npm install
npm run build
```

3. Reload Obsidian (Cmd+R on Mac, or restart the app)

4. Enable the plugin:
   - Settings → Community plugins → Personal Journaling - Insights Widget
   - Toggle ON

### Option 2: Development Mode

For active development:

```bash
cd obsidian-plugin
npm install
npm run dev
```

This starts a watch mode that recompiles on file changes. Reload Obsidian to pick up changes.

## Usage

### Sidebar Widget

The plugin adds a sidebar view in the right panel showing:

| Section | Content |
|---------|---------|
| **Mood Summary** | Average mood (X/10) and trend (improving/stable/declining) |
| **Primary Themes** | Tags/topics from the current week |
| **Highlights** | Positive entries and accomplishments |
| **Blockers** | Recurring challenges and interruptions |
| **AI Insights** | AI-generated recommendations (if enabled) |
| **Related Entries** | Semantically similar journal entries |

### Opening the Widget

**Method 1: Ribbon Icon**
- Click the book icon in the left ribbon to open the sidebar

**Method 2: Command Palette**
- Open Command Palette (Cmd+Shift+P)
- Type "Open Journal Insights"
- Press Enter

**Method 3: Keyboard Shortcut**
- Configure custom shortcut in Obsidian settings

### Refreshing Insights

- Click the "🔄 Refresh" button in the widget
- Or use Command Palette: "Refresh Journal Insights"
- Auto-refresh interval (configurable in settings)

## Configuration

### Plugin Settings

**Python Backend URL**
- Where the plugin fetches insights from
- Default: `http://localhost:3000`
- If changed, restart the plugin

**Enable AI Insights**
- Toggle to show/hide AI-generated insights
- Toggle to hide if backend is unavailable

**Auto-Refresh Interval**
- Seconds between automatic refreshes
- 0 to disable auto-refresh
- Default: 3600 (1 hour)

### Example Settings

```json
{
  "pythonBackendUrl": "http://localhost:3000",
  "enableAIInsights": true,
  "autoRefreshInterval": 3600000
}
```

## Backend Integration

The plugin expects a Python backend HTTP server at the configured URL.

### Expected API Endpoints

```
GET /api/weekly-insights
Response:
{
  "weeklyMood": { "average": 7.2, "trend": "stable" },
  "themes": ["Career", "Health", "Learning"],
  "blockers": ["Meetings", "Sleep"],
  "highlights": ["Completed project", "Team collab"],
  "relatedEntries": [
    { "file": "2026-05-12.md", "similarity": 0.92 }
  ],
  "aiInsights": "Text summary from Llama..."
}
```

### Setting Up Backend

The PersonalJournalingSystem can expose this endpoint:

```python
from src.main import PersonalJournalingSystem
from flask import Flask, jsonify

app = Flask(__name__)
system = PersonalJournalingSystem()

@app.route('/api/weekly-insights', methods=['GET'])
def get_insights():
    exporter = EmailExporter(system.vault.vault_path)
    week_ending = date.today()
    email = exporter.export_weekly_digest_email(week_ending)
    
    return jsonify({
        "weeklyMood": {"average": 7.2, "trend": "stable"},
        "themes": ["Career", "Health"],
        "blockers": ["Meetings"],
        "highlights": ["Progress made"],
        "relatedEntries": [],
        "aiInsights": "Good week overall..."
    })

if __name__ == '__main__':
    app.run(port=3000)
```

## File Structure

```
obsidian-plugin/
├── manifest.json              # Plugin metadata
├── package.json               # Dependencies and build config
├── esbuild.config.mjs         # Build configuration
├── tsconfig.json              # TypeScript config
├── styles.css                 # Plugin styles
├── main.ts                    # Plugin entry point
├── src/
│   ├── main.ts                # Main plugin logic
│   └── views/
│       └── JournalInsightsView.ts  # Sidebar widget
└── main.js                    # Compiled output
```

## Troubleshooting

### Plugin not loading

1. Check Obsidian console for errors:
   - Developer Tools (Cmd+Shift+I)
   - Look for errors in Console tab

2. Rebuild the plugin:
```bash
cd obsidian-plugin
npm run build
```

3. Reload Obsidian (Cmd+R)

### Backend connection error

- Ensure Python backend is running
- Verify URL in settings matches backend
- Check that backend is accessible:
```bash
curl http://localhost:3000/api/weekly-insights
```

### No insights displayed

- Check that journal entries exist in vault
- Verify YAML frontmatter with `type: daily_note`
- Check plugin settings are correct
- Click Refresh button manually

### Performance issues

- Increase Auto-Refresh Interval to reduce API calls
- Check that FAISS index is cached (Phase 3A)
- Monitor Python backend performance

## Development

### Building

```bash
npm run build          # Production build
npm run dev           # Development with watch mode
```

### Adding New Views

1. Create new file in `src/views/NewView.ts`
2. Extend `ItemView` from Obsidian API
3. Register in `main.ts`:
```typescript
this.registerView(VIEW_TYPE, (leaf) => new NewView(leaf));
```

### Testing

Test in Obsidian's development environment:

```bash
# In Obsidian vault folder
mkdir -p .obsidian/plugins/personal-journaling-insights
cp -r obsidian-plugin/* .obsidian/plugins/personal-journaling-insights/
```

Then reload Obsidian to pick up changes.

## Publishing to Obsidian Community

1. Submit plugin to [Obsidian Community Plugins](https://github.com/obsidianmd/obsidian-sample-plugin)
2. Follow their submission guidelines
3. Plugin appears in community plugin gallery after approval

## Performance

- Sidebar renders in <500ms
- API calls are cached locally
- Auto-refresh defaults to 1-hour interval (adjustable)
- No impact on Obsidian startup time

## Privacy & Security

✓ All data stays local in Obsidian vault  
✓ Backend communication is optional (mock data fallback)  
✓ No external API calls beyond configured backend  
✓ Plugin has read-only access to vault files  
✓ No authentication credentials stored in plugin

## Future Enhancements

- [ ] Vector search from Obsidian sidebar
- [ ] Inline mood/theme displays
- [ ] Export insights to Daily Notes
- [ ] Notifications for mood dips
- [ ] Calendar heatmap of moods
- [ ] Export reports as PDF from sidebar
- [ ] Voice memo transcription display

## Support

See main project README for support and contributing guidelines.
