# ADR-005: Draft Links Pattern

**Status:** Accepted
**Date:** 2025-01-15
**Decision Makers:** Framework Team

## Context

During development, content configurations often reference resources that aren't yet available:

1. **Lead Magnets**: PDFs, guides, or downloads that are planned but not yet created
2. **Coming Soon Pages**: Service pages or product pages still under development
3. **External Resources**: Third-party integrations or forms not yet set up

Currently, these links result in:
- Broken link warnings during validation
- 404 errors for users who click the links
- The need to remove and re-add links when resources become available

We need a way to:
1. Keep the link configuration in place for future use
2. Prevent broken link errors during validation
3. Provide a graceful fallback for users

## Decision

We will implement a **draft links pattern** using an `is_draft` property:

### 1. Property Definition
Add `is_draft: bool = False` to all link-containing models:
- `ButtonModel` in `common.py`
- `LeadMagnetSectionModel` in `collections.py`
- `BlogPostCtaSectionModel` in `collections.py`
- Any future link-containing models

### 2. Template Behavior
When `is_draft: true`:
- The link URL is replaced with the homepage URL (`/` or `/{lang}/`)
- The link remains visible and clickable
- An optional `data-draft="true"` attribute may be added for styling purposes

### 3. Validation Behavior
When `is_draft: true`:
- The validator skips broken link checks for this URL
- The link is not included in structured data URL validation
- A note may be logged indicating the draft link was skipped

### 4. Configuration Example

```yaml
# Blog post with draft lead magnet
en:
  lead_magnet:
    title: "Free Beginner's Workout Guide"
    description: "Download our comprehensive 4-week beginner program."
    button_text: "Download Free Guide"
    button_url: "/en/free-guide/"  # Not yet published
    is_draft: true  # ADR-005: Redirects to homepage until published

# Button with draft link
buttons:
  - type: primary
    text: "Join Now"
    url: "/membership/"
    is_draft: true  # ADR-005: Page not yet created
```

## Implementation

### Phase 1: Model Updates (Completed)
1. Added `is_draft: Optional[bool] = False` to `ButtonModel`
2. Added `is_draft: bool = False` to `LeadMagnetSectionModel`
3. Added `is_draft: bool = False` to `BlogPostCtaSectionModel`

### Phase 2: Template Updates
1. Update button rendering templates to check `is_draft`
2. Replace URL with homepage when `is_draft: true`
3. Add `data-draft="true"` attribute for CSS styling

### Phase 3: Validation Updates
1. Update broken link validator to skip draft links
2. Add logging for skipped draft links
3. Update structured data validator to ignore draft URLs

## Consequences

### Positive
- Links can be configured before resources are ready
- No broken link warnings during development
- Graceful user experience (homepage instead of 404)
- Easy to publish: just remove `is_draft: true`
- Full traceability of planned links in config

### Negative
- Requires discipline to remove `is_draft` when publishing
- Users clicking draft links may be confused by homepage redirect
- Adds complexity to link handling logic

### Best Practices
- Add a comment with the ADR reference: `# ADR-005: Resource not yet published`
- Consider using a CMS or task system to track draft links
- Review draft links periodically to publish or remove them

## References
- ADR-001: Structured Data Architecture
- ADR-004: Universal Collection Handling
- CLAUDE.md: Non-Breaking Changes Rules
