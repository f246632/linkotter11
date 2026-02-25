# Component Variants Quick Reference

> **IMPORTANT**: This is the authoritative reference for CSS variants that actually exist in `master.css`.
> Only variants listed here have actual CSS styling. Using other variants will render with default styling.

---

## CSS Variant System Overview

AstroForge uses a **headless UI architecture** where:
- Components are styling-agnostic shells using `data-variant` attributes
- All styling is centralized in `config/master.css`
- Variants are purely CSS-based using `[data-variant="name"]` selectors

**Key Rule**: If a variant isn't listed below, it doesn't have CSS support and will look identical to "default".

---

## Components WITH Multiple CSS Variants

These components have actual CSS styling for multiple variants:

### Hero Section (`hero`)
| Variant | Description |
|---------|-------------|
| `default` | Centered layout with light gradient background |
| `split` | Two-column layout with text left, image right |
| `minimal` | Reduced padding, smaller text |
| `enterprise` | Stats bar below content (enterprise style) |
| `video` | Full-width background video with overlay |
| `showcase` | Product screenshot/mockup with floating 3D effect |
| `gradient` | Gradient text effect on headline |
| `dark` | Dark themed hero with light text |

**Additional Props for Hero Section:**
- `stats`: Array of `{value, label, prefix?, suffix?}` for enterprise variant
- `video_src`, `video_poster`: For video variant
- `badge_text`, `badge_icon`: Optional tag above headline
- `image_src`, `image_alt`: For split/showcase variants

### Page Header (`page_header`)
| Variant | Description |
|---------|-------------|
| `default` | Centered page title |
| `aligned-left` | Left-aligned title |

### Intro Section (`intro_section`)
| Variant | Description |
|---------|-------------|
| `default` | Standard intro block |
| `split` | Text and media side by side |
| `split-reverse` | Media left, text right |

### Feature Grid (`feature_grid`)
| Variant | Description |
|---------|-------------|
| `default` | Grid layout |
| `list` | Vertical list layout |

### Stats Counter (`stats_counter`)
| Variant | Description |
|---------|-------------|
| `default` | Standard stats display |
| `highlight` | Large highlighted numbers |
| `cards` | Card-based layout |

### Timeline (`timeline`)
| Variant | Description |
|---------|-------------|
| `default` | Vertical timeline |
| `alternating` | Alternating left/right |

### Testimonials (`testimonial_slider`)
| Variant | Description |
|---------|-------------|
| `default` | Standard testimonial slider |
| `bubble` | Speech bubble style |

### Pricing Table (`pricing_table`)
| Variant | Description |
|---------|-------------|
| `default` | Standard tier cards |
| `comparison` | Feature comparison table |

### Service Grid (`service_grid`)
| Variant | Description |
|---------|-------------|
| `default` | Grid layout |
| `list` | Vertical list |

### Blog Listing (`blog_listing`)
| Variant | Description |
|---------|-------------|
| `default` | Card grid |
| `list` | Vertical list view |

### Menu Display (`menu_display`)
| Variant | Description |
|---------|-------------|
| `default` | Category-based layout |
| `grid` | Visual grid with images |

### Portfolio Grid (`portfolio_grid`)
| Variant | Description |
|---------|-------------|
| `default` | Standard grid |
| `masonry` | Masonry layout |

### Breadcrumbs (`breadcrumbs`)
| Variant | Description |
|---------|-------------|
| `default` | Standard with separators |
| `minimal` | Text-only, no separators |
| `with-home-icon` | Home icon instead of text |

### Hours Display (`hours_display`)
| Variant | Description |
|---------|-------------|
| `default` | Simple list |
| `detailed` | With special hours |

### Social Links (`social_links`)
| Variant | Description |
|---------|-------------|
| `default` | Icon-only links |
| `buttons` | Full button style |
| `icons-only` | Compact icons |

### Logo Cloud (`logo_cloud`)
| Variant | Description |
|---------|-------------|
| `default` | Static grid |
| `scroll` | Infinite scroll animation |

### Related Pages (`related_pages`)
| Variant | Description |
|---------|-------------|
| `default` | Standard related content |
| `footer` | Footer-optimized |
| `sidebar` | Sidebar-optimized |
| `product` | Product suggestions style |

### Lead Magnet (`lead_magnet`)
| Variant | Description |
|---------|-------------|
| `default` | Standard lead capture |
| `minimal` | Compact inline form |
| `highlight` | Highlighted background |
| `sidebar` | Sidebar-optimized |

---

## Components with DEFAULT ONLY (No Variant CSS)

These components only have default styling. Using any variant value will render identically:

| Component | Type Key | Notes |
|-----------|----------|-------|
| FAQ Section | `faq` | Schema.org FAQPage always generated |
| Contact Form | `contact_form` | Formspree integration |
| Contact Details | `contact_details` | Address/phone/email display |
| Rich Text Content | `rich_text_content` | Markdown/HTML block |
| Tabs | `tabs` | Tabbed content |
| Accordion | `accordion` | Expandable sections |
| Newsletter Signup | `newsletter_signup` | Email subscription |
| Video Embed | `video_embed` | YouTube/Vimeo/direct |
| Team Showcase | `team_showcase` | Team members display |
| Image Gallery | `image_gallery` | Photo gallery with lightbox |
| Class Schedule | `class_schedule` | Weekly schedule |
| Map Embed | `map_embed` | Location map |
| CTA Banner | `call_to_action_banner` | Call to action |

**Usage for DEFAULT-only components**:
```yaml
# Do this - explicit default
- type: "faq"
  id: "faq-section"
  variant: "default"
  content: ...

# Or this - omit variant (defaults to "default")
- type: "faq"
  id: "faq-section"
  content: ...

# DON'T do this - "accordion" has no CSS support for FAQ
- type: "faq"
  id: "faq-section"
  variant: "accordion"  # Will look same as default!
  content: ...
```

---

## Adding New Variants

To add a new variant:

1. **Add CSS in `config/master.css`**:
```css
/* Component base */
.component-section[data-variant="new-variant"] {
  /* variant-specific styles */
}
```

2. **Update this document** with the new variant

3. **Update `COMPONENT-CATALOG.md`** and `component-registry.md`

4. **Test** with `just validate && just web`

---

## Checking Current Variants

To audit which variants have CSS support:

```bash
# Find all data-variant selectors in master.css
grep -n "data-variant" config/master.css | grep -v "default"

# Check specific component
grep -n "component-name.*data-variant" config/master.css
```

---

*Last updated: 2026-01-21*
