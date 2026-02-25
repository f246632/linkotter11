"""Social Engagement and Lead Generation Section Models.

This module provides Pydantic models for user interaction sections focused on
lead capture, email subscriptions, and promotional announcements. These sections
are critical conversion elements that transform visitors into subscribers and leads.

The social engagement sections support:
    - Email list building through newsletter signups
    - Lead magnet distribution (ebooks, guides, templates)
    - Promotional announcements and notifications
    - GDPR-compliant privacy notices
    - Custom form integrations (Mailchimp, ConvertKit, etc.)

Lead Generation Best Practices:
    - Clear value proposition in headlines
    - Privacy-first messaging for trust building
    - Single focused CTA per section
    - Mobile-optimized form fields
    - Immediate feedback on submission

Python Features:
    - Modern type hints: str | None, list[T], dict[K,V] (Python 3.12+)
    - Comprehensive docstrings with conversion-focused examples
    - Pydantic Field validation for required CTA elements
    - F-string formatting in error messages

Example YAML Configuration:
    ```yaml
    # Newsletter signup
    - type: newsletter_signup
      title: "Stay In The Loop"
      subtitle: "Get weekly insights on web development and SEO"
      placeholder: "your@email.com"
      button_text: "Subscribe Free"
      privacy_text: "We respect your privacy. Unsubscribe anytime."

    # Lead magnet
    - type: lead_magnet
      title: "Download Our Free SEO Checklist"
      description: "50+ actionable steps to rank higher in Google"
      image: "/images/checklist-cover.jpg"
      button_text: "Get Your Free Copy"
      button_url: "/download/seo-checklist"

    # Announcement banner
    - type: announcement_banner
      text: "🎉 New feature: Dark mode now available!"
      link_text: "Learn More"
      link_url: "/blog/dark-mode-launch"
      dismissible: true
    ```

SEO and Conversion Benefits:
    - Builds email lists for ongoing engagement
    - Increases return visitor rates through announcements
    - Reduces bounce rate by providing value upfront
    - Supports remarketing through lead capture
    - No direct Schema.org markup (functional elements)

Form Integration:
    These sections support multiple integration patterns:
        - Native forms with form_action URLs
        - Third-party embeds (Mailchimp, ConvertKit)
        - JavaScript-based popup triggers
        - Progressive enhancement for no-JS users

Privacy Compliance:
    - privacy_text field for GDPR notices
    - Double opt-in support via form_action
    - Clear unsubscribe messaging
    - Cookie-less form submission options

Astro Components:
    Rendered by:
        - templates_astro/src/components/sections/NewsletterSignup.astro
        - templates_astro/src/components/sections/LeadMagnet.astro
        - templates_astro/src/components/sections/AnnouncementBanner.astro
    Features:
        - Client-side validation with feedback
        - Loading states during submission
        - Success/error message handling
        - LocalStorage for banner dismissal

Sections Included:
    NewsletterSignupSectionContentModel: Email subscription forms
    LeadMagnetSectionContentModel: Content offer CTAs
    AnnouncementBannerSectionContentModel: Top-of-page notifications

See Also:
    - sections.core.cta: General call-to-action sections
    - sections.core.contact: Contact forms with full fields
    - engagement.stats: Social proof through metrics
"""

from ..base import BaseSectionContent

# =============================================================================
# NEWSLETTER SIGNUP MODELS
# =============================================================================


class NewsletterSignupSectionContentModel(BaseSectionContent):
    """Newsletter email subscription form section.

    Creates an email capture form designed for building subscriber lists. This is
    one of the most effective conversion elements for long-term audience building
    and return visitor engagement.

    Newsletter sections work best when:
        - Value proposition is clear and specific
        - Frequency is mentioned (weekly, monthly, etc.)
        - Privacy assurance is prominently displayed
        - Button text focuses on benefit, not action
        - Form is simple (email only, no extra fields)

    Use Cases:
        - Blog subscription forms at article end
        - Sidebar email capture widgets
        - Exit-intent popup content
        - Footer newsletter sections
        - Lead generation landing pages

    Args:
        title: Primary headline communicating value proposition. Should answer
            "Why subscribe?" Examples: "Stay Ahead of The Curve", "Join 10,000+ Subscribers"
        subtitle: Supporting text explaining what subscribers receive. Include
            frequency and content type. Examples: "Get weekly SEO tips and tutorials"
        placeholder: Email input field placeholder text. Keep it simple and clear.
            Defaults to "Enter your email". Examples: "your@email.com", "Email address"
        button_text: Submit button text. Focus on benefit over action. Defaults to
            "Subscribe". Examples: "Get Free Updates", "Count Me In", "Subscribe Free"
        form_action: Form submission endpoint URL. Can be:
            - Third-party service (Mailchimp, ConvertKit, etc.)
            - Custom backend endpoint for processing
            - Leave None for JavaScript-only handling
        privacy_text: Privacy assurance message displayed near form. Critical for
            trust and GDPR compliance. Examples: "We respect your privacy. Unsubscribe
            anytime.", "No spam. Ever. Unsubscribe with one click."
        privacy_notice: Alternative field name for privacy_text (for compatibility)
        success_message: Message shown after successful submission. Should confirm
            action and set expectations. Example: "Success! Check your email to
            confirm your subscription."

    Example:
        Basic newsletter signup::

            ```yaml
            type: newsletter_signup
            title: "Stay Updated"
            subtitle: "Get weekly insights delivered to your inbox"
            placeholder: "Your email address"
            button_text: "Subscribe"
            privacy_text: "We respect your privacy. Unsubscribe anytime."
            ```

        Value-focused with custom endpoint::

            ```yaml
            type: newsletter_signup
            title: "Join 10,000+ SEO Professionals"
            subtitle: "Weekly tips, case studies, and industry news"
            placeholder: "your@email.com"
            button_text: "Get Free Updates"
            form_action: "/api/newsletter/subscribe"
            privacy_text: "No spam. Ever. Unsubscribe with one click."
            success_message: "Success! Check your email to confirm."
            ```

        Benefit-driven with frequency::

            ```yaml
            type: newsletter_signup
            title: "Never Miss An Update"
            subtitle: "Monthly roundup of our best content and exclusive tips"
            button_text: "Count Me In"
            privacy_text: "We value your privacy. Unsubscribe anytime."
            ```

    Conversion Optimization Tips:
        - Place above the fold for maximum visibility
        - Use contrasting button colors for CTA
        - Add social proof (subscriber count) in title
        - A/B test button text for higher conversions
        - Keep form to email-only (no name fields)
        - Show success state inline, not new page

    Privacy and Compliance:
        - GDPR requires clear privacy notice
        - Double opt-in recommended for EU subscribers
        - Unsubscribe link must be visible and functional
        - Store minimal data (email only preferred)
        - Consider cookie-less form submission

    Form Integration Patterns:
        Native form with action URL:
            ```yaml
            form_action: "https://service.com/subscribe"
            ```

        JavaScript-only (no form_action):
            ```yaml
            # Handle via Astro component's onSubmit
            ```

        Third-party embed:
            ```yaml
            # Use LeadMagnetSectionContentModel with form_embed
            ```

    Astro Component:
        Rendered by: templates_astro/src/components/sections/NewsletterSignup.astro
        Features:
            - Client-side email validation
            - Loading state during submission
            - Success/error message display
            - Keyboard accessible (Enter to submit)
            - Progressive enhancement (works without JS)

    SEO Notes:
        - No Schema.org markup (functional element)
        - Reduces bounce rate by offering value
        - Increases return visitors through email
        - Supports content amplification strategy

    Notes:
        - Keep success_message concise and action-oriented
        - Test form submission end-to-end before launch
        - Monitor conversion rates and iterate on copy
        - Consider exit-intent timing for popup versions
    """

    title: str | None = None
    subtitle: str | None = None
    placeholder: str = "Enter your email"
    button_text: str = "Subscribe"
    form_action: str | None = None
    privacy_text: str | None = None
    privacy_notice: str | None = None
    success_message: str | None = None


# =============================================================================
# LEAD MAGNET MODELS
# =============================================================================


class LeadMagnetSectionContentModel(BaseSectionContent):
    """Lead magnet content offer section.

    Creates a call-to-action section for downloadable content offers (ebooks, guides,
    templates, checklists, etc.) in exchange for email addresses. Lead magnets are
    one of the highest-converting lead generation tactics.

    A strong lead magnet section includes:
        - Specific, valuable offer clearly stated
        - Visual representation (ebook cover, preview)
        - Benefit-focused description
        - Low-friction CTA (no forms visible)
        - Trust signals (no credit card, instant access)

    High-Converting Lead Magnet Types:
        - Ultimate guides (comprehensive resources)
        - Checklists (actionable step-by-step)
        - Templates (ready-to-use tools)
        - Cheat sheets (quick reference)
        - Case studies (proven results)
        - Toolkits (resource bundles)

    Args:
        title: Offer headline that clearly states the lead magnet. Should include
            "Free" and specific benefit. Required. Examples: "Download Our Free SEO
            Checklist", "Get The Ultimate Content Marketing Guide"
        description: Supporting text explaining what's inside and why it's valuable.
            Focus on outcomes and benefits, not features. Optional but recommended.
        image: Visual representation of the offer (ebook cover, checklist preview,
            etc.). High-quality product mockup increases conversions. Optional.
        button_text: CTA button text. Focus on action + benefit. Required. Examples:
            "Get Your Free Copy", "Download Now", "Claim Your Guide", "Send Me The Template"
        button_url: URL for the CTA. Can be:
            - Direct download link (/downloads/guide.pdf)
            - Landing page with form (/get/seo-guide)
            - External service (gumroad, etc.)
            Required.
        form_embed: HTML embed code from services like ConvertKit, Leadpages, or
            Mailchimp. Use this for inline form display instead of landing page.
            Optional. When provided, button_url may be ignored.
        background_color: Custom background color for visual emphasis. Use brand
            colors or contrasting backgrounds. Optional. Examples: "#f7f7f7", "blue-50"

    Example:
        Basic lead magnet with image::

            ```yaml
            type: lead_magnet
            title: "Download Our Free SEO Guide"
            description: "Learn the top 10 strategies that helped us rank #1"
            image: "/images/seo-guide-cover.jpg"
            button_text: "Get Your Free Copy"
            button_url: "/download/seo-guide"
            ```

        Lead magnet with form embed::

            ```yaml
            type: lead_magnet
            title: "Free Email Course: Master React in 7 Days"
            description: "Daily lessons sent to your inbox with practical examples"
            image: "/images/react-course.png"
            button_text: "Start Learning"
            button_url: "#signup"
            form_embed: '<script src="https://convertkit.com/123/form.js"></script>'
            background_color: "#f0f9ff"
            ```

        Checklist offer with urgency::

            ```yaml
            type: lead_magnet
            title: "The Complete Website Launch Checklist"
            description: "50+ steps to ensure nothing gets missed before going live"
            image: "/images/checklist-preview.jpg"
            button_text: "Download Free Checklist"
            button_url: "/get/launch-checklist"
            ```

    Conversion Optimization:
        - Use "Free" in title to increase click-through
        - Show cover image or preview to build perceived value
        - Minimize friction (no multi-step forms)
        - Add social proof if available (download count)
        - Use contrasting button colors
        - Mobile-optimize for thumb-friendly CTAs

    Lead Magnet Funnel:
        1. User clicks CTA button
        2. Option A: Direct download (lower quality leads)
        3. Option B: Landing page with form (email capture)
        4. Option C: Inline form via form_embed
        5. User receives download link via email
        6. Follow-up email sequence begins

    Form Integration:
        Direct download (no email gate):
            ```yaml
            button_url: "/downloads/guide.pdf"
            ```

        Landing page with form:
            ```yaml
            button_url: "/get/guide"  # Page with email form
            ```

        Inline embed form:
            ```yaml
            form_embed: '<script src="..."></script>'
            ```

    Astro Component:
        Rendered by: templates_astro/src/components/sections/LeadMagnet.astro
        Features:
            - Responsive image loading
            - Embed script injection (for form_embed)
            - Analytics event tracking on CTA click
            - Accessible button with proper contrast

    SEO and Marketing:
        - No Schema.org markup (functional element)
        - Creates top-of-funnel leads for nurturing
        - Builds email list for content distribution
        - Reduces paid advertising costs
        - Increases perceived expertise and authority

    Best Practices:
        - Gate high-value content (guides, templates)
        - Deliver instantly (no "we'll send it later")
        - Follow up with email sequence
        - Track conversion rates and iterate
        - A/B test titles, images, and button text
        - Ensure mobile-responsive design
        - Preview lead magnet quality with screenshots

    Notes:
        - title, button_text, and button_url are required
        - image highly recommended for visual appeal
        - description should focus on transformation, not features
        - Consider separate thank-you page for tracking
        - Test download links before launch
    """

    title: str
    description: str | None = None
    image: str | None = None
    button_text: str
    button_url: str
    form_embed: str | None = None
    background_color: str | None = None


# =============================================================================
# ANNOUNCEMENT BANNER MODELS
# =============================================================================


class AnnouncementBannerSectionContentModel(BaseSectionContent):
    """Top-of-page announcement notification banner.

    Creates a slim, dismissible banner at the top of the page for important
    announcements, promotions, product launches, or time-sensitive notifications.
    This is the first element users see and should communicate high-priority messages.

    Effective announcement banners:
        - Communicate one clear message
        - Include optional CTA link for details
        - Are dismissible to respect user choice
        - Use appropriate urgency/excitement tone
        - Persist dismissal state via localStorage

    Best Use Cases:
        - New feature launches
        - Limited-time promotions or sales
        - Important service updates
        - Event announcements (webinars, conferences)
        - Breaking news or urgent alerts
        - Holiday/seasonal messages

    Args:
        text: Main announcement message. Keep concise (one sentence preferred).
            Should be scannable and action-oriented. Required. Examples: "🎉 New
            feature: Dark mode now available!", "Limited time: 50% off all plans
            this weekend", "Join us at DevConf 2026 - Early bird tickets available"
        link_text: Optional CTA link text. Should be short and clear. Examples:
            "Learn More", "See Details", "Get Tickets", "Read Announcement"
        link_url: URL for the CTA link. Can be internal (/blog/post) or external.
            Only shown if link_text is also provided.
        icon: Optional icon for visual emphasis. Can be:
            - Icon name (e.g., "megaphone", "bell", "sparkles", "gift")
            - Emoji (e.g., "🎉", "🚀", "⚡")
            - SVG string for custom icons
        dismissible: Whether users can close the banner. Defaults to True.
            Dismissal state persists via localStorage for session. Set to False
            for critical alerts that must be seen.
        background_color: Custom background color for branding or urgency. Examples:
            - Info: "#3b82f6" (blue)
            - Success: "#10b981" (green)
            - Warning: "#f59e0b" (orange)
            - Error: "#ef4444" (red)
        text_color: Custom text color for contrast. Ensure WCAG AA compliance
            (4.5:1 minimum contrast ratio).

    Example:
        Basic feature announcement::

            ```yaml
            type: announcement_banner
            text: "New feature launch! Check out our latest updates."
            link_text: "Learn More"
            link_url: "/blog/new-feature"
            icon: "megaphone"
            dismissible: true
            ```

        Limited-time promotion::

            ```yaml
            type: announcement_banner
            text: "⚡ Flash Sale: 50% off all plans - Ends Sunday!"
            link_text: "Claim Discount"
            link_url: "/pricing?promo=flash50"
            background_color: "#f59e0b"
            text_color: "#ffffff"
            dismissible: true
            ```

        Event announcement::

            ```yaml
            type: announcement_banner
            text: "🚀 Join us at DevConf 2026 - June 15-17 in Berlin"
            link_text: "Get Tickets"
            link_url: "/events/devconf-2026"
            icon: "calendar"
            dismissible: false
            ```

        Critical system update::

            ```yaml
            type: announcement_banner
            text: "Scheduled maintenance: Service will be unavailable Sunday 2-4 AM EST"
            link_text: "Details"
            link_url: "/status"
            background_color: "#ef4444"
            text_color: "#ffffff"
            dismissible: false
            ```

    UX Best Practices:
        - Keep text under 100 characters
        - Use emojis sparingly (one per banner)
        - Make dismissible unless critical
        - Don't stack multiple banners
        - Use appropriate color for message type
        - Test mobile display carefully
        - Ensure sufficient contrast ratio
        - Add keyboard accessibility (ESC to dismiss)

    Dismissal Behavior:
        When dismissible=true:
            1. "X" close button appears on right
            2. Click stores dismissal in localStorage
            3. Key format: "banner_dismissed_{{page_id}}_{{text_hash}}"
            4. Dismissal persists for 30 days or until localStorage cleared
            5. Changing text creates new banner (new hash)
            6. Users can re-dismiss if content changes

    Color Psychology:
        Blue (#3b82f6): Informational, neutral, trustworthy
        Green (#10b981): Success, positive news, confirmation
        Orange (#f59e0b): Warning, urgency, attention-grabbing
        Red (#ef4444): Critical alerts, errors, urgent action
        Purple (#8b5cf6): Premium offers, VIP content
        Yellow (#fbbf24): Caution, important notes

    Astro Component:
        Rendered by: templates_astro/src/components/sections/AnnouncementBanner.astro
        Features:
            - localStorage persistence for dismissal
            - Smooth slide-in animation on mount
            - Accessible close button (keyboard + screen reader)
            - Responsive text sizing for mobile
            - Analytics event on link click

    SEO Considerations:
        - No Schema.org markup (temporary content)
        - Ensure banner doesn't block important content
        - Mobile: Keep compact to preserve above-fold space
        - Don't use for permanent navigation or branding
        - Consider impact on Core Web Vitals (CLS)

    Performance Notes:
        - Banner loads with page (not injected async)
        - Minimal JavaScript for dismiss functionality
        - CSS animations use transform (GPU-accelerated)
        - No external dependencies required
        - Lazy-load any background images

    Accessibility:
        - role="banner" or role="alert" depending on urgency
        - Close button has aria-label="Close announcement"
        - Keyboard accessible (Tab to close button, Enter/ESC to dismiss)
        - Screen reader announces banner content on page load
        - Sufficient color contrast (test with WCAG tools)
        - Icon is decorative (aria-hidden="true")

    Notes:
        - Only use for genuinely important messages
        - Rotate announcements to avoid banner blindness
        - A/B test different messages for conversions
        - Track dismissal rates to gauge message relevance
        - Consider banner fatigue - don't overuse
        - Test on mobile (limited vertical space)
    """

    text: str
    link_text: str | None = None
    link_url: str | None = None
    icon: str | None = None
    dismissible: bool = True
    background_color: str | None = None
    text_color: str | None = None
