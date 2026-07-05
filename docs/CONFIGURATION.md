# Configuration

`church-sermon-archivist.yml` controls the automation. `church_profile.yml`
captures what the tool learns about the church.

## YouTube Matching

The tool checks both:

- `https://www.youtube.com/@yourchurch/videos`
- `https://www.youtube.com/@yourchurch/streams`

It deduplicates by YouTube video id. It prefers items that match
`youtube.sermon_keywords`. If none are found, it looks for a completed stream
and tries to cut the sermon audio from the full service.

Add words your church uses:

```yaml
youtube:
  sermon_keywords:
    - sermon
    - message
    - teaching
    - Sunday message
```

Add words to ignore:

```yaml
youtube:
  non_sermon_keywords:
    - short
    - announcement
    - trailer
```

## Livestream Cutting

The first version is conservative. It transcribes the livestream locally,
looks for configured start/end markers, and only cuts if confidence is high.

```yaml
cutting:
  enabled: true
  min_confidence: 0.7
  min_minutes_before_sermon: 10
  start_markers:
    - open your bibles
    - turn with me
    - we're going to be in
  end_markers:
    - let's pray
    - in jesus name
```

If confidence is too low, the run stops with a report instead of creating a
bad archive.

## Cleanup

The default cleanup mode is local rules:

```yaml
cleanup:
  mode: local-rules
```

That mode normalizes paragraphs, applies glossary terms, fixes common Bible
book capitalization, and preserves spoken-word tone.

For a vendor-neutral advanced workflow, set an external command. The command
receives raw transcript text on stdin and must write cleaned text to stdout.

```yaml
cleanup:
  mode: external-command
  external_command: "ollama run llama3.1"
```

The tool does not assume any particular LLM vendor.
