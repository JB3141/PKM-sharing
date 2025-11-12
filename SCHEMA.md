# Metadata Schema

Standard YAML frontmatter for all content files.

## Core Fields (All Types)

```yaml
---
title: "Content Title"              # Required: Title of content
author: "Author Name"                # Required: Primary author
type: article|book|podcast|paper    # Required: Content type
date_read: 2024-11-12               # Recommended: When you read/consumed it
tags: [tag1, tag2, tag3]            # Recommended: Topics, themes, categories
---
```

## Source Fields

```yaml
source_publication: "Publication Name"  # Magazine, blog, podcast show name
source_url: "https://..."               # Original URL
date_published: 2024-01-15              # When author published
date_saved: 2024-03-20                  # When you saved to Reader/Kindle
```

## Content Metadata

```yaml
word_count: 3500                # Word count of content
reading_time: 14                # Minutes to read
language: en                    # ISO language code
isbn: "978-0-123456-78-9"      # Books only
```

## Rating & Notes

```yaml
rating: 5                       # Your rating (1-5)
status: read|reading|to-read   # Reading status
summary: "Brief summary..."     # Optional: Your summary
```

## Full Text Reference (Books/Papers)

```yaml
full_text_file: "library/book-title-hash1234.epub"  # Path to full text file
format: epub|mobi|pdf|azw3                           # File format
```

## Access Tracking (Auto-Generated)

```yaml
first_accessed: 2024-03-21T15:30:00Z   # First time queried
last_accessed: 2024-11-12T10:30:15Z    # Most recent query
access_count: 47                        # Total number of queries
access_by_month:                        # Monthly breakdown
  2024-03: 12
  2024-04: 8
  2024-10: 15
  2024-11: 12
```

These fields are automatically updated from `.metadata/access.log` by the aggregation script.

## Type-Specific Fields

### Articles

```yaml
type: article
source_publication: "The Atlantic"
source_url: "https://..."
date_published: 2024-01-15
date_saved: 2024-03-20
word_count: 3500
```

### Books

```yaml
type: book
isbn: "978-0-123456-78-9"
publisher: "Stripe Press"
date_published: 2014
full_text_file: "library/book-title-hash1234.epub"
format: epub
series: "Series Name"           # Optional: If part of a series
series_position: 2              # Optional: Position in series
pages: 342
```

### Podcasts

```yaml
type: podcast
source_publication: "Podcast Show Name"
episode_number: 142
episode_date: 2024-11-10
duration_minutes: 58
transcript_available: true
```

### Papers

```yaml
type: paper
journal: "Journal Name"
doi: "10.1234/example.doi"
date_published: 2023-05-15
full_text_file: "papers/paper-title-hash1234.pdf"
format: pdf
authors: ["Author One", "Author Two"]  # Multiple authors
```

## File Naming Convention

All files follow the pattern: `title-slug-hash1234.md`

- **title-slug**: Lowercase, hyphenated title (first 50 chars max)
- **hash1234**: First 8 characters of content hash
  - Articles: SHA256 of `source_url`
  - Books: SHA256 of `isbn` or EPUB content
  - Podcasts: SHA256 of episode URL
  - Papers: SHA256 of DOI or PDF content

This ensures:
- Collision-proof naming (same title, different content = different hash)
- Stable names (same content = same filename, no duplicates)
- Readable for humans (title visible in filename)

## Example Files

### Article Example

```markdown
---
title: "The Revolt of the Public"
author: "Martin Gurri"
type: article
source_publication: "Stripe Press"
source_url: "https://press.stripe.com/the-revolt-of-the-public"
date_published: 2014-01-01
date_saved: 2024-03-20
date_read: 2024-03-21
tags: [democracy, institutions, public-opinion, technology]
word_count: 3500
rating: 5
access_count: 47
last_accessed: 2024-11-12T10:30:15Z
---

# The Revolt of the Public

**Author:** Martin Gurri
**Source:** Stripe Press

## Full Text

[Complete article text...]

## My Highlights

**Highlighted: 2024-03-21 10:30**
> Highlighted text here

My note: Connection to other ideas...

---

## Related
- [[singapore-story-1a2b3c4d.md]] - Similar governance themes
```

### Book Example

```markdown
---
title: "The Singapore Story"
author: "Lee Kuan Yew"
type: book
isbn: "978-0-123456-78-9"
publisher: "Prentice Hall Press"
date_published: 2000
date_read: 2024-03-15
tags: [singapore, governance, leadership, memoir]
rating: 5
full_text_file: "library/singapore-story-1a2b3c4d.epub"
format: epub
pages: 656
access_count: 34
last_accessed: 2024-11-12T09:15:30Z
---

# The Singapore Story

**Author:** Lee Kuan Yew
**Full Text:** [singapore-story-1a2b3c4d.epub](library/singapore-story-1a2b3c4d.epub)

## Kindle Highlights

**Location 145-147 | Page 23** | 2024-03-15 10:30
> Highlight text from Kindle

**Location 200-205 | Page 35** | 2024-03-15 11:15
> Another highlight

---

## Voice Notes

### 2024-03-15 15:30:22 (voice)

Page 47: This governance model connects to what Gurri discusses about institutional legitimacy...

---

## Related
- [[singapore-governance-7c3e8a1b.md]] - Modern analysis
- [[in-europes-shadow-5e6f7g8h.md]] - Similar historical context
```

### Podcast Example

```markdown
---
title: "The Future of Democracy"
author: "Ezra Klein"
type: podcast
source_publication: "The Ezra Klein Show"
episode_number: 142
episode_date: 2024-11-10
date_saved: 2024-11-11
tags: [democracy, politics, institutions]
duration_minutes: 58
transcript_available: true
access_count: 5
last_accessed: 2024-11-12T08:45:00Z
---

# The Future of Democracy

**Podcast:** The Ezra Klein Show
**Episode:** #142
**Date:** 2024-11-10

## Transcript

[Full episode transcript...]

## My Clips (from Snipd)

**Timestamp: 23:15** | Saved: 2024-11-11 15:30
> This is where institutional trust breaks down...

My note: Connects directly to Gurri's thesis.

**Timestamp: 45:30** | Saved: 2024-11-11 15:45
> Another insightful clip

---

## Related
- [[revolt-of-the-public-a3f2b1c8.md]] - Core reference
```

## Migration Notes

When converting existing files to this schema:

1. Add `type` field to all files
2. Standardize date fields (`date_read`, `date_saved`, `date_published`)
3. Add `source_url` for articles
4. Add `full_text_file` for books linking to library/
5. Initialize `access_count: 0` (will be updated by tracking)
6. Ensure consistent tag format (lowercase, hyphenated)

## Validation

Files should validate against this schema. A validation script can check:
- Required fields present
- Date formats correct (ISO 8601: YYYY-MM-DD)
- Type is valid enum value
- Tags are lowercase, no spaces
- Hash in filename matches content hash
- Full text file path exists (if specified)
