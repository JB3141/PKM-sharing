# Future Ideas & Enhancements

Ideas for future polish and integrations. Review after 2-3 weeks of usage.

**Last Updated:** 2025-11-12

---

## Usage-Based Review Plan

**Timeline:** After 2-3 weeks of active use

**Questions to Answer:**
- Which sources do I actually use? (Check with `pkm stats`)
- What's missing from my workflow?
- What's too manual/annoying?
- What content do I capture outside this system?

**Then:** Prioritize from the lists below based on actual usage patterns.

---

## Worth Considering

### 1. RSS Feeds Integration

**Description:** Auto-import blog posts from RSS feeds

**Why it could be valuable:**
- Many quality blogs/substacks have RSS but no email newsletter
- Catch posts from writers you follow without checking manually
- Examples: Marginal Revolution, Astral Codex Ten, etc.

**How it would work:**
- Point to OPML file (list of RSS feeds)
- Daily/weekly check for new posts
- Auto-save to Readwise or directly to `articles/`

**Decision criteria:** If you follow 5+ blogs that aren't in Readwise already, worth building. Otherwise skip.

**Effort:** Low-Medium
**Priority:** TBD after usage review

---

### 2. Shareable PKM Template

**Description:** Strip actual data from PKM system to create shareable template

**What would be included:**
- All scripts and automation (sync scripts, voice memos, etc.)
- Directory structure and schema
- Documentation (README, setup guides)
- Configuration templates
- Example files showing data structure

**What would be excluded:**
- Personal content (articles, books, highlights, tweets, voice memos)
- API tokens and credentials
- Specific personal metadata

**Why it could be valuable:**
- Share the PKM system structure with others
- Help others set up similar workflows
- Demonstrate the architecture without exposing personal data
- Create template for future instances

**How it would work:**
- Script to create sanitized copy
- Replace actual content with example/template content
- Keep all automation and structure intact
- Include setup instructions for new users

**Effort:** Medium (need careful data filtering, documentation)
**Priority:** TBD - depends on desire to share publicly
**Status:** Requested 2025-11-14 via voice memo

---

### 3. Weekly Digest Email

**Description:** Sunday email tracking your knowledge work

**What it would include:**
- Stats: "This week you saved 12 articles, 5 tweets, 3 podcasts"
- Top 3 most-accessed files from `pkm recent`
- Themes detected (e.g., "Vienna travel planning", "AI/ML", "fitness")

**Why it could be valuable:**
- Reflection on attention and interests
- Spot trends in your thinking
- Weekly review prompt

**Effort:** Medium (needs email sending, stats aggregation)
**Priority:** Nice-to-have for reflection, not critical
**Status:** Consider after usage review

---

### 4. Link Rot Protection

**Description:** Archive web page snapshots when you save articles

**Problem:** Web pages disappear or change over time

**Solution options:**
- Save to archive.org automatically
- Keep local HTML snapshots in `.metadata/archives/`

**Decision criteria:** Only if you've had important links die on you

**Effort:** Medium
**Priority:** Low unless link rot becomes a problem
**Status:** Monitor during usage

---

### 5. Photo OCR for Handwritten Notes

**Description:** Take photo of handwritten notes → OCR → inbox

**Use case:** Capture notes from physical books, whiteboards, notebooks

**How it would work:**
- iOS Shortcut: Photo → OCR (Apple Vision/Tesseract) → Save to inbox/
- Or: Save photos to iCloud folder → batch OCR weekly

**Decision criteria:** Only if you regularly take handwritten notes

**Effort:** Medium
**Priority:** Consider if handwriting remains part of workflow
**Status:** Mentioned by user - revisit if needed

---

### 6. MCP Server for Claude Desktop

**Description:** Custom MCP server exposing PKM query tools to Claude Desktop

**Problem:** Claude Desktop Projects have size limits - your PKM is 5x too large to upload

**What it would provide:**
- `search_highlights` - Search across all highlights
- `get_recent_notes` - See what you've imported recently
- `summarize_book` - Analyze highlights from a specific book
- `find_themes` - Find patterns across notes
- Live file access as Claude Code updates files

**Why it could be valuable:**
- Desktop conversations have better continuity than Code
- You want full PKM context without manual file path references
- Bypass Projects size limits with query-based access

**How it would work:**
- Build MCP server with read-only file system access
- Register with Claude Desktop config
- Query tools appear in Desktop conversations
- Desktop reads current file state (sees Claude Code changes)

**Decision criteria:** If you frequently want to discuss PKM content in longer Desktop conversations

**Effort:** Medium (MCP protocol setup, query tool implementation)
**Priority:** TBD - reconsider in a few weeks after trying Desktop workflows
**Status:** Consider after determining how much you use Desktop vs Code for PKM analysis

---

## Explicitly Not Interested

*(Documented for future reference - don't reconsider unless context changes)*

### Not Building

1. **Web clipper extension** - Not interested in browser extensions
2. **GitHub stars/repos integration** - Don't use GitHub enough to justify
3. **Goodreads integration** - Don't use Goodreads
4. **Meeting transcripts** - Not needed now (maybe when employed)
5. **Email newsletters** - Will continue saving to Readwise manually
6. **Substack API** - Would be interesting if they build an API, but not manually scraping
7. **Browser history integration** - Not interested
8. **Obsidian plugin** - Not using Obsidian
9. **Alfred/Raycast workflow** - Not interested in these tools
10. **Deduplication across sources** - Claude will handle when analyzing, OK with duplicates
11. **Smart tagging** - Claude will read context and summarize, not worried about it

### Rationale

- Focus on content capture, not organization
- Claude will handle analysis, connections, and summarization
- Manual processes (like Readwise saves) are acceptable
- Prefer simplicity over automation where automation isn't clearly valuable

---

## Previously Considered (Phase 6 from PROGRESS.md)

**Status:** Low priority, revisit only if specific need emerges

1. **Web interface** (Flask/Hugo for visual browsing) - Not needed, CLI sufficient
2. **Voice assistant integration** - Not needed now
3. **Enhanced cross-referencing** (auto-link related content) - Claude handles this
4. **Export formats** (PDF, HTML, etc.) - Not needed, markdown is universal
5. **Validation script** (check schema compliance) - Low priority
6. **Migration scripts** (convert existing book files to new schema) - Not needed

---

## Implementation Notes

**Before building anything new:**

1. Use the system for 2-3 weeks as-is
2. Track actual usage with `pkm stats`
3. Note what you wish existed during real use
4. Review this document with usage data
5. Pick max 1-2 features to add

**Avoid feature creep:**
- Only build what directly solves a pain point
- Prefer manual processes over complex automation
- Keep the system simple and maintainable

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2024-11-12 | Defer all new features | Use system as-is for 2-3 weeks to understand real needs |
| 2024-11-12 | RSS feeds: Maybe | Depends on blog reading habits, review after usage period |
| 2024-11-12 | Weekly digest: Maybe | Depends on desire for email-based reflection |
| 2024-11-12 | Everything else: No | See "Explicitly Not Interested" section |
| 2025-11-12 | MCP server: Reconsider | Added to review list - depends on Desktop vs Code usage patterns |

---

## Next Review

**When:** ~2025-12-03 (after a few more weeks of usage)

**Bring to review:**
- Output of `pkm stats`
- Notes on what felt manual/annoying
- Any content captured outside the system
- Desktop vs Code usage patterns
- This document for decision-making

**Questions to answer:**
- Did RSS feeds come up? How many blogs would benefit?
- Would a weekly digest be useful based on actual usage?
- Are you using Desktop or Code more for PKM analysis?
- Would MCP server improve Desktop workflow?
- Any pain points worth solving?
- Is the system complete as-is?
