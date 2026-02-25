/**
 * Markdown parsing utility for Astro components
 * Uses the 'marked' library to convert markdown to HTML
 */
import { marked } from 'marked';

// Configure marked options
marked.setOptions({
  gfm: true, // GitHub Flavored Markdown
  breaks: true, // Convert \n to <br>
});

/**
 * Parse markdown string to HTML
 * Returns empty string if input is falsy
 */
export function parseMarkdown(content: string | undefined | null): string {
  if (!content) return '';

  // If content already contains HTML tags, return as-is
  if (/<[a-z][\s\S]*>/i.test(content)) {
    return content;
  }

  return marked.parse(content) as string;
}

/**
 * Parse inline markdown (no wrapping paragraph tags)
 * Useful for single-line content like titles
 */
export function parseInlineMarkdown(content: string | undefined | null): string {
  if (!content) return '';
  return marked.parseInline(content) as string;
}

export default parseMarkdown;
