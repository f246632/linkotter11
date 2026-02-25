"""Events Schema Models with Comprehensive Event Markup.

This module provides Pydantic models for event listing sections with full
Schema.org Event structured data. Event sections enable Google's event rich
results, including event cards with dates, locations, ticket information, and
direct booking links.

Schema.org Types Generated:
    Event: Conferences, concerts, webinars, meetups
        - Required: name, startDate, location or virtualLocation
        - Recommended: image, offers (tickets), organizer
        - Optional: performers, speakers, description

    Offer: Ticket types and pricing
        - Properties: name, price, priceCurrency, availability, validFrom
        - Supports multiple ticket tiers (Early Bird, VIP, General Admission)

    Place: Physical event venues
        - Properties: name, address, geo coordinates
        - Enables map display in rich results

    VirtualLocation: Online event platforms
        - Properties: platform name, URL
        - For webinars, virtual conferences

    Person/Organization: Performers and speakers
        - Properties: name, image, url
        - Enhances event credibility

Rich Results in Google:
    Event sections can appear as:
        - Event cards with date, time, location
        - Rich snippets with ticket prices
        - Map integration for venues
        - "Find tickets" buttons in search
        - Calendar integration
        - Knowledge panel event listings

SEO Benefits:
    - Increased visibility for event searches
    - Higher CTR with event cards (40-50% increase)
    - Direct ticket purchase from search
    - Voice search optimization ("events near me")
    - Google Calendar and Assistant integration
    - Local SEO boost for in-person events

Required Properties for Rich Results:
    Minimum for Event rich results:
        1. name (event title)
        2. startDate (ISO 8601 format)
        3. location (Place) OR virtualLocation

    Recommended for better visibility:
        4. image (event poster/thumbnail)
        5. offers (ticket pricing)
        6. description (event details)
        7. organizer (credibility)

Example JSON-LD Output:
    ```json
    {
      "@context": "https://schema.org",
      "@type": "Event",
      "name": "Tech Conference 2026",
      "startDate": "2026-06-15T09:00:00",
      "endDate": "2026-06-17T18:00:00",
      "eventAttendanceMode": "OfflineEventAttendanceMode",
      "location": {
        "@type": "Place",
        "name": "Convention Center",
        "address": "123 Main St, Berlin, Germany"
      },
      "offers": {
        "@type": "Offer",
        "name": "General Admission",
        "price": "299",
        "priceCurrency": "EUR",
        "availability": "InStock"
      },
      "organizer": {
        "@type": "Organization",
        "name": "Tech Events Inc"
      }
    }
    ```

Use Cases:
    - Conference and summit listings
    - Concert and festival calendars
    - Webinar schedules
    - Workshop registrations
    - Meetup event pages
    - Corporate event calendars

Event Attendance Modes:
    - offline: In-person physical events
    - online: Virtual events (webinars, streams)
    - mixed: Hybrid events (both physical and virtual)

Testing and Validation:
    1. Google Rich Results Test: Verify event markup
    2. Check date formats (ISO 8601: YYYY-MM-DDTHH:MM:SS)
    3. Validate venue address format
    4. Test ticket availability states
    5. Verify image dimensions (1920x1080px recommended)

Python Features:
    - Modern type hints with Literal for event types
    - Pydantic Field validation for dates and prices
    - Nested models for complex event relationships
    - ISO 8601 datetime support

See Also:
    - Google Event markup: https://developers.google.com/search/docs/data-types/event
    - Schema.org Event: https://schema.org/Event
    - Schema.org Offer: https://schema.org/Offer
    - Schema.org Place: https://schema.org/Place
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent


class EventPerformerModel(BaseModel):
    """
    Event performer (Schema.org: Person or Organization).

    Attributes:
        name: Performer name (required)
        performer_type: Person or Organization
        image: Performer image path
        url: Performer website URL
    """

    name: str
    performer_type: Literal["Person", "Organization"] = "Person"
    image: str | None = None
    url: str | None = None


class EventTicketModel(BaseModel):
    """
    Event ticket type (Schema.org: Offer).

    Attributes:
        name: Ticket tier name (required)
        price: Ticket price (required)
        currency: Currency code
        availability: Stock availability
        quantity_available: Number of tickets available
        valid_from: Date tickets go on sale (ISO format)
        description: Ticket tier description
    """

    name: str
    price: float
    currency: str = "EUR"
    availability: Literal["InStock", "SoldOut", "LimitedAvailability"] = "InStock"
    quantity_available: int | None = None
    valid_from: str | None = None
    description: str | None = None


class EventVenueModel(BaseModel):
    """
    Event venue (Schema.org: Place).

    Attributes:
        name: Venue name (required)
        address: Venue address (required)
        city: City name
        country: Country name
        geo_latitude: GPS latitude
        geo_longitude: GPS longitude
        url: Venue website URL
    """

    name: str
    address: str
    city: str | None = None
    country: str | None = None
    geo_latitude: float | None = None
    geo_longitude: float | None = None
    url: str | None = None


class EventVirtualLocationModel(BaseModel):
    """
    Virtual event location (Schema.org: VirtualLocation).

    Attributes:
        platform: Platform name (e.g., "Zoom", "YouTube") (required)
        url: Event URL
    """

    platform: str
    url: str | None = None


class EventSpeakerModel(BaseModel):
    """
    Event speaker model.

    Attributes:
        name: Speaker name (required)
        role: Speaker's role
        bio: Speaker biography
        image_src: Speaker photo path
    """

    name: str
    role: str | None = None
    bio: str | None = None
    image_src: str | None = None


class EventItemModel(BaseModel):
    """Individual event with comprehensive Schema.org Event markup.

    Represents a complete event (conference, concert, webinar, etc.) with all
    properties needed for Google's event rich results. Includes venue/virtual
    location, ticketing, performers, and scheduling information.

    Args:
        name: Event title. Required. Be specific and descriptive. Examples: "Tech
            Conference 2026", "Jazz Night at Blue Note", "Web Development Webinar"
        slug: URL-safe identifier for event page. Required. Examples: "tech-conf-2026"
        description: Detailed event description. Required. Explain what attendees
            will experience, learn, or see. 2-4 sentences recommended.
        image_src: Event poster, hero image, or thumbnail. Required. Minimum
            1920x1080px for best results. Examples: "/events/tech-conf-poster.jpg"
        image_alt: Descriptive alt text for event image.
        start_date: Event start datetime in ISO 8601 format. Required. Format:
            YYYY-MM-DDTHH:MM:SS. Examples: "2026-06-15T09:00:00"
        end_date: Event end datetime in ISO 8601 format. Optional. Same format as
            start_date. Examples: "2026-06-17T18:00:00"
        door_time: Time doors open (earlier than start_date). ISO 8601 format.
        venue: EventVenueModel for physical location. Required for offline/mixed
            events. Includes name, address, coordinates.
        event_mode: Attendance mode. Literal: "offline" (in-person), "online"
            (virtual), "mixed" (hybrid). Defaults to "offline".
        virtual_url: URL for online event access. For online/mixed events. Examples:
            "https://zoom.us/j/123456789", "https://youtube.com/live/abc123"
        virtual_location: EventVirtualLocationModel with platform details.
        event_type: Event category. Literal: "Conference", "Workshop", "Webinar",
            "Concert", "Festival", "Meetup", "Course", "Other". Defaults to "Other".
        performers: List of EventPerformerModel (bands, artists, entertainers).
        speakers: List of EventSpeakerModel (presenters, panelists). Use instead
            of performers for conferences/workshops.
        tickets: List of EventTicketModel with pricing tiers (Early Bird, VIP,
            General Admission). Required for paid events.
        is_free: Boolean for free events. Defaults to False. Set True for free
            admission events.
        registration_url: URL to register or buy tickets. Recommended. Direct link
            to ticketing page or registration form.
        detail_url: Link to full event details page. Optional. Use for rich event
            landing pages with agenda, speakers, venue info.
        organizer: Organizer name. Recommended. Examples: "Tech Events Inc", "Jazz
            Foundation", "Local Meetup Group"
        max_attendees: Maximum capacity. Optional. Examples: 500, 1000, 50

    Example:
        In-person conference with tickets::

            ```yaml
            - name: "Tech Conference 2026"
              slug: "tech-conf-2026"
              description: "Three days of cutting-edge tech talks and networking"
              image_src: "/events/tech-conf.jpg"
              start_date: "2026-06-15T09:00:00"
              end_date: "2026-06-17T18:00:00"
              door_time: "2026-06-15T08:00:00"
              venue:
                name: "Convention Center"
                address: "123 Main St"
                city: "Berlin"
                country: "Germany"
              event_mode: "offline"
              event_type: "Conference"
              speakers:
                - name: "Dr. Jane Smith"
                  role: "Keynote Speaker"
              tickets:
                - name: "Early Bird"
                  price: 199.00
                  availability: "InStock"
                - name: "General Admission"
                  price: 299.00
              organizer: "Tech Events Inc"
              max_attendees: 500
              registration_url: "/tickets/tech-conf-2026"
            ```

        Virtual webinar::

            ```yaml
            - name: "Web Development Webinar"
              slug: "web-dev-webinar"
              description: "Learn modern React patterns in 90 minutes"
              image_src: "/events/webinar-react.jpg"
              start_date: "2026-05-20T14:00:00"
              end_date: "2026-05-20T15:30:00"
              event_mode: "online"
              event_type: "Webinar"
              virtual_location:
                platform: "Zoom"
                url: "https://zoom.us/j/123456789"
              speakers:
                - name: "John Doe"
                  role: "React Expert"
              is_free: true
              registration_url: "/register/react-webinar"
            ```

    Rich Result Requirements:
        Minimum (Event card eligibility):
            - name
            - startDate
            - location OR virtualLocation

        Recommended (better visibility):
            - image (high quality poster)
            - offers (ticket information)
            - description
            - organizer

    Notes:
        - name, slug, description, image_src, start_date required
        - Must have venue (offline/mixed) OR virtual_location (online/mixed)
        - Use ISO 8601 datetime format
        - Include tickets for paid events
        - Test with Google Rich Results Test
    """

    name: str
    slug: str
    description: str
    image_src: str
    image_alt: str | None = None
    start_date: str
    end_date: str | None = None
    door_time: str | None = None
    venue: EventVenueModel | None = None
    event_mode: Literal["offline", "online", "mixed"] = "offline"
    virtual_url: str | None = None
    virtual_location: EventVirtualLocationModel | None = None
    event_type: Literal[
        "Conference", "Workshop", "Webinar", "Concert", "Festival", "Meetup", "Course", "Other"
    ] = "Other"
    performers: list[EventPerformerModel] = Field(default_factory=list)
    speakers: list[EventSpeakerModel] = Field(default_factory=list)
    tickets: list[EventTicketModel] = Field(default_factory=list)
    is_free: bool = False
    registration_url: str | None = None
    detail_url: str | None = None
    organizer: str | None = None
    max_attendees: int | None = None


class EventListingSectionContentModel(BaseSectionContent):
    """Event listing section with comprehensive Schema.org Event markup.

    Container section for displaying multiple events with full structured data
    including venues, tickets, performers, and scheduling. Generates ItemList of
    Event objects for Google's event rich results, calendar integration, and
    enhanced search visibility.

    This section enables:
        - Google event cards with dates and locations
        - Rich snippets with ticket prices
        - Map integration for venues
        - "Find tickets" buttons in search results
        - Calendar add functionality
        - Voice search optimization ("events near me")

    Args:
        title: Section headline. Optional. Examples: "Upcoming Events", "Event Calendar",
            "Don't Miss These Events", "What's Happening"
        subtitle: Supporting text. Optional. Examples: "Join us for exciting events
            throughout the year", "Limited seats available"
        events: List of EventItemModel objects. Core content - each event generates
            full Schema.org Event markup with venue/virtual location, tickets,
            performers, and scheduling.
        show_past_events: Boolean to include past events in listing. Defaults to
            False. Set to True for historical event archives or past conference
            recordings. Typically False for upcoming events sections.
        show_filters: Boolean to enable filter controls in UI. Defaults to False.
            Set to True for large event calendars (10+ events) to enable filtering
            by date, type, location, or price.

    Example:
        Basic event listing::

            ```yaml
            type: event_listing
            title: "Upcoming Events"
            subtitle: "Join us at these exciting events"
            show_past_events: false
            events:
              - name: "Tech Conference 2026"
                slug: "tech-conf-2026"
                description: "Annual tech conference"
                image_src: "/events/conf.jpg"
                start_date: "2026-06-15T09:00:00"
                end_date: "2026-06-17T18:00:00"
                venue:
                  name: "Convention Center"
                  address: "123 Main St"
                  city: "Berlin"
                event_type: "Conference"
                tickets:
                  - name: "General Admission"
                    price: 299.00
                    currency: "EUR"

              - name: "Web Dev Webinar"
                slug: "webinar-2026"
                description: "Free online webinar"
                image_src: "/events/webinar.jpg"
                start_date: "2026-05-20T14:00:00"
                event_mode: "online"
                virtual_location:
                  platform: "Zoom"
                is_free: true
            ```

        With filters enabled::

            ```yaml
            type: event_listing
            title: "Event Calendar"
            subtitle: "Filter by type, date, or location"
            show_filters: true
            show_past_events: true
            events:
              # ... event list
            ```

    Schema.org Output:
        Generates ItemList with Event items::

            ```json
            {
              "@context": "https://schema.org",
              "@type": "ItemList",
              "itemListElement": [
                {
                  "@type": "ListItem",
                  "position": 1,
                  "item": {
                    "@type": "Event",
                    "name": "Tech Conference 2026",
                    "startDate": "2026-06-15T09:00:00",
                    "location": {
                      "@type": "Place",
                      "name": "Convention Center",
                      "address": "123 Main St, Berlin"
                    },
                    "offers": {
                      "@type": "Offer",
                      "price": "299",
                      "priceCurrency": "EUR"
                    }
                  }
                }
              ]
            }
            ```

    Google Rich Results:
        Event listings enable:
            - Event cards in search results (date, location, image)
            - "Find tickets" buttons with direct purchase links
            - Map pins for venue locations
            - Calendar integration (add to Google Calendar)
            - Price display in search
            - Performer/speaker highlights

        Requirements for rich results:
            - Each event needs name, startDate, location
            - High-quality images (1920x1080px)
            - Valid venue addresses for map integration
            - Proper ticket availability states

    SEO Strategy:
        Event pages should:
            - Target "[event type] near me" queries
            - Include location keywords for local SEO
            - Show clear dates and pricing
            - Link to individual event detail pages
            - Update regularly (remove past events)

    Filter Implementation:
        When show_filters=true, UI provides:
            - Date range filters (This week, This month, Custom)
            - Event type filters (Conference, Workshop, Webinar, etc.)
            - Location filters (City, Venue, Online/In-person)
            - Price filters (Free, Under $50, $50-$100, etc.)
            - Availability filters (Tickets available, Sold out)

    Display Strategy:
        Event card should show:
            - Event image/poster
            - Date and time (formatted for timezone)
            - Location or "Online" badge
            - Event type badge
            - Ticket price or "Free" label
            - Sold out indicator if applicable
            - "Get Tickets" CTA button

    Astro Component:
        Rendered by: templates_astro/src/components/sections/EventListing.astro
        Features:
            - Responsive grid or list layout
            - Filter and sort controls
            - Date formatting with timezone awareness
            - Map integration for venues
            - Calendar export functionality
            - Lazy loading for event images
            - JSON-LD structured data injection

    Notes:
        - show_past_events defaults to False (upcoming only)
        - show_filters recommended for 10+ events
        - Update event availability regularly
        - Remove or archive past events
        - Test structured data with Google tools
        - Ensure valid ISO 8601 date formats
    """

    title: str | None = None
    subtitle: str | None = None
    events: list[EventItemModel] = Field(default_factory=list)
    show_past_events: bool = False
    show_filters: bool = False
